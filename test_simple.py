#!/usr/bin/env python3
"""
Simple test for outbound call functionality
"""

import re


def test_phone_validation():
    """Test phone number validation"""
    print("Testing phone number validation...")

    pattern = r'^\+[1-9]\d{8,14}$'

    valid = ["+1234567890", "+19876543210", "+447700900000"]
    invalid = ["+123", "1234567890", "abc123", "+123 456 7890"]

    for num in valid:
        if re.match(pattern, num):
            print(f"✅ {num}")
        else:
            print(f"❌ {num} should be valid")
            return False

    for num in invalid:
        if not re.match(pattern, num):
            print(f"✅ {num} correctly invalid")
        else:
            print(f"❌ {num} should be invalid")
            return False

    return True

def test_twiml_generation():
    """Test TwiML generation without dependencies"""
    print("\nTesting TwiML generation...")

    try:
        from twilio.twiml.voice_response import VoiceResponse

        response = VoiceResponse()
        response.say("Connecting you to the audio classification service.")
        response.start().stream(url="http://localhost:8000/twilio/stream")
        response.pause(length=60)
        response.say("Audio classification is active. Speak or play sounds to see results.")
        response.pause(length=300)
        response.say("Thank you for using the audio classification service.")
        response.hangup()

        twiml = str(response)
        print(f"TwiML generated: {len(twiml)} characters")

        # Check key elements
        checks = [
            "Connecting you to the audio classification service" in twiml,
            "Stream" in twiml,
            "Pause" in twiml,
            "Hangup" in twiml
        ]

        if all(checks):
            print("✅ TwiML validation passed")
            return True
        else:
            print("❌ TwiML validation failed")
            return False

    except ImportError:
        print("❌ Twilio not available for TwiML test")
        return False

def main():
    print("🚀 Simple Outbound Call Tests")
    print("=" * 40)

    tests = [test_phone_validation, test_twiml_generation]
    passed = 0

    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ {test.__name__} crashed: {e}")

    print(f"\nResults: {passed}/{len(tests)} passed")

    if passed == len(tests):
        print("🎉 Core functionality tests passed!")
    else:
        print("⚠️  Some tests failed")

    return passed == len(tests)

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
