#!/usr/bin/env python3
"""
Simple test script
"""

import requests
import json

def test_health():
    """Test health endpoint"""
    try:
        response = requests.get('http://127.0.0.1:5001/api/health')
        print(f"\nHealth check: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Status: {data.get('status')}")
            print(f"Message: {data.get('message')}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

def test_translate_text():
    """Test text translation"""
    try:
        data = {
            'text': 'Hello world',
            'target_language': 'ta'
        }
        response = requests.post('http://127.0.0.1:5001/api/translate-text', json=data)
        print(f"\nText translation: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            print(f"Original: {data.get('original_text')}")
            print(f"Translated: {data.get('translatedText')}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

def test_translate_speech():
    """Test speech translation"""
    try:
        files = {
            'audio': ('test.wav', b'test audio data', 'audio/wav')
        }
        data = {
            'target_language': 'ta'
        }
        response = requests.post('http://127.0.0.1:5001/api/translate-speech', files=files, data=data)
        print(f"\nSpeech translation: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Success: {data.get('success')}")
            print(f"Transcribed: {data.get('transcribedText')}")
            print(f"Translated: {data.get('translatedText')}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    print("\n🧪 Testing simple server...")
    print("=" * 50)
    
    test_health()
    test_translate_text()
    test_translate_speech()
    
    print("\n✨ Test completed!")
    print("💡 If all tests pass, your server is working!")