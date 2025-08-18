#!/usr/bin/env python3
"""
Test script for speech translation endpoint
"""

import requests
import os

def test_speech_translation():
    """Test the speech translation endpoint"""
    
    # Test audio file path
    audio_file = 'test_audio.wav'
    
    if not os.path.exists(audio_file):
        print(f"❌ Test audio file not found: {audio_file}")
        return
    
    print(f"🧪 Testing speech translation with {audio_file}")
    
    # Prepare the request
    url = 'http://localhost:5001/api/translate-speech'
    
    with open(audio_file, 'rb') as f:
        files = {
            'audio': (audio_file, f, 'audio/wav')
        }
        data = {
            'target_language': 'ta'
        }
        
        print(f"📤 Sending request to: {url}")
        print(f"   Audio file: {audio_file}")
        print(f"   Target language: {data['target_language']}")
        
        try:
            response = requests.post(url, files=files, data=data)
            
            print(f"📥 Response status: {response.status_code}")
            print(f"📥 Response headers: {dict(response.headers)}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Success!")
                print(f"   Transcribed text: {result.get('transcribedText', 'N/A')}")
                print(f"   Translated text: {result.get('translatedText', 'N/A')}")
                print(f"   Source language: {result.get('source_language', 'N/A')}")
                print(f"   Target language: {result.get('target_language', 'N/A')}")
                if 'audio_info' in result:
                    print(f"   Audio info: {result['audio_info']}")
            else:
                print(f"❌ Error response:")
                try:
                    error_data = response.json()
                    print(f"   Message: {error_data.get('message', 'N/A')}")
                    print(f"   Error type: {error_data.get('error_type', 'N/A')}")
                    if 'suggestions' in error_data:
                        print(f"   Suggestions: {error_data['suggestions']}")
                    if 'audio_analysis' in error_data:
                        print(f"   Audio analysis: {error_data['audio_analysis']}")
                    
                    # Print all available fields
                    print(f"   All fields: {list(error_data.keys())}")
                    print(f"   Complete response: {error_data}")
                except:
                    print(f"   Raw response: {response.text}")
                    
        except Exception as e:
            print(f"❌ Request failed: {e}")

if __name__ == '__main__':
    test_speech_translation()
