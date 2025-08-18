from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import tempfile
import io
import datetime
from google.cloud import translate_v2 as translate
from google.cloud import speech
from google.cloud import texttospeech
import json

app = Flask(__name__)
CORS(app)

# Add request logging middleware
@app.before_request
def log_request_info():
    print(f"📥 {request.method} {request.path}")
    if request.method == 'POST':
        print(f"   Content-Type: {request.content_type}")
        print(f"   Content-Length: {request.content_length}")
        if request.is_json:
            print(f"   JSON Data: {request.get_json()}")
        elif request.files:
            print(f"   Files: {list(request.files.keys())}")
        elif request.form:
            print(f"   Form Data: {dict(request.form)}")

@app.after_request
def log_response_info(response):
    print(f"📤 Response: {response.status_code} - {response.status}")
    return response

# Initialize Google Cloud clients with error handling
try:
    # Check if test mode is enabled
    test_mode = os.getenv('TEST_MODE', 'false').lower() == 'true'
    
    if test_mode:
        print("🧪 TEST MODE ENABLED - Using mock responses")
        GOOGLE_CLOUD_AVAILABLE = False
        translate_client = None
        speech_client = None
        tts_client = None
    else:
        # Check if credentials file exists
        credentials_file = 'google-vision-key.json'
        if not os.path.exists(credentials_file):
            print(f"⚠️  Credentials file not found: {credentials_file}")
            raise FileNotFoundError(f"Credentials file not found: {credentials_file}")
        
        # Set environment variable if not already set
        if not os.getenv('GOOGLE_APPLICATION_CREDENTIALS'):
            os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = os.path.abspath(credentials_file)
            print(f"✅ Set GOOGLE_APPLICATION_CREDENTIALS to: {os.path.abspath(credentials_file)}")
        
        translate_client = translate.Client()
        speech_client = speech.SpeechClient()
        tts_client = texttospeech.TextToSpeechClient()
        GOOGLE_CLOUD_AVAILABLE = True
        print("✅ Google Cloud APIs initialized successfully")
        
except Exception as e:
    print(f"⚠️  Warning: Google Cloud APIs not available: {e}")
    print("Server will run in test mode")
    GOOGLE_CLOUD_AVAILABLE = False
    translate_client = None
    speech_client = None
    tts_client = None

# Language codes
LANGUAGE_CODES = {
    'tamil': 'ta',
    'english': 'en'
}

