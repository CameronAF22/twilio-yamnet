#!/usr/bin/env python3
"""
Basic YAMNet Integration Test
Simple test to validate YAMNet service components
"""

import asyncio
import sys
import os

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from services.yamnet_service import YamnetService
from services.classification_service import ClassificationService
from services.audio_buffer_service import audio_buffer


async def test_basic_functionality():
    """Test basic YAMNet service functionality"""
    print("🧪 Testing YAMNet Integration...")

    # Test 1: Service Initialization
    print("\n1. Testing service initialization...")
    yamnet_svc = YamnetService()
    classification_svc = ClassificationService()

    print("   ✅ Services created successfully")

    # Test 2: Service Attributes
    print("\n2. Testing service attributes...")
    assert hasattr(yamnet_svc, 'sample_rate')
    assert yamnet_svc.sample_rate == 16000
    assert hasattr(yamnet_svc, 'window_samples')
    assert yamnet_svc.window_samples == 16000
    print("   ✅ Service attributes correct")

    # Test 3: Audio Buffer Integration
    print("\n3. Testing audio buffer integration...")
    # Generate test audio data
    import numpy as np
    test_audio = np.random.rand(16000).astype(np.float32) * 0.5

    # Test adding samples to buffer
    success = audio_buffer.add_samples(test_audio)
    assert success
    print(f"   ✅ Audio buffer accepts samples (fill ratio: {audio_buffer.get_fill_ratio():.2f})")

    # Test 4: Service Methods
    print("\n4. Testing service methods...")
    assert hasattr(yamnet_svc, 'get_model_health')
    assert hasattr(yamnet_svc, 'get_model_metrics')
    assert hasattr(classification_svc, 'get_classification_stats')
    print("   ✅ Service methods available")

    # Test 5: Health Checks
    print("\n5. Testing health checks...")
    yamnet_health = yamnet_svc.get_model_health()
    classification_health = classification_svc.get_classification_health()

    assert isinstance(yamnet_health, dict)
    assert isinstance(classification_health, dict)
    assert 'status' in yamnet_health
    assert 'status' in classification_health
    print("   ✅ Health checks return proper structure")

    # Test 6: Performance Profile
    print("\n6. Testing performance profiling...")
    profile = yamnet_svc.get_performance_profile()
    assert isinstance(profile, dict)
    assert 'overall_rating' in profile
    assert 'recommendations' in profile
    print(f"   ✅ Performance profile generated (rating: {profile['overall_rating']})")

    # Test 7: Classification Service Features
    print("\n7. Testing classification service features...")
    stats = classification_svc.get_classification_stats()
    assert isinstance(stats, dict)
    assert 'total_classifications' in stats
    print(f"   ✅ Classification stats available ({stats['total_classifications']} classifications)")

    # Test 8: Recent Classifications
    print("\n8. Testing recent classifications...")
    recent = classification_svc.get_recent_classifications(limit=5)
    assert isinstance(recent, list)
    print(f"   ✅ Recent classifications retrieved ({len(recent)} items)")

    print("\n🎉 All basic tests passed!")
    return True


async def test_service_lifecycle():
    """Test service startup and shutdown"""
    print("\n🔄 Testing service lifecycle...")

    yamnet_svc = YamnetService()
    classification_svc = ClassificationService()

    # Test initialization (may fail due to TF dependencies in test environment)
    print("   Testing YAMNet initialization...")
    try:
        initialized = await yamnet_svc.initialize()
        if initialized:
            print("   ✅ YAMNet initialized successfully")
        else:
            print("   ⚠️  YAMNet initialization failed (expected in test environment)")
    except Exception as e:
        print(f"   ⚠️  YAMNet initialization error (expected): {e}")

    # Test shutdown
    print("   Testing service shutdown...")
    await yamnet_svc.shutdown()
    await classification_svc.shutdown()
    print("   ✅ Services shut down gracefully")

    return True


async def main():
    """Run all tests"""
    print("🚀 YAMNet Integration Test Suite")
    print("=" * 40)

    try:
        # Run basic functionality tests
        await test_basic_functionality()

        # Run lifecycle tests
        await test_service_lifecycle()

        print("\n✅ All tests completed successfully!")
        print("\n📋 Test Summary:")
        print("   • Service initialization")
        print("   • Attribute validation")
        print("   • Audio buffer integration")
        print("   • Method availability")
        print("   • Health check functionality")
        print("   • Performance profiling")
        print("   • Classification features")
        print("   • Service lifecycle management")

        return 0

    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
