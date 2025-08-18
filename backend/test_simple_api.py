#!/usr/bin/env python3
"""
Simple test script for the TEST MODE API endpoints
"""

import requests
import json

def test_health():
    """Test the health endpoint"""
    try:
        response = requests.get('http://127.0.0.1:5001/api/health')
        print(f"Health check: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Status: {data.get('status')}")
            print(f"✅ Mode: {data.get('mode')}")
            print(f"✅ Service: {data.get('service')}")
        else:
            print(f"❌ Error: {response.text}")
    except Exception as e:
        print(f"❌ Health check failed: {e}")

def test_translate_text():
    """Test the text translation endpoint"""
    try:
        data = {
            'text': 'Hello world',
            'target_language': 'ta'
        }
        response = requests.post('http://127.0.0.1:5001/api/translate-text', json=data)
        print(f"Text translation: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Success: {data.get('success')}")
            print(f"✅ Original: {data.get('original_text')}")
            print(f"✅ Translated: {data.get('translatedText')}")
        else:
            print(f"❌ Error: {response.text}")
    except Exception as e:
        print(f"❌ Text translation failed: {e}")

def test_speech_translation():
    """Test the speech translation endpoint"""
    try:
        data = {
            'target_language': 'ta'
        }
        response = requests.post('http://127.0.0.1:5001/api/test-speech', json=data)
        print(f"Speech translation: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Success: {data.get('success')}")
            print(f"✅ Transcribed: {data.get('transcribedText')}")
            print(f"✅ Translated: {data.get('translatedText')}")
        else:
            print(f"❌ Error: {response.text}")
    except Exception as e:
        print(f"❌ Speech translation failed: {e}")

def test_supported_languages():
    """Test the supported languages endpoint"""
    try:
        response = requests.get('http://127.0.0.1:5001/api/supported-languages')
        print(f"Supported languages: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            languages = data.get('languages', [])
            print(f"✅ Found {len(languages)} languages:")
            for lang in languages:
                print(f"   - {lang.get('name')} ({lang.get('code')}): {lang.get('native_name')}")
        else:
            print(f"❌ Error: {response.text}")
    except Exception as e:
        print(f"❌ Supported languages failed: {e}")

if __name__ == '__main__':
    print("🧪 Testing TEST MODE API endpoints...")
    print("=" * 50)
    
    test_health()
    print("-" * 30)
    
    test_supported_languages()
    print("-" * 30)
    
    test_translate_text()
    print("-" * 30)
    
    test_speech_translation()
    print("-" * 30)
    
    print("🧪 Test completed!")
    print("\n💡 If all tests pass, your backend is working!")
    print("🌐 You can now test speech recording in your frontend.")