@app.route('/api/translate-text', methods=['POST'])
def translate_text():
    """Translate text between Tamil and English"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data or 'target_language' not in data:
            return jsonify({'message': 'Missing required fields: text and target_language'}), 400
        
        text = data['text'].strip()
        target_language = data['target_language']
        
        if not text:
            return jsonify({'message': 'Text cannot be empty'}), 400
        
        # Validate target language
        if target_language not in ['ta', 'en']:
            return jsonify({
                'message': f'Invalid target language: {target_language}. Supported languages: ta (Tamil), en (English)'
            }), 400
        
        # Determine source language (opposite of target)
        source_language = 'en' if target_language == 'ta' else 'ta'
        
        if GOOGLE_CLOUD_AVAILABLE and translate_client:
            try:
                # Perform translation using Google Cloud
                result = translate_client.translate(
                    text,
                    target_language=target_language,
                    source_language=source_language
                )
                translated_text = result['translatedText']
            except Exception as google_error:
                error_msg = str(google_error)
                print(f"Google Cloud translation error: {error_msg}")
                
                # Handle specific Google Cloud errors
                if 'quota' in error_msg.lower():
                    return jsonify({
                        'message': 'Translation service quota exceeded. Please try again later.',
                        'error_type': 'quota_exceeded'
                    }), 503
                elif 'permission' in error_msg.lower() or 'auth' in error_msg.lower():
                    return jsonify({
                        'message': 'Translation service authentication failed. Please check credentials.',
                        'error_type': 'authentication_error'
                    }), 503
                elif 'invalid' in error_msg.lower() or 'bad request' in error_msg.lower():
                    return jsonify({
                        'message': f'Invalid translation request: {error_msg}',
                        'error_type': 'invalid_request'
                    }), 400
                elif 'network' in error_msg.lower() or 'timeout' in error_msg.lower():
                    return jsonify({
                        'message': 'Translation service temporarily unavailable. Please try again.',
                        'error_type': 'service_unavailable'
                    }), 503
                else:
                    # For other Google Cloud errors, provide a user-friendly message
                    return jsonify({
                        'message': 'Translation service error. Please try again.',
                        'error_type': 'service_error',
                        'details': error_msg
                    }), 503
        else:
            # Test mode - return mock translation
            translated_text = f"[TEST] {text} translated to {target_language}"
        
        return jsonify({
            'success': True,
            'translatedText': translated_text,
            'source_language': source_language,
            'target_language': target_language,
            'original_text': text
        })
        
    except Exception as e:
        print(f"Translation error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'message': f'Translation failed: {str(e)}'}), 500

@app.route('/api/translate-speech', methods=['POST'])
def translate_speech():
    """Translate speech audio between Tamil and English"""
    try:
        print(f"🎤 === Speech Translation Request Started ===")
        print(f"   Request method: {request.method}")
        print(f"   Request URL: {request.url}")
        print(f"   Request headers: {dict(request.headers)}")
        print(f"   Request content type: {request.content_type}")
        print(f"   Request content length: {request.content_length}")
        print(f"   Request files: {list(request.files.keys()) if request.files else 'None'}")
        print(f"   Request form: {dict(request.form) if request.form else 'None'}")
        
        if 'audio' not in request.files:
            print(f"❌ No audio file in request")
            print(f"   Available files: {list(request.files.keys()) if request.files else 'None'}")
            return jsonify({'message': 'No audio file provided'}), 400
        
        audio_file = request.files['audio']
        target_language = request.form.get('target_language', 'en')
        
        if not audio_file.filename:
            print(f"❌ Invalid audio file")
            return jsonify({'message': 'Invalid audio file'}), 400
        
        print(f"✅ Audio file received: {audio_file.filename}")
        print(f"✅ Target language: {target_language}")
        print(f"✅ Audio file content type: {audio_file.content_type if hasattr(audio_file, 'content_type') else 'Unknown'}")
        print(f"✅ Audio file size: {audio_file.content_length if hasattr(audio_file, 'content_length') else 'Unknown'}")
        
        # Save audio to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_audio:
            audio_file.save(temp_audio.name)
            temp_audio_path = temp_audio.name
        
        print(f"✅ Audio saved to temporary file: {temp_audio_path}")
        
        try:
            # Read audio file
            with open(temp_audio_path, 'rb') as audio:
                content = audio.read()
            
            # Validate audio content
            if not content or len(content) == 0:
                print(f"❌ Audio file is empty")
                return jsonify({'message': 'Audio file is empty or corrupted'}), 400
            
            print(f"✅ Audio file size: {len(content)} bytes")
            print(f"✅ Audio file type: {audio_file.content_type if hasattr(audio_file, 'content_type') else 'Unknown'}")
            
            # Determine source language (opposite of target)
            source_language = 'en' if target_language == 'ta' else 'ta'
            print(f"✅ Source language: {source_language}")
            
            # Detect audio format and set appropriate encoding
            print(f"🔍 Starting audio format detection...")
            audio_encoding, sample_rate = detect_audio_format(audio_file, content)
            print(f"✅ Audio format detection complete:")
            print(f"   Encoding: {audio_encoding}")
            print(f"   Sample rate: {sample_rate}Hz")
            
            # Perform speech recognition
            transcribed_text = None
            if GOOGLE_CLOUD_AVAILABLE and speech_client:
                print(f"✅ Google Cloud is available, starting speech recognition...")
                try:
                    transcribed_text = perform_speech_recognition(
                        content, audio_encoding, sample_rate, source_language
                    )
                    print(f"✅ Speech recognition completed successfully")
                except Exception as speech_error:
                    print(f"❌ Speech recognition failed: {speech_error}")
                    print(f"   Error type: {type(speech_error).__name__}")
                    import traceback
                    traceback.print_exc()
                    
                    # Check for specific speech recognition errors
                    error_message = str(speech_error)
                    if "No speech was detected" in error_message:
                        suggestions = [
                            'Ensure you are speaking clearly and audibly',
                            'Check that your microphone is working properly',
                            'Try recording in a quieter environment',
                            'Speak at a normal volume level',
                            'Avoid background noise and music',
                            'Try speaking a complete sentence or phrase'
                        ]
                        return jsonify({
                            'message': 'No speech was detected in the audio. Please ensure you are speaking clearly.',
                            'error_type': 'transcription_failed',
                            'audio_analysis': {
                                'duration_seconds': round(len(content) / (sample_rate * 2), 2),
                                'file_size_bytes': len(content),
                                'sample_rate': sample_rate,
                                'encoding': str(audio_encoding)
                            },
                            'suggestions': suggestions,
                            'diagnostic_info': 'Speech recognition API could not detect any speech in the audio'
                        }), 400
                    else:
                        # Re-raise other errors to be handled by the general error handler
                        raise speech_error
            else:
                print(f"❌ Google Cloud not available")
                return jsonify({
                    'message': 'Speech recognition is not available. Please configure Google Cloud credentials.',
                    'error_type': 'service_unavailable'
                }), 503
            
            if not transcribed_text:
                print(f"❌ No transcription result")
                # Provide more specific error messages based on audio characteristics
                audio_duration = len(content) / (sample_rate * 2)  # Approximate duration in seconds
                
                if audio_duration < 1.0:
                    error_message = "Recording too short. Please record for at least 2-3 seconds."
                    suggestions = [
                        'Record for at least 2-3 seconds',
                        'Speak clearly and avoid background noise',
                        'Check microphone permissions and settings'
                    ]
                elif audio_duration < 2.0:
                    error_message = "Recording is too short. Please record for at least 2-3 seconds."
                    suggestions = [
                        'Record for at least 2-3 seconds',
                        'Speak a complete phrase or sentence',
                        'Avoid stopping the recording too quickly'
                    ]
                else:
                    error_message = "Could not transcribe speech. Please try recording again."
                    suggestions = [
                        'Ensure recording is at least 2-3 seconds long',
                        'Speak clearly and avoid background noise',
                        'Check microphone permissions and settings',
                        'Try recording in a quieter environment',
                        'Speak at a normal volume level'
                    ]
                
                return jsonify({
                    'message': error_message,
                    'error_type': 'transcription_failed',
                    'audio_analysis': {
                        'duration_seconds': round(audio_duration, 2),
                        'file_size_bytes': len(content),
                        'sample_rate': sample_rate,
                        'encoding': str(audio_encoding)
                    },
                    'suggestions': suggestions
                }), 400
            
            print(f"✅ Speech transcribed: '{transcribed_text}'")
            
            # Translate the transcribed text
            translated_text = None
            if GOOGLE_CLOUD_AVAILABLE and translate_client:
                print(f"✅ Starting text translation...")
                try:
                    translation_result = translate_client.translate(
                        transcribed_text,
                        target_language=target_language,
                        source_language=source_language
                    )
                    translated_text = translation_result['translatedText']
                    print(f"✅ Text translated: '{translated_text}'")
                except Exception as translate_error:
                    print(f"❌ Translation error: {translate_error}")
                    print(f"   Error type: {type(translate_error).__name__}")
                    import traceback
                    traceback.print_exc()
                    return jsonify({
                        'message': 'Speech transcribed but translation failed. Please try again.',
                        'transcribedText': transcribed_text,
                        'error_type': 'translation_failed',
                        'details': str(translate_error)
                    }), 503
            else:
                print(f"❌ Translation service not available")
                return jsonify({
                    'message': 'Translation service is not available. Please configure Google Cloud credentials.',
                    'transcribedText': transcribed_text,
                    'error_type': 'service_unavailable'
                }), 503
            
            print(f"✅ === Speech Translation Completed Successfully ===")
            return jsonify({
                'success': True,
                'transcribedText': transcribed_text,
                'translatedText': translated_text,
                'source_language': source_language,
                'target_language': target_language,
                'audio_info': {
                    'format': audio_file.filename.split('.')[-1] if '.' in audio_file.filename else 'unknown',
                    'size_bytes': len(content),
                    'encoding': str(audio_encoding),
                    'sample_rate': sample_rate
                }
            })
            
        finally:
            # Clean up temporary file
            if os.path.exists(temp_audio_path):
                os.unlink(temp_audio_path)
                print(f"✅ Temporary file cleaned up: {temp_audio_path}")
                
    except Exception as e:
        print(f"❌ === Speech Translation Error ===")
        print(f"   Error: {str(e)}")
        print(f"   Error type: {type(e).__name__}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'message': f'Speech translation failed: {str(e)}',
            'error_type': 'internal_error',
            'error_details': {
                'error_type': type(e).__name__,
                'error_message': str(e)
            }
        }), 500

def detect_audio_format(audio_file, content):
    """Detect audio format and return appropriate encoding and sample rate"""
    try:
        if len(content) < 4:
            print(f"⚠️  Audio content too small ({len(content)} bytes), using default LINEAR16")
            return speech.RecognitionConfig.AudioEncoding.LINEAR16, 16000
        
        header = content[:4]
        filename_lower = audio_file.filename.lower() if audio_file.filename else ''
        
        print(f"🔍 Audio format detection:")
        print(f"   File extension: {filename_lower}")
        print(f"   Header bytes: {header.hex()}")
        print(f"   Content size: {len(content)} bytes")
        
        # Check file extension first (most reliable)
        if filename_lower.endswith('.webm') or filename_lower.endswith('.opus'):
            print(f"✅ Detected WebM/Opus from extension")
            return speech.RecognitionConfig.AudioEncoding.WEBM_OPUS, 48000
        elif filename_lower.endswith('.flac'):
            print(f"✅ Detected FLAC from extension")
            return speech.RecognitionConfig.AudioEncoding.FLAC, 44100
        elif filename_lower.endswith('.wav'):
            print(f"✅ Detected WAV from extension")
            return speech.RecognitionConfig.AudioEncoding.LINEAR16, 16000
        elif filename_lower.endswith('.mp3'):
            print(f"⚠️  MP3 detected but not supported, using LINEAR16")
            return speech.RecognitionConfig.AudioEncoding.LINEAR16, 16000
        
        # Detect from content headers (fallback)
        if header.startswith(b'RIFF'):
            print(f"✅ Detected WAV from header (RIFF)")
            return speech.RecognitionConfig.AudioEncoding.LINEAR16, 16000
        elif header.startswith(b'OggS'):
            print(f"✅ Detected OGG/WebM from header")
            return speech.RecognitionConfig.AudioEncoding.WEBM_OPUS, 48000
        elif header.startswith(b'fLaC'):
            print(f"✅ Detected FLAC from header")
            return speech.RecognitionConfig.AudioEncoding.FLAC, 44100
        
        # Default fallback for unknown formats
        print(f"⚠️  Unknown format, defaulting to LINEAR16")
        return speech.RecognitionConfig.AudioEncoding.LINEAR16, 16000
        
    except Exception as e:
        print(f"❌ Error in audio format detection: {e}")
        print(f"   Defaulting to LINEAR16 encoding")
        return speech.RecognitionConfig.AudioEncoding.LINEAR16, 16000

def perform_speech_recognition(audio_content, audio_encoding, sample_rate, language_code):
    """Perform speech recognition with multiple fallback attempts"""
    try:
        print(f"🎯 Starting speech recognition...")
        print(f"   Language: {language_code}")
        print(f"   Encoding: {audio_encoding}")
        print(f"   Sample rate: {sample_rate}Hz")
        print(f"   Audio content size: {len(audio_content)} bytes")
        
        # Create RecognitionAudio object
        recognition_audio = speech.RecognitionAudio(content=audio_content)
        
        # Define fallback configurations - start with the detected format
        fallback_configs = [
            (audio_encoding, sample_rate),
            (speech.RecognitionConfig.AudioEncoding.LINEAR16, 16000),
            (speech.RecognitionConfig.AudioEncoding.LINEAR16, 8000),
            (speech.RecognitionConfig.AudioEncoding.WEBM_OPUS, 48000),
            (speech.RecognitionConfig.AudioEncoding.WEBM_OPUS, 24000),
            (speech.RecognitionConfig.AudioEncoding.FLAC, 44100),
            (speech.RecognitionConfig.AudioEncoding.FLAC, 22050),
        ]
        
        print(f"🔄 Will try {len(fallback_configs)} different configurations")
        
        last_error = None
        attempts_made = 0
        
        for i, (encoding, rate) in enumerate(fallback_configs):
            try:
                attempts_made += 1
                print(f"🔄 Attempt {i+1}: {encoding} at {rate}Hz")
                
                config = speech.RecognitionConfig(
                    encoding=encoding,
                    sample_rate_hertz=rate,
                    language_code=language_code,
                    enable_automatic_punctuation=True,
                    enable_word_time_offsets=False,
                    enable_word_confidence=False,
                    max_alternatives=1,
                    profanity_filter=False,
                    speech_contexts=[{
                        'phrases': ['hello', 'hi', 'how are you', 'good morning', 'good evening', 'thank you', 'please'],
                        'boost': 20.0
                    }]
                )
                
                print(f"   Calling Google Speech-to-Text API...")
                response = speech_client.recognize(config=config, audio=recognition_audio)
                
                if response.results:
                    transcribed_text = response.results[0].alternatives[0].transcript
                    confidence = response.results[0].alternatives[0].confidence
                    print(f"✅ Successfully transcribed: '{transcribed_text}' (confidence: {confidence:.2f})")
                    return transcribed_text
                else:
                    print(f"⚠️  No results with {encoding}, trying next option...")
                    # Store this as a potential reason for failure
                    if not last_error:
                        last_error = f"No speech detected in audio with {encoding} encoding at {rate}Hz"
                    
            except Exception as error:
                error_msg = str(error)
                error_type = type(error).__name__
                print(f"❌ Failed with {encoding}: {error_type}: {error_msg}")
                last_error = f"{error_type}: {error_msg}"
                
                # Check for specific errors
                if "quota" in error_msg.lower():
                    print("   ⚠️  Quota exceeded - stopping attempts")
                    raise Exception("Translation service quota exceeded. Please try again later.")
                elif "permission" in error_msg.lower() or "auth" in error_msg.lower():
                    print("   ⚠️  Authentication error - stopping attempts")
                    raise Exception("Translation service authentication failed. Please check credentials.")
                elif "invalid" in error_msg.lower() or "format" in error_msg.lower():
                    print("   ⚠️  Audio format issue - continuing with next attempt")
                    continue
                elif "network" in error_msg.lower() or "timeout" in error_msg.lower():
                    print("   ⚠️  Network/timeout issue - continuing with next attempt")
                    continue
                else:
                    print(f"   ⚠️  Unknown error type - continuing with next attempt")
                    continue
        
        # If we get here, all attempts failed
        print(f"❌ All {attempts_made} speech recognition attempts completed without success")
        
        # Provide more specific error information
        if last_error:
            if "No speech detected" in last_error:
                raise Exception("No speech was detected in the audio. Please ensure you are speaking clearly and the audio contains speech.")
            else:
                raise Exception(f"Speech recognition failed after {attempts_made} attempts. Last error: {last_error}")
        else:
            raise Exception(f"Speech recognition failed after {attempts_made} attempts. No speech was detected in the audio.")
        
    except Exception as e:
        print(f"❌ Speech recognition function error: {e}")
        raise e

@app.route('/api/tts', methods=['POST'])
def text_to_speech():
    """Convert text to speech in the specified language"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data or 'language' not in data:
            return jsonify({'message': 'Missing required fields: text and language'}), 400
        
        text = data['text'].strip()
        language = data['language']
        
        if not text:
            return jsonify({'message': 'Text cannot be empty'}), 400
        
        if GOOGLE_CLOUD_AVAILABLE and tts_client:
            try:
                # Configure text-to-speech
                synthesis_input = texttospeech.SynthesisInput(text=text)
                
                # Voice configuration
                voice = texttospeech.VoiceSelectionParams(
                    language_code=language,
                    ssml_gender=texttospeech.SsmlVoiceGender.NEUTRAL
                )
                
                # Audio configuration
                audio_config = texttospeech.AudioConfig(
                    audio_encoding=texttospeech.AudioEncoding.MP3,
                    sample_rate_hertz=22050
                )
                
                # Perform text-to-speech
                response = tts_client.synthesize_speech(
                    input=synthesis_input, voice=voice, audio_config=audio_config
                )
                
                # Return audio file
                audio_io = io.BytesIO(response.audio_content)
                audio_io.seek(0)
                print(f"Successfully generated TTS audio for: '{text}'")
                
                return send_file(
                    audio_io,
                    mimetype='audio/mpeg',
                    as_attachment=True,
                    download_name='translated_speech.mp3'
                )
                
            except Exception as tts_error:
                print(f"TTS error: {tts_error}")
                # Return error instead of corrupted audio
                return jsonify({
                    'message': f'Text-to-speech failed: {str(tts_error)}',
                    'fallback': True
                }), 503
        else:
            # Test mode - return error with suggestion
            return jsonify({
                'message': 'Text-to-speech is not available in test mode. Please configure Google Cloud credentials.',
                'fallback': True
            }), 503
        
    except Exception as e:
        print(f"Text-to-speech error: {str(e)}")
        return jsonify({'message': f'Text-to-speech failed: {str(e)}'}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'Tamil-English Translator API',
        'version': '1.0.0',
        'google_cloud': GOOGLE_CLOUD_AVAILABLE,
        'timestamp': str(datetime.datetime.now())
    })

