#!/usr/bin/env python3
"""
Test script to verify server functionality
"""

import requests
import json
import time
import sys

def wait_for_server(timeout=30):
    """Wait for server to start"""
    print("\nWaiting for server to start...")
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            response = requests.get('http://127.0.0.1:5001/api/health')
            if response.status_code == 200:
                print("✅ Server is running!")
                return True
        except:
            time.sleep(1)
            print(".", end="", flush=True)
    print("\n❌ Server did not start within timeout")
    return False

def test_health():
    """Test health endpoint"""
    try:
        response = requests.get('http://127.0.0.1:5001/api/health')
        print("\nHealth check:")
        print(f"Status code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Status: {data.get('status')}")
            print(f"Message: {data.get('message')}")
            print(f"Mode: {data.get('mode')}")
            return True
        else:
            print(f"Error: {response.text}")
            return False
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_text_translation():
    """Test text translation"""
    try:
        data = {
            'text': 'Hello world',
            'target_language': 'ta'
        }
        response = requests.post('http://127.0.0.1:5001/api/translate-text', json=data)
        print("\nText translation:")
        print(f"Status code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            print(f"Original: {data.get('original_text')}")
            print(f"Translated: {data.get('translatedText')}")
            return True
        else:
            print(f"Error: {response.text}")
            return False
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_speech_translation():
    """Test speech translation"""
    try:
        # Create a test audio file
        audio_data = b'RIFF' + (1000).to_bytes(4, 'little') + b'WAVE' + b'fmt ' + (16).to_bytes(4, 'little')
        audio_data += (1).to_bytes(2, 'little')  # PCM format
        audio_data += (1).to_bytes(2, 'little')  # Mono
        audio_data += (44100).to_bytes(4, 'little')  # Sample rate
        audio_data += (88200).to_bytes(4, 'little')  # Byte rate
        audio_data += (2).to_bytes(2, 'little')  # Block align
        audio_data += (16).to_bytes(2, 'little')  # Bits per sample
        audio_data += b'data' + (100).to_bytes(4, 'little') + b'\x00' * 100
        
        files = {
            'audio': ('test.wav', audio_data, 'audio/wav')
        }
        data = {
            'target_language': 'ta'
        }
        
        response = requests.post('http://127.0.0.1:5001/api/translate-speech', files=files, data=data)
        print("\nSpeech translation:")
        print(f"Status code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            print(f"Transcribed: {data.get('transcribedText')}")
            print(f"Translated: {data.get('translatedText')}")
            return True
        else:
            print(f"Error: {response.text}")
            return False
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_test_speech():
    """Test test-speech endpoint"""
    try:
        data = {
            'target_language': 'ta'
        }
        response = requests.post('http://127.0.0.1:5001/api/test-speech', json=data)
        print("\nTest speech:")
        print(f"Status code: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            print(f"Transcribed: {data.get('transcribedText')}")
            print(f"Translated: {data.get('translatedText')}")
            return True
        else:
            print(f"Error: {response.text}")
            return False
    except Exception as e:
        print(f"Error: {e}")
        return False

def main():
    """Main test function"""
    print("\n🧪 Testing server functionality...")
    print("=" * 50)
    
    # Wait for server
    if not wait_for_server():
        print("\n❌ Server is not running!")
        print("Please start the server using:")
        print("python test_server.py")
        return 1
    
    # Run tests
    tests = [
        ("Health Check", test_health),
        ("Text Translation", test_text_translation),
        ("Speech Translation", test_speech_translation),
        ("Test Speech", test_test_speech)
    ]
    
    passed = 0
    total = len(tests)
    
    print("\nRunning tests...")
    for name, test in tests:
        print(f"\n{'-'*20} {name} {'-'*20}")
        if test():
            passed += 1
            print(f"✅ {name} passed!")
        else:
            print(f"❌ {name} failed!")
    
    # Print summary
    print("\n" + "="*50)
    print(f"Test Summary: {passed}/{total} passed")
    
    if passed == total:
        print("\n✨ All tests passed! ✨")
        print("💡 Your server is working perfectly!")
        print("🌐 You can now use the frontend with confidence.")
        return 0
    else:
        print("\n❌ Some tests failed!")
        print("Please check the errors above.")
        return 1

if __name__ == '__main__':
    sys.exit(main())
