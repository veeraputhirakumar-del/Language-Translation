#!/usr/bin/env python3
"""
Simple test script to test the API endpoints
"""

import requests
import json

def test_health():
    """Test the health endpoint"""
    try:
        response = requests.get('http://localhost:5001/api/health')
        print(f"Health check: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {response.json()}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Health check failed: {e}")

def test_translate_text():
    """Test the text translation endpoint"""
    try:
        data = {
            'text': 'Hello world',
            'target_language': 'ta'
        }
        response = requests.post('http://localhost:5001/api/translate-text', json=data)
        print(f"Text translation: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {response.json()}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Text translation failed: {e}")

def test_speech_translation():
    """Test the speech translation endpoint"""
    try:
        data = {
            'target_language': 'ta'
        }
        response = requests.post('http://localhost:5001/api/test-speech', json=data)
        print(f"Test speech: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {response.json()}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Test speech failed: {e}")

def test_supported_languages():
    """Test the supported languages endpoint"""
    try:
        response = requests.get('http://localhost:5001/api/supported-languages')
        print(f"Supported languages: {response.status_code}")
        if response.status_code == 200:
            print(f"Response: {response.json()}")
        else:
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"Supported languages failed: {e}")

if __name__ == '__main__':
    print("Testing API endpoints...")
    print("=" * 50)
    
    test_health()
    print("-" * 30)
    
    test_supported_languages()
    print("-" * 30)
    
    test_translate_text()
    print("-" * 30)
    
    test_speech_translation()
    print("-" * 30)
    
    print("Test completed!")
