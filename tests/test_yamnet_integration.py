"""
YAMNet Integration Tests
Comprehensive testing for Phase 4 YAMNet integration
"""
import asyncio
import json
import numpy as np
import pytest
import time
from unittest.mock import AsyncMock, MagicMock, patch

from app.services.yamnet_service import yamnet_service, YamnetService
from app.services.classification_service import classification_service, ClassificationService
from app.services.audio_buffer_service import audio_buffer


class TestYamnetService:
    """Test YAMNet service functionality"""

    @pytest.fixture
    def mock_model(self):
        """Mock TensorFlow Hub model"""
        model = MagicMock()
        # Mock YAMNet output: scores, embeddings, spectrogram
        model.return_value = (
            np.random.rand(1, 521),  # 521 YAMNet classes
            np.random.rand(1, 1024),  # embeddings
            np.random.rand(1, 64, 96)  # spectrogram
        )
        return model

    @pytest.fixture
    def sample_audio(self):
        """Generate sample audio data"""
        # 1 second of 16kHz audio (16000 samples)
        return np.random.rand(16000).astype(np.float32) * 0.5

    def test_service_initialization(self):
        """Test YAMNet service initialization"""
        service = YamnetService()

        assert service.model is None
        assert service.class_names == []
        assert service.sample_rate == 16000
        assert not service.is_initialized

    @pytest.mark.asyncio
    async def test_model_initialization_failure(self):
        """Test handling of model initialization failure"""
        service = YamnetService()

        # Mock failed class loading
        with patch.object(service, '_load_class_names', return_value=False):
            result = await service.initialize()
            assert not result
            assert not service.is_initialized

    @pytest.mark.asyncio
    async def test_model_initialization_success(self, mock_model):
        """Test successful model initialization"""
        service = YamnetService()

        # Mock successful initialization
        with patch.object(service, '_load_class_names', return_value=True), \
             patch('tensorflow_hub.load', return_value=mock_model):

            result = await service.initialize()
            assert result
            assert service.is_initialized

    @pytest.mark.asyncio
    async def test_classify_audio_invalid_input(self):
        """Test classification with invalid input"""
        service = YamnetService()

        # Test with None input
        result = await service.classify_audio(None)
        assert result is None

        # Test with empty array
        result = await service.classify_audio(np.array([]))
        assert result is None

    @pytest.mark.asyncio
    async def test_classify_audio_success(self, mock_model, sample_audio):
        """Test successful audio classification"""
        service = YamnetService()
        service.model = mock_model
        service.is_initialized = True
        service.class_names = [f"class_{i}" for i in range(521)]  # Mock class names

        result = await service.classify_audio(sample_audio)

        assert result is not None
        assert hasattr(result, 'label')
        assert hasattr(result, 'confidence')
        assert hasattr(result, 'timestamp')
        assert hasattr(result, 'top_k_labels')
        assert isinstance(result.confidence, float)
        assert 0.0 <= result.confidence <= 1.0

    def test_process_classification_results(self, sample_audio):
        """Test classification result processing"""
        service = YamnetService()
        service.class_names = [f"class_{i}" for i in range(521)]

        # Mock YAMNet scores (highest score for class 0)
        scores = np.zeros(521)
        scores[0] = 0.9  # High confidence for first class
        scores[1] = 0.1  # Lower confidence for second class

        start_time = time.time()
        result = service._process_classification_results(scores, start_time)

        assert result.label == "class_0"
        assert result.confidence == 0.9
        assert result.timestamp == start_time
        assert len(result.top_k_labels) == 5  # Default top_k

    @pytest.mark.asyncio
    async def test_batch_classification(self, mock_model):
        """Test batch audio classification"""
        service = YamnetService()
        service.model = mock_model
        service.is_initialized = True
        service.class_names = [f"class_{i}" for i in range(521)]

        # Create batch of audio samples
        batch = [
            np.random.rand(16000).astype(np.float32),
            np.random.rand(16000).astype(np.float32),
            None,  # Test with invalid input
        ]
        
        # Adjust the mock to return a batch of results
        num_valid_inputs = 2
        mock_model.return_value = (
            np.random.rand(num_valid_inputs, 521),  # Scores for each valid input
            np.random.rand(num_valid_inputs, 1024), # Embeddings
            np.random.rand(num_valid_inputs, 64, 96) # Spectrogram
        )

        results = await service.classify_audio_batch(batch)

        assert len(results) == 3
        assert results[0] is not None  # Valid input
        assert results[1] is not None  # Valid input
        assert results[2] is None     # Invalid input

    def test_performance_profile(self):
        """Test performance profile generation"""
        service = YamnetService()

        # Set up mock metrics
        service.metrics.total_inferences = 100
        service.metrics.successful_inferences = 95
        service.metrics.average_inference_time_ms = 150.0
        service.metrics.memory_usage_mb = 15.0

        profile = service.get_performance_profile()

        assert "performance_score" in profile
        assert "overall_rating" in profile
        assert "recommendations" in profile
        assert "optimization_suggestions" in profile

    def test_optimization_suggestions(self):
        """Test optimization suggestions generation"""
        service = YamnetService()

        # Set up conditions for suggestions
        service.metrics.total_inferences = 200
        service.metrics.average_inference_time_ms = 200.0
        service.metrics.memory_usage_mb = 150.0

        suggestions = service._get_optimization_suggestions()

        assert isinstance(suggestions, list)
        assert len(suggestions) > 0