@app.route('/api/supported-languages', methods=['GET'])
def get_supported_languages():
    """Get supported languages for translation"""
    return jsonify({
        'languages': [
            {
                'code': 'ta',
                'name': 'Tamil',
                'native_name': 'தமிழ்'
            },
            {
                'code': 'en',
                'name': 'English',
                'native_name': 'English'
            }
        ]
    })

@app.route('/api/test-speech', methods=['POST'])
def test_speech():
    """Test endpoint for speech translation without actual audio"""
    try:
        data = request.get_json()
        target_language = data.get('target_language', 'en') if data else 'en'
        
        # Determine source language (opposite of target)
        source_language = 'en' if target_language == 'ta' else 'ta'
        
        # Return test response
        return jsonify({
            'success': True,
            'transcribedText': '[TEST] Speech transcribed successfully',
            'translatedText': f'[TEST] Speech translated to {target_language}',
            'source_language': source_language,
            'target_language': target_language,
            'note': 'This is a test response for development purposes'
        })
        
    except Exception as e:
        print(f"Test speech error: {str(e)}")
        return jsonify({'message': f'Test speech failed: {str(e)}'}), 500

@app.route('/api/test-audio', methods=['POST'])
def test_audio():
    """Test endpoint to debug audio recording issues"""
    try:
        if 'audio' not in request.files:
            return jsonify({'message': 'No audio file provided'}), 400
        
        audio_file = request.files['audio']
        
        if not audio_file.filename:
            return jsonify({'message': 'Invalid audio file'}), 400
        
        # Read audio content
        content = audio_file.read()
        
        if not content or len(content) == 0:
            return jsonify({'message': 'Audio file is empty'}), 400
        
        # Analyze audio file
        analysis = {
            'filename': audio_file.filename,
            'content_type': audio_file.content_type if hasattr(audio_file, 'content_type') else 'Unknown',
            'size_bytes': len(content),
            'size_kb': round(len(content) / 1024, 2),
            'header_hex': content[:16].hex() if len(content) >= 16 else 'Too small',
            'is_valid_wav': False,
            'wav_details': None
        }
        
        # Check if it's a valid WAV file
        if len(content) >= 44 and content.startswith(b'RIFF') and content[8:12] == b'WAVE':
            analysis['is_valid_wav'] = True
            
            # Parse WAV header
            try:
                import struct
                # Read WAV header values
                sample_rate = struct.unpack('<I', content[24:28])[0]
                channels = struct.unpack('<H', content[22:24])[0]
                bits_per_sample = struct.unpack('<H', content[34:36])[0]
                data_size = struct.unpack('<I', content[40:44])[0]
                
                analysis['wav_details'] = {
                    'sample_rate': sample_rate,
                    'channels': channels,
                    'bits_per_sample': bits_per_sample,
                    'data_size': data_size,
                    'expected_size': len(content) - 44,
                    'header_size': 44
                }
            except Exception as e:
                analysis['wav_details'] = {'error': str(e)}
        
        # Check for other audio formats
        if content.startswith(b'ID3') or content.startswith(b'\xff\xfb'):
            analysis['format'] = 'MP3'
        elif content.startswith(b'OggS'):
            analysis['format'] = 'OGG'
        elif content.startswith(b'fLaC'):
            analysis['format'] = 'FLAC'
        elif analysis['is_valid_wav']:
            analysis['format'] = 'WAV'
        else:
            analysis['format'] = 'Unknown'
        
        return jsonify({
            'success': True,
            'message': 'Audio file analyzed successfully',
            'analysis': analysis
        })
        
    except Exception as e:
        print(f"Audio test error: {str(e)}")
        return jsonify({'message': f'Audio test failed: {str(e)}'}), 500

