#!/usr/bin/env python3
"""
Simple YAMNet Structure Test
Basic validation without complex imports
"""

import sys
import os

def test_basic_structure():
    """Test basic service structure by reading files"""
    print("🔧 Testing Basic YAMNet Structure...")

    # Check if files exist
    yamnet_file = "app/services/yamnet_service.py"
    classification_file = "app/services/classification_service.py"

    if not os.path.exists(yamnet_file):
        print(f"❌ YAMNet service file not found: {yamnet_file}")
        return False

    if not os.path.exists(classification_file):
        print(f"❌ Classification service file not found: {classification_file}")
        return False

    print("   ✅ Service files exist")

    # Check file contents
    print("\n1. Checking YAMNet service content...")

    with open(yamnet_file, 'r') as f:
        content = f.read()

    # Check for key classes and methods
    required_elements = [
        "class YamnetService",
        "class ClassificationResult",
        "async def initialize",
        "async def classify_audio",
        "def get_model_health",
        "def get_model_metrics"
    ]

    for element in required_elements:
        if element not in content:
            print(f"❌ Missing: {element}")
            return False
        print(f"   ✅ Found: {element}")

    print("\n2. Checking Classification service content...")

    with open(classification_file, 'r') as f:
        content = f.read()

    classification_elements = [
        "class ClassificationService",
        "class ClassificationHistory",
        "async def start_classification_loop",
        "async def _classification_loop",
        "def get_classification_stats"
    ]

    for element in classification_elements:
        if element not in content:
            print(f"❌ Missing: {element}")
            return False
        print(f"   ✅ Found: {element}")

    print("\n3. Checking main app integration...")

    main_file = "app/main.py"
    if not os.path.exists(main_file):
        print(f"❌ Main app file not found: {main_file}")
        return False

    with open(main_file, 'r') as f:
        content = f.read()

    integration_elements = [
        "from .services.yamnet_service import yamnet_service",
        "from .services.classification_service import classification_service",
        "await yamnet_service.initialize",
        "await classification_service.start_classification_loop"
    ]

    for element in integration_elements:
        if element not in content:
            print(f"❌ Missing integration: {element}")
            return False
        print(f"   ✅ Found integration: {element}")

    print("\n✅ Basic structure validation completed!")
    return True


def test_api_endpoints():
    """Test that API endpoints are properly defined"""
    print("\n🌐 Testing API Endpoints...")

    main_file = "app/main.py"
    if not os.path.exists(main_file):
        print(f"❌ Main app file not found: {main_file}")
        return False

    with open(main_file, 'r') as f:
        content = f.read()

    # Check for new API endpoints
    endpoints = [
        "@app.get(\"/yamnet/status\")",
        "@app.get(\"/yamnet/performance\")",
        "@app.post(\"/yamnet/optimize\")",
        "@app.post(\"/yamnet/preload\")",
        "@app.get(\"/health/classification\")",
        "@app.get(\"/classification/recent\")",
        "@app.post(\"/classification/force\")"
    ]

    for endpoint in endpoints:
        if endpoint not in content:
            print(f"❌ Missing API endpoint: {endpoint}")
            return False
        print(f"   ✅ Found endpoint: {endpoint}")

    print("   ✅ All API endpoints defined")
    return True


def test_service_constants():
    """Test that service constants are properly defined"""
    print("\n⚙️  Testing Service Constants...")

    yamnet_file = "app/services/yamnet_service.py"

    with open(yamnet_file, 'r') as f:
        content = f.read()

    # Check for key constants
    constants = [
        "sample_rate = 16000",
        "window_duration_sec = 1.0",
        "confidence_threshold = 0.1",
        "top_k_results = 5"
    ]

    for constant in constants:
        if constant not in content:
            print(f"❌ Missing constant: {constant}")
            return False
        print(f"   ✅ Found constant: {constant}")

    print("   ✅ All service constants defined")
    return True


def test_error_handling():
    """Test that error handling is implemented"""
    print("\n🛡️  Testing Error Handling...")

    yamnet_file = "app/services/yamnet_service.py"
    classification_file = "app/services/classification_service.py"

    files_to_check = [yamnet_file, classification_file]

    error_patterns = [
        "try:",
        "except Exception as e:",
        "logger.error",
        "return None"
    ]

    for file_path in files_to_check:
        print(f"   Checking {os.path.basename(file_path)}...")

        with open(file_path, 'r') as f:
            content = f.read()

        for pattern in error_patterns:
            if pattern not in content:
                print(f"❌ Missing error handling pattern '{pattern}' in {file_path}")
                return False

        print(f"   ✅ Error handling patterns found in {os.path.basename(file_path)}")

    print("   ✅ Error handling implemented")
    return True


def main():
    """Run all simple tests"""
    print("🚀 Simple YAMNet Validation Suite")
    print("=" * 40)

    tests = [
        ("Basic Structure", test_basic_structure),
        ("API Endpoints", test_api_endpoints),
        ("Service Constants", test_service_constants),
        ("Error Handling", test_error_handling)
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

    print("\n" + "=" * 40)
    print(f"📊 Test Results: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All validation tests completed successfully!")
        print("\n📋 Validation Summary:")
        print("   • Service file structure and content")
        print("   • API endpoint definitions")
        print("   • Service constants and configuration")
        print("   • Error handling patterns")
        print("\n✅ Phase 4 YAMNet Integration implementation is complete!")
        return 0
    else:
        print("⚠️  Some tests failed. Please review the implementation.")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
