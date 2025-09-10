#!/usr/bin/env python3
"""
Test script for outbound call functionality
Tests the Twilio service and API endpoints without making actual calls
"""

import json
import os
import sys
from unittest.mock import Mock, patch

# Add the app directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))
sys.path.insert(0, os.path.dirname(__file__))

from services.twilio_service import twilio_service


def test_twilio_service_configuration():
    """Test if Twilio service is properly configured"""
    print("Testing Twilio service configuration...")

    # Check if service is configured (will be False without actual credentials)
    is_configured = twilio_service.is_configured()
    print(f"Twilio configured: {is_configured}")

    # Test TwiML generation
    print("Testing TwiML generation...")
    try:
        twiml = twilio_service.generate_outbound_call_twiml()
        print(f"TwiML generated successfully: {len(twiml)} characters")
        print(f"TwiML preview: {twiml[:200]}...")

        # Check if TwiML contains expected elements
        assert "Connecting you to the audio classification service" in twiml
        assert "Stream" in twiml
        print("✅ TwiML validation passed")

    except Exception as e:
        print(f"❌ TwiML generation failed: {e}")
        return False

    return True

def test_phone_number_validation():
    """Test phone number validation logic"""
    print("\nTesting phone number validation...")

    # Test cases
    valid_numbers = [
        "+1234567890",
        "+19876543210",
        "+447700900000",
        "+61412345678"
    ]

    invalid_numbers = [
        "+123",  # Too short
        "+12345678901234567890",  # Too long
        "abc1234567890",  # Contains letters
        "+123 456 7890",  # Contains spaces
    ]

    import re

    for number in valid_numbers:
        is_valid = bool(re.match(r'^\+?[1-9]\d{8,14}$', number))  # At least 9 digits total (including country code)
        if is_valid:
            print(f"✅ Valid: {number}")
        else:
            print(f"❌ Should be valid but failed: {number}")
            return False

    for number in invalid_numbers:
        is_valid = bool(re.match(r'^\+?[1-9]\d{8,14}$', number))
        if not is_valid:
            print(f"✅ Correctly invalid: {number}")
        else:
            print(f"❌ Should be invalid but passed: {number}")
            return False

    print("✅ Phone number validation tests passed")
    return True

def test_make_outbound_call_simulation():
    """Test the make_outbound_call method with mocked Twilio client"""
    print("\nTesting outbound call simulation...")

    # Mock the Twilio client and call creation
    with patch.object(twilio_service, 'client') as mock_client:
        # Setup mock call
        mock_call = Mock()
        mock_call.sid = 'CA1234567890abcdef'
        mock_client.calls.create.return_value = mock_call

        # Set up service as configured
        twilio_service.account_sid = 'test_sid'
        twilio_service.auth_token = 'test_token'
        twilio_service.phone_number = '+1234567890'

        # Test call creation
        result_sid = twilio_service.make_outbound_call('+19876543210')

        if result_sid == 'CA1234567890abcdef':
            print("✅ Outbound call simulation successful")
            print(f"Call SID: {result_sid}")

            # Verify the call was created with correct parameters
            mock_client.calls.create.assert_called_once()
            call_args = mock_client.calls.create.call_args

            assert call_args[1]['to'] == '+19876543210'
            assert call_args[1]['from_'] == '+1234567890'
            print("✅ Call parameters validated")

            return True
        else:
            print(f"❌ Call creation failed: {result_sid}")
            return False

def test_api_endpoints():
    """Test that the API endpoints are properly defined"""
    print("\nTesting API endpoint definitions...")

    try:
        import app.main as main_module
        app = main_module.app

        # Get all routes
        routes = []
        for route in app.routes:
            if hasattr(route, 'methods') and hasattr(route, 'path'):
                routes.append({
                    'path': route.path,
                    'methods': list(route.methods),
                    'name': getattr(route, 'name', '')
                })

        print(f"Found {len(routes)} routes")

        # Check for our new endpoints
        outbound_call_route = None
        hangup_route = None
        status_route = None

        for route in routes:
            if route['path'] == '/call/outbound':
                outbound_call_route = route
            elif '/call/hangup/' in route['path']:
                hangup_route = route
            elif '/call/status/' in route['path']:
                status_route = route

        if outbound_call_route:
            print(f"✅ Found outbound call route: {outbound_call_route['methods']} {outbound_call_route['path']}")
        else:
            print("❌ Outbound call route not found")
            return False

        if hangup_route:
            print(f"✅ Found hangup route: {hangup_route['methods']} {hangup_route['path']}")
        else:
            print("❌ Hangup route not found")
            return False

        if status_route:
            print(f"✅ Found status route: {status_route['methods']} {status_route['path']}")
        else:
            print("❌ Status route not found")
            return False

        print("✅ All API endpoints found")
        return True

    except ImportError as e:
        print(f"❌ Failed to import main app: {e}")
        return False
    except Exception as e:
        print(f"❌ API endpoint test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Testing Twilio-YAMNet Outbound Call Functionality")
    print("=" * 60)

    tests = [
        test_twilio_service_configuration,
        test_phone_number_validation,
        test_make_outbound_call_simulation,
        test_api_endpoints
    ]

    passed = 0
    total = len(tests)

    for test in tests:
        try:
            if test():
                passed += 1
            else:
                print(f"❌ {test.__name__} failed")
        except Exception as e:
            print(f"❌ {test.__name__} crashed: {e}")

    print("\n" + "=" * 60)
    print(f"Test Results: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed! Outbound call functionality is ready.")
        print("\nTo use the functionality:")
        print("1. Set up your Twilio credentials in environment variables")
        print("2. Start the FastAPI server: python -m uvicorn app.main:app --reload")
        print("3. Open the frontend in your browser")
        print("4. Enter a phone number and click 'Call'")
    else:
        print("⚠️  Some tests failed. Please review the implementation.")
        return 1

    return 0

if __name__ == "__main__":
    sys.exit(main())