@app.route('/api/test-translate', methods=['POST'])
def test_translate():
    """Test endpoint for text translation debugging"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'message': 'No data provided'}), 400
        
        # Log the request data for debugging
        print(f"=== Test Translate Request Debug ===")
        print(f"Request data: {data}")
        print(f"Request headers: {dict(request.headers)}")
        print(f"Request method: {request.method}")
        print(f"Request URL: {request.url}")
        print(f"Request content type: {request.content_type}")
        print(f"Request content length: {request.content_length}")
        print(f"==================================")
        
        # Validate required fields
        if 'text' not in data:
            return jsonify({
                'message': 'Missing required field: text',
                'received_data': data,
                'required_fields': ['text', 'target_language']
            }), 400
        
        if 'target_language' not in data:
            return jsonify({
                'message': 'Missing required field: target_language',
                'received_data': data,
                'required_fields': ['text', 'target_language']
            }), 400
        
        text = data['text']
        target_language = data['target_language']
        
        # Validate text
        if not text or not str(text).strip():
            return jsonify({
                'message': 'Text cannot be empty',
                'received_text': text,
                'text_type': type(text).__name__
            }), 400
        
        # Validate target language
        if target_language not in ['ta', 'en']:
            return jsonify({
                'message': f'Invalid target language: {target_language}',
                'received_language': target_language,
                'supported_languages': ['ta', 'en'],
                'language_type': type(target_language).__name__
            }), 400
        
        # Test the actual translation
        try:
            result = translate_text_internal(text, target_language)
            return jsonify({
                'success': True,
                'message': 'Test translation successful',
                'result': result,
                'debug_info': {
                    'text_received': text,
                    'text_type': type(text).__name__,
                    'language_received': target_language,
                    'language_type': type(target_language).__name__,
                    'google_cloud_available': GOOGLE_CLOUD_AVAILABLE,
                    'translate_client_available': translate_client is not None
                }
            })
        except Exception as translate_error:
            return jsonify({
                'success': False,
                'message': 'Test translation failed',
                'error': str(translate_error),
                'error_type': type(translate_error).__name__,
                'debug_info': {
                    'text_received': text,
                    'text_type': type(text).__name__,
                    'language_received': target_language,
                    'language_type': type(target_language).__name__,
                    'google_cloud_available': GOOGLE_CLOUD_AVAILABLE,
                    'translate_client_available': translate_client is not None
                }
            }), 500
            
    except Exception as e:
        print(f"Test translate error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'message': f'Test endpoint error: {str(e)}',
            'error_type': type(e).__name__
        }), 500

def translate_text_internal(text, target_language):
    """Internal translation function for testing"""
    text = str(text).strip()
    target_language = str(target_language)
    
    if not text:
        raise ValueError('Text cannot be empty')
    
    if target_language not in ['ta', 'en']:
        raise ValueError(f'Invalid target language: {target_language}')
    
    # Determine source language (opposite of target)
    source_language = 'en' if target_language == 'ta' else 'ta'
    
    if GOOGLE_CLOUD_AVAILABLE and translate_client:
        try:
            # Perform translation using Google Cloud
            result = translate_client.translate(
                text,
                target_language=target_language,
                source_language=source_language
            )
            translated_text = result['translatedText']
        except Exception as google_error:
            error_msg = str(google_error)
            print(f"Google Cloud translation error: {error_msg}")
            raise google_error
    else:
        # Test mode - return mock translation
        translated_text = f"[TEST] {text} translated to {target_language}"
    
    return {
        'translatedText': translated_text,
        'source_language': source_language,
        'target_language': target_language,
        'original_text': text
    }

@app.route('/api/test-speech-recognition', methods=['POST'])
def test_speech_recognition():
    """Test speech recognition directly with detailed diagnostics"""
    try:
        print(f"🧪 === Speech Recognition Test Started ===")
        
        if 'audio' not in request.files:
            return jsonify({'message': 'No audio file provided'}), 400
        
        audio_file = request.files['audio']
        if not audio_file.filename:
            return jsonify({'message': 'Invalid audio file'}), 400
        
        print(f"✅ Audio file received: {audio_file.filename}")
        
        # Save audio to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_audio:
            audio_file.save(temp_audio.name)
            temp_audio_path = temp_audio.name
        
        try:
            # Read audio file
            with open(temp_audio_path, 'rb') as audio:
                content = audio.read()
            
            if not content or len(content) == 0:
                return jsonify({'message': 'Audio file is empty or corrupted'}), 400
            
            print(f"✅ Audio file size: {len(content)} bytes")
            
            # Detect audio format
            audio_encoding, sample_rate = detect_audio_format(audio_file, content)
            print(f"✅ Audio format detected: {audio_encoding} at {sample_rate}Hz")
            
            # Test speech recognition with different configurations
            test_results = []
            
            if GOOGLE_CLOUD_AVAILABLE and speech_client:
                test_configs = [
                    (audio_encoding, sample_rate, "Detected format"),
                    (speech.RecognitionConfig.AudioEncoding.LINEAR16, 16000, "LINEAR16 16kHz"),
                    (speech.RecognitionConfig.AudioEncoding.LINEAR16, 8000, "LINEAR16 8kHz"),
                    (speech.RecognitionConfig.AudioEncoding.WEBM_OPUS, 48000, "WEBM_OPUS 48kHz"),
                    (speech.RecognitionConfig.AudioEncoding.FLAC, 44100, "FLAC 44.1kHz"),
                ]
                
                for encoding, rate, description in test_configs:
                    try:
                        print(f"🧪 Testing {description}...")
                        
                        config = speech.RecognitionConfig(
                            encoding=encoding,
                            sample_rate_hertz=rate,
                            language_code='en',
                            enable_automatic_punctuation=True
                        )
                        
                        recognition_audio = speech.RecognitionAudio(content=content)
                        response = speech_client.recognize(config=config, audio=recognition_audio)
                        
                        if response.results:
                            transcript = response.results[0].alternatives[0].transcript
                            confidence = response.results[0].alternatives[0].confidence
                            test_results.append({
                                'config': description,
                                'status': 'success',
                                'transcript': transcript,
                                'confidence': confidence,
                                'encoding': str(encoding),
                                'sample_rate': rate
                            })
                            print(f"✅ {description}: '{transcript}' (confidence: {confidence:.2f})")
                        else:
                            test_results.append({
                                'config': description,
                                'status': 'no_results',
                                'transcript': None,
                                'confidence': None,
                                'encoding': str(encoding),
                                'sample_rate': rate,
                                'note': 'API returned no results (no speech detected)'
                            })
                            print(f"⚠️  {description}: No results")
                            
                    except Exception as e:
                        test_results.append({
                            'config': description,
                            'status': 'error',
                            'transcript': None,
                            'confidence': None,
                            'encoding': str(encoding),
                            'sample_rate': rate,
                            'error': str(e),
                            'error_type': type(e).__name__
                        })
                        print(f"❌ {description}: {e}")
                
                return jsonify({
                    'success': True,
                    'audio_analysis': {
                        'file_size_bytes': len(content),
                        'detected_encoding': str(audio_encoding),
                        'detected_sample_rate': sample_rate,
                        'duration_seconds': round(len(content) / (sample_rate * 2), 2)
                    },
                    'test_results': test_results,
                    'summary': {
                        'total_tests': len(test_results),
                        'successful_tests': len([r for r in test_results if r['status'] == 'success']),
                        'no_results_tests': len([r for r in test_results if r['status'] == 'no_results']),
                        'error_tests': len([r for r in test_results if r['status'] == 'error'])
                    }
                })
            else:
                return jsonify({
                    'message': 'Google Cloud Speech-to-Text not available',
                    'error_type': 'service_unavailable'
                }), 503
                
        finally:
            # Clean up temporary file
            if os.path.exists(temp_audio_path):
                os.unlink(temp_audio_path)
                print(f"✅ Temporary file cleaned up: {temp_audio_path}")
                
    except Exception as e:
        print(f"❌ Speech recognition test error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'message': f'Speech recognition test failed: {str(e)}',
            'error_type': 'internal_error'
        }), 500

# Server startup is handled by run.py