class TestClassificationService:
    """Test classification service functionality"""

    @pytest.fixture
    def classification_svc(self):
        """Create classification service instance"""
        return ClassificationService()

    def test_service_initialization(self, classification_svc):
        """Test classification service initialization"""
        assert not classification_svc.is_running
        assert classification_svc.classification_task is None
        assert classification_svc.classification_interval_ms == 500
        assert len(classification_svc.classification_history) == 0

    @pytest.mark.asyncio
    async def test_start_stop_classification_loop(self, classification_svc):
        """Test starting and stopping classification loop"""
        # Mock YAMNet service
        with patch('app.services.classification_service.yamnet_service') as mock_yamnet:
            mock_yamnet.is_initialized = True
            mock_yamnet.initialize = AsyncMock(return_value=True)

            # Start service
            result = await classification_svc.start_classification_loop()
            assert result
            assert classification_svc.is_running

            # Stop service
            await classification_svc.stop_classification_loop()
            assert not classification_svc.is_running

    @pytest.mark.asyncio
    async def test_force_classification(self, classification_svc):
        """Test force classification functionality"""
        # Mock dependencies
        with patch('app.services.classification_service.yamnet_service') as mock_yamnet, \
             patch('app.services.classification_service.audio_buffer') as mock_buffer, \
             patch('app.services.classification_service.websocket_service') as mock_ws:

            # Setup mocks
            mock_yamnet.is_initialized = True
            mock_buffer.get_fill_ratio.return_value = 1.0
            mock_buffer.get_full_window.return_value = np.random.rand(16000).astype(np.float32)

            # Mock classification result
            mock_result = MagicMock()
            mock_result.confidence = 0.8
            mock_yamnet.classify_audio = AsyncMock(return_value=mock_result)
            
            # Start the classification service
            classification_svc.is_running = True

            # Test force classification
            result = await classification_svc.force_classification()

            assert result is not None
            mock_yamnet.classify_audio.assert_called_once()

    def test_smoothing_disabled(self, classification_svc):
        """Test classification without smoothing"""
        classification_svc.enable_smoothing = False

        # Add some mock history
        for i in range(5):
            entry = MagicMock()
            entry.label = f"label_{i % 3}"  # Some variety
            entry.confidence = 0.8
            classification_svc.classification_history.append(entry)

        # Test smoothing (should return None when disabled)
        result = classification_svc._smooth_classification_result()
        assert result is None

    def test_smoothing_enabled(self, classification_svc):
        """Test classification with smoothing"""
        classification_svc.enable_smoothing = True

        # Add mock history with majority class
        majority_label = "speech"
        for i in range(5):
            entry = MagicMock()
            entry.label = majority_label if i < 4 else "music"  # 4 out of 5 are speech
            entry.confidence = 0.8
            entry.timestamp = time.time()
            entry.top_k_labels = [(majority_label, 0.8)]
            classification_svc.classification_history.append(entry)

        # Test smoothing
        result = classification_svc._smooth_classification_result()

        assert result is not None
        assert result.label == majority_label

    def test_get_recent_classifications(self, classification_svc):
        """Test retrieving recent classifications"""
        # Add mock history
        for i in range(3):
            entry = MagicMock()
            entry.timestamp = time.time()
            entry.label = f"label_{i}"
            entry.confidence = 0.8
            entry.top_k_labels = [(f"label_{i}", 0.8)]
            classification_svc.classification_history.append(entry)

        recent = classification_svc.get_recent_classifications(limit=2)

        assert len(recent) == 2
        assert all(isinstance(item, dict) for item in recent)


