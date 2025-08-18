import requests
import os

def test_speech_recognition():
    """Test the new speech recognition test endpoint"""
    audio_file = 'speech_test_audio.wav'  # Use the new speech-like test audio
    
    if not os.path.exists(audio_file):
        print(f"❌ Test audio file not found: {audio_file}")
        print(f"   Please run 'python create_speech_test_audio.py' first")
        return
    
    print(f"🧪 Testing speech recognition with {audio_file}")
    url = 'http://localhost:5001/api/test-speech-recognition'
    
    with open(audio_file, 'rb') as f:
        files = {
            'audio': (audio_file, f, 'audio/wav')
        }
        
        print(f"📤 Sending request to: {url}")
        print(f"   Audio file: {audio_file}")
        
        try:
            response = requests.post(url, files=files)
            
            print(f"📥 Response status: {response.status_code}")
            print(f"📥 Response headers: {dict(response.headers)}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Success!")
                print(f"   Audio analysis: {result.get('audio_analysis', 'N/A')}")
                
                if 'test_results' in result:
                    print(f"\n📊 Test Results:")
                    for test in result['test_results']:
                        status_icon = "✅" if test['status'] == 'success' else "⚠️" if test['status'] == 'no_results' else "❌"
                        print(f"   {status_icon} {test['config']}: {test['status']}")
                        if test['status'] == 'success':
                            print(f"      Transcript: '{test['transcript']}' (confidence: {test['confidence']:.2f})")
                        elif test['status'] == 'no_results':
                            print(f"      Note: {test['note']}")
                        elif test['status'] == 'error':
                            print(f"      Error: {test['error']} ({test['error_type']})")
                
                if 'summary' in result:
                    summary = result['summary']
                    print(f"\n📈 Summary:")
                    print(f"   Total tests: {summary['total_tests']}")
                    print(f"   Successful: {summary['successful_tests']}")
                    print(f"   No results: {summary['no_results_tests']}")
                    print(f"   Errors: {summary['error_tests']}")
                    
            else:
                print(f"❌ Error response:")
                try:
                    error_data = response.json()
                    print(f"   Message: {error_data.get('message', 'N/A')}")
                    print(f"   Error type: {error_data.get('error_type', 'N/A')}")
                except:
                    print(f"   Raw response: {response.text}")
                    
        except Exception as e:
            print(f"❌ Request failed: {e}")

if __name__ == '__main__':
    test_speech_recognition()
