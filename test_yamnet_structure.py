#!/usr/bin/env python3
"""
YAMNet Structure Test
Test the service structure and interfaces without requiring TensorFlow
"""

import sys
import os
import inspect

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

def test_service_structure():
    """Test that services have the expected structure"""
    print("🔧 Testing YAMNet Service Structure...")

    try:
        # Import services (this will work even without TF installed)
        from services.yamnet_service import yamnet_service
        from services.classification_service import classification_service
        from services.audio_buffer_service import audio_buffer

        print("   ✅ Services imported successfully")

        # Test YAMNet service structure
        print("\n1. Testing YAMNet service structure...")

        # Check required attributes
        required_attrs = [
            'model', 'class_names', 'sample_rate', 'window_samples',
            'is_initialized', 'initialize', 'classify_audio',
            'get_model_health', 'get_model_metrics'
        ]

        for attr in required_attrs:
            assert hasattr(yamnet_service, attr), f"Missing attribute: {attr}"
            print(f"   ✅ Has {attr}")

        # Check attribute values
        assert yamnet_service.sample_rate == 16000, f"Expected sample_rate=16000, got {yamnet_service.sample_rate}"
        assert yamnet_service.window_samples == 16000, f"Expected window_samples=16000, got {yamnet_service.window_samples}"
        print("   ✅ Attribute values correct")

        # Test Classification service structure
        print("\n2. Testing Classification service structure...")

        classification_attrs = [
            'is_running', 'classification_task', 'classification_history',
            'start_classification_loop', 'stop_classification_loop',
            'get_classification_stats', 'get_classification_health'
        ]

        for attr in classification_attrs:
            assert hasattr(classification_service, attr), f"Missing attribute: {attr}"
            print(f"   ✅ Has {attr}")

        # Test Audio Buffer service structure
        print("\n3. Testing Audio Buffer service structure...")

        buffer_attrs = [
            'buffer_size', 'sample_rate', 'add_samples', 'get_full_window',
            'get_fill_ratio', 'get_stats', 'get_buffer_health'
        ]

        for attr in buffer_attrs:
            assert hasattr(audio_buffer, attr), f"Missing attribute: {attr}"
            print(f"   ✅ Has {attr}")

        print("\n✅ All service structures validated!")

        return True

    except Exception as e:
        print(f"❌ Structure test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_method_signatures():
    """Test that methods have expected signatures"""
    print("\n📋 Testing Method Signatures...")

    try:
        from services.yamnet_service import YamnetService
        from services.classification_service import ClassificationService

        # Test YAMNet service methods
        print("\n1. Testing YAMNet service methods...")

        # Check key method signatures
        yamnet_methods = {
            'initialize': 'async',
            'classify_audio': 'async',
            'classify_audio_batch': 'async',
            'get_model_health': 'sync',
            'get_model_metrics': 'sync',
            'get_performance_profile': 'sync'
        }

        for method_name, expected_type in yamnet_methods.items():
            method = getattr(YamnetService, method_name)
            is_async = inspect.iscoroutinefunction(method)

            if expected_type == 'async' and not is_async:
                raise AssertionError(f"Method {method_name} should be async but isn't")
            elif expected_type == 'sync' and is_async:
                raise AssertionError(f"Method {method_name} should be sync but is async")

            print(f"   ✅ {method_name} is {expected_type}")

        # Test Classification service methods
        print("\n2. Testing Classification service methods...")

        classification_methods = {
            'start_classification_loop': 'async',
            'stop_classification_loop': 'async',
            'force_classification': 'async',
            'get_classification_stats': 'sync',
            'get_recent_classifications': 'sync'
        }

        for method_name, expected_type in classification_methods.items():
            method = getattr(ClassificationService, method_name)
            is_async = inspect.iscoroutinefunction(method)

            if expected_type == 'async' and not is_async:
                raise AssertionError(f"Method {method_name} should be async but isn't")
            elif expected_type == 'sync' and is_async:
                raise AssertionError(f"Method {method_name} should be sync but is async")

            print(f"   ✅ {method_name} is {expected_type}")

        print("\n✅ All method signatures validated!")

        return True

    except Exception as e:
        print(f"❌ Method signature test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_data_structures():
    """Test that data structures are properly defined"""
    print("\n📊 Testing Data Structures...")

    try:
        from services.yamnet_service import ClassificationResult, ModelMetrics
        from services.classification_service import ClassificationHistory

        print("\n1. Testing ClassificationResult...")

        # Test ClassificationResult creation
        result = ClassificationResult(
            label="test_label",
            confidence=0.85,
            timestamp=1234567890.0,
            top_k_labels=[("test_label", 0.85), ("other", 0.15)],
            model_version="YAMNet_v1",
            processing_time_ms=50.0
        )

        assert result.label == "test_label"
        assert result.confidence == 0.85
        assert result.model_version == "YAMNet_v1"
        print("   ✅ ClassificationResult structure correct")

        print("\n2. Testing ModelMetrics...")

        # Test ModelMetrics creation
        metrics = ModelMetrics()
        assert metrics.total_inferences == 0
        assert metrics.average_inference_time_ms == 0.0
        print("   ✅ ModelMetrics structure correct")

        print("\n3. Testing ClassificationHistory...")

        # Test ClassificationHistory creation
        history = ClassificationHistory(
            timestamp=1234567890.0,
            label="speech",
            confidence=0.9,
            top_k_labels=[("speech", 0.9)]
        )

        assert history.label == "speech"
        assert history.confidence == 0.9
        print("   ✅ ClassificationHistory structure correct")

        print("\n✅ All data structures validated!")

        return True

    except Exception as e:
        print(f"❌ Data structure test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_integration_points():
    """Test integration points between services"""
    print("\n🔗 Testing Integration Points...")

    try:
        from services.yamnet_service import yamnet_service
        from services.classification_service import classification_service
        from services.audio_buffer_service import audio_buffer

        print("\n1. Testing service integration...")

        # Test that classification service can access yamnet service
        # This tests the import structure
        assert yamnet_service is not None
        assert classification_service is not None
        assert audio_buffer is not None
        print("   ✅ Services can be imported together")

        # Test that classification service has access to audio buffer
        # (this would be tested at runtime, but we can check the structure)
        assert hasattr(classification_service, 'classification_history')
        print("   ✅ Classification service has internal state")

        print("\n2. Testing API compatibility...")

        # Test that services have methods expected by API endpoints
        api_methods = [
            ('yamnet_service', 'get_model_health'),
            ('yamnet_service', 'get_model_metrics'),
            ('yamnet_service', 'get_performance_profile'),
            ('yamnet_service', 'optimize_for_performance'),
            ('yamnet_service', 'preload_model'),
            ('classification_service', 'get_classification_health'),
            ('classification_service', 'get_recent_classifications'),
            ('classification_service', 'force_classification'),
            ('audio_buffer', 'get_fill_ratio'),
            ('audio_buffer', 'get_stats')
        ]

        for service_name, method_name in api_methods:
            service = globals()[service_name]
            assert hasattr(service, method_name), f"Service {service_name} missing method {method_name}"
            print(f"   ✅ {service_name}.{method_name} available for API")

        print("\n✅ All integration points validated!")

        return True

    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all structure tests"""
    print("🚀 YAMNet Structure Validation Suite")
    print("=" * 45)

    tests = [
        ("Service Structure", test_service_structure),
        ("Method Signatures", test_method_signatures),
        ("Data Structures", test_data_structures),
        ("Integration Points", test_integration_points)
    ]

    passed = 0
    total = len(tests)

    for test_name, test_func in tests:
        try:
            print(f"\n🧪 Running {test_name} Test...")
            if test_func():
                passed += 1
                print(f"✅ {test_name} Test PASSED")
            else:
                print(f"❌ {test_name} Test FAILED")
        except Exception as e:
            print(f"❌ {test_name} Test FAILED with exception: {e}")

    print("\n" + "=" * 45)
    print(f"📊 Test Results: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All structure tests completed successfully!")
        print("\n📋 Validation Summary:")
        print("   • Service structure and attributes")
        print("   • Method signatures and async/sync correctness")
        print("   • Data structure definitions")
        print("   • Integration points between services")
        print("   • API endpoint compatibility")
        return 0
    else:
        print("⚠️  Some tests failed. Please review the implementation.")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