class TestIntegration:
    """Integration tests for YAMNet components"""

    @pytest.mark.asyncio
    async def test_full_pipeline_integration(self):
        """Test full integration of audio buffer -> YAMNet -> classification"""
        # This would be a comprehensive integration test
        # For now, we'll test the basic setup

        # Ensure services can be imported
        from app.services.yamnet_service import yamnet_service
        from app.services.classification_service import classification_service
        from app.services.audio_buffer_service import audio_buffer

        # Test that services have expected attributes
        assert hasattr(yamnet_service, 'initialize')
        assert hasattr(yamnet_service, 'classify_audio')
        assert hasattr(classification_service, 'start_classification_loop')
        assert hasattr(audio_buffer, 'add_samples')

        # Test that global instances exist
        assert yamnet_service is not None
        assert classification_service is not None
        assert audio_buffer is not None

    def test_service_dependencies(self):
        """Test that services have proper dependencies"""
        # Test YAMNet service dependencies
        assert hasattr(yamnet_service, 'model')
        assert hasattr(yamnet_service, 'class_names')
        assert hasattr(yamnet_service, 'sample_rate')
        assert yamnet_service.sample_rate == 16000

        # Test classification service dependencies
        assert hasattr(classification_service, 'classification_history')
        assert hasattr(classification_service, 'classification_interval_ms')
        assert hasattr(classification_service, 'enable_smoothing')

    @pytest.mark.asyncio
    async def test_service_lifecycle(self):
        """Test service startup and shutdown lifecycle"""
        # Test YAMNet service lifecycle
        await yamnet_service.initialize()
        # Note: initialize may fail in test environment due to TF dependencies

        # Test shutdown (should not raise exceptions)
        await yamnet_service.shutdown()
        await classification_service.shutdown()

        assert not yamnet_service.is_initialized
        assert not classification_service.is_running


class TestAPIEndpoints:
    """Test API endpoints (integration with FastAPI)"""

    def test_yamnet_status_endpoint(self):
        """Test YAMNet status endpoint structure"""
        # This would test the actual FastAPI endpoint
        # For now, just test the service methods that would be called

        health = yamnet_service.get_model_health()
        metrics = yamnet_service.get_model_metrics()

        assert isinstance(health, dict)
        assert isinstance(metrics, dict)
        assert "status" in health
        assert "total_inferences" in metrics

    def test_classification_recent_endpoint(self):
        """Test recent classifications endpoint structure"""
        # Test the service method that would be called by the endpoint
        recent = classification_service.get_recent_classifications(limit=5)

        assert isinstance(recent, list)
        # May be empty in test environment


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])
