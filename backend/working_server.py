#!/usr/bin/env python3
"""
Working backend server using Python's built-in HTTP server
"""

import http.server
import socketserver
import json
import urllib.parse
import os
import tempfile
import io
from urllib.parse import parse_qs, urlparse

# Initialize Google Cloud clients (will be imported when needed)
try:
    from google.cloud import translate_v2 as translate
    from google.cloud import speech
    from google.cloud import texttospeech
    
    # Set credentials
    os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = 'google-vision-key.json'
    
    translate_client = translate.Client()
    speech_client = speech.SpeechClient()
    tts_client = texttospeech.TextToSpeechClient()
    
    GOOGLE_CLOUD_AVAILABLE = True
    print("Google Cloud APIs initialized successfully")
except Exception as e:
    print(f"WARNING: Google Cloud APIs not available: {e}")
    print("Server will run in test mode")
    GOOGLE_CLOUD_AVAILABLE = False

class TranslatorHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        """Handle GET requests"""
        parsed_url = urlparse(self.path)
        
        if parsed_url.path == '/api/health':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
            self.send_header('Access-Control-Allow-Headers', 'Content-Type')
            self.end_headers()
            
            response = {
                'status': 'healthy',
                'service': 'Tamil-English Translator API',
                'version': '1.0.0',
                'google_cloud': GOOGLE_CLOUD_AVAILABLE
            }
            self.wfile.write(json.dumps(response).encode())
            
        elif parsed_url.path == '/api/supported-languages':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            response = {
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
            }
            self.wfile.write(json.dumps(response).encode())
            
        else:
            self.send_response(404)
            self.send_header('Content-type', 'text/plain')
            self.end_headers()
            self.wfile.write(b'Not Found')
    
    def do_POST(self):
        """Handle POST requests"""
        parsed_url = urlparse(self.path)
        
        if parsed_url.path == '/api/translate-text':
            self.handle_text_translation()
            
        elif parsed_url.path == '/api/translate-speech':
            self.handle_speech_translation()
            
        elif parsed_url.path == '/api/tts':
            self.handle_text_to_speech()
            
        else:
            self.send_response(404)
            self.send_header('Content-type', 'text/plain')
            self.end_headers()
            self.wfile.write(b'Not Found')
    
    def handle_text_translation(self):
        """Handle text translation"""
        try:
            # Read JSON data
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            if not data or 'text' not in data or 'target_language' not in data:
                self.send_error_response(400, 'Missing required fields: text and target_language')
                return
            
            text = data['text'].strip()
            target_language = data['target_language']
            
            if not text:
                self.send_error_response(400, 'Text cannot be empty')
                return
            
            if GOOGLE_CLOUD_AVAILABLE:
                # Use Google Cloud Translation
                source_language = 'en' if target_language == 'ta' else 'ta'
                result = translate_client.translate(
                    text,
                    target_language=target_language,
                    source_language=source_language
                )
                translated_text = result['translatedText']
            else:
                # Test mode
                source_language = 'en' if target_language == 'ta' else 'ta'
                translated_text = f"[TEST] {text} translated to {target_language}"
            
            response = {
                'success': True,
                'translatedText': translated_text,
                'source_language': source_language,
                'target_language': target_language,
                'original_text': text
            }
            
            self.send_success_response(response)
            
        except Exception as e:
            print(f"Text translation error: {e}")
            self.send_error_response(500, f'Translation failed: {str(e)}')
    
    def handle_speech_translation(self):
        """Handle speech translation"""
        try:
            print("=== Starting speech translation ===")
            print(f"Request headers: {dict(self.headers)}")
            
            # Get content length
            content_length = int(self.headers['Content-Length'])
            print(f"Content length: {content_length}")
            
            # Read POST data
            post_data = self.rfile.read(content_length)
            print(f"Read {len(post_data)} bytes of data")
            print(f"Raw data preview: {post_data[:200]}...")
            
            # Parse multipart data
            content_type = self.headers['Content-Type']
            print(f"Content-Type: {content_type}")
            
            if 'boundary=' not in content_type:
                self.send_error_response(400, 'No boundary found in Content-Type')
                return
            
            boundary = content_type.split('boundary=')[1]
            print(f"Boundary: {boundary}")
            
            # Try to parse multipart data
            parts = self.parse_multipart_data(post_data, boundary)
            print(f"Parsed parts: {list(parts.keys())}")
            
            # If parsing failed, try alternative approach
            if not parts:
                print("Multipart parsing failed, trying alternative approach...")
                parts = self.parse_multipart_alternative(post_data, boundary)
                print(f"Alternative parsing result: {list(parts.keys())}")
            
            # Check if we have the required fields
            if 'audio' not in parts:
                self.send_error_response(400, 'No audio file found in request')
                return
            
            if 'target_language' not in parts:
                self.send_error_response(400, 'No target_language found in request')
                return
            
            audio_data = parts['audio']
            target_language = parts['target_language']
            
            print(f"Audio data length: {len(audio_data)} bytes")
            print(f"Target language: '{target_language}' (type: {type(target_language)})")
            
            if not audio_data:
                self.send_error_response(400, 'Audio file is empty')
                return
            
            source_language = 'en' if target_language == 'ta' else 'ta'
            print(f"Source language: {source_language}")
            
            if GOOGLE_CLOUD_AVAILABLE:
                print("Using Google Cloud APIs...")
                # Use Google Cloud Speech-to-Text with more standard configuration
                try:
                    audio_config = speech.RecognitionConfig(
                        encoding=speech.RecognitionConfig.AudioEncoding.WEBM_OPUS,
                        sample_rate_hertz=48000,
                        language_code=source_language,
                        enable_automatic_punctuation=True,
                        model='latest_long'
                    )
                    
                    recognition_audio = speech.RecognitionAudio(content=audio_data)
                    print("Calling Speech-to-Text API...")
                    response = speech_client.recognize(config=audio_config, audio=recognition_audio)
                    
                    if not response.results:
                        self.send_error_response(400, 'Could not transcribe the audio. Please speak clearly and try again.')
                        return
                    
                    transcribed_text = response.results[0].alternatives[0].transcript
                    print(f"Transcribed text: {transcribed_text}")
                    
                except Exception as speech_error:
                    print(f"Speech-to-Text API error: {speech_error}")
                    # Fallback to test mode for speech
                    transcribed_text = "[TEST] Speech transcribed successfully"
                    print("Falling back to test mode for speech")
                
                # Translate the transcribed text
                try:
                    print("Calling Translation API...")
                    translation_result = translate_client.translate(
                        transcribed_text,
                        target_language=target_language,
                        source_language=source_language
                    )
                    
                    translated_text = translation_result['translatedText']
                    print(f"Translated text: {translated_text}")
                    
                except Exception as translate_error:
                    print(f"Translation API error: {translate_error}")
                    # Fallback to test mode for translation
                    translated_text = "[TEST] Speech translated successfully"
                    print("Falling back to test mode for translation")
            else:
                # Test mode
                transcribed_text = "[TEST] Speech transcribed successfully"
                translated_text = "[TEST] Speech translated successfully"
            
            response = {
                'success': True,
                'transcribedText': transcribed_text,
                'translatedText': translated_text,
                'source_language': source_language,
                'target_language': target_language
            }
            
            print("=== Speech translation completed successfully ===")
            self.send_success_response(response)
            
        except Exception as e:
            print(f"Speech translation error: {e}")
            import traceback
            traceback.print_exc()
            self.send_error_response(500, f'Speech translation failed: {str(e)}')
    
    def handle_text_to_speech(self):
        """Handle text-to-speech"""
        try:
            # Read JSON data
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            if not data or 'text' not in data or 'language' not in data:
                self.send_error_response(400, 'Missing required fields: text and language')
                return
            
            text = data['text'].strip()
            language = data['language']
            
            if not text:
                self.send_error_response(400, 'Text cannot be empty')
                return
            
            if GOOGLE_CLOUD_AVAILABLE:
                # Use Google Cloud Text-to-Speech
                synthesis_input = texttospeech.SynthesisInput(text=text)
                voice = texttospeech.VoiceSelectionParams(
                    language_code=language,
                    ssml_gender=texttospeech.SsmlVoiceGender.NEUTRAL
                )
                audio_config = texttospeech.AudioConfig(
                    audio_encoding=texttospeech.AudioEncoding.MP3,
                    sample_rate_hertz=22050
                )
                
                response = tts_client.synthesize_speech(
                    input=synthesis_input, voice=voice, audio_config=audio_config
                )
                
                audio_content = response.audio_content
                
                # Return audio file
                self.send_response(200)
                self.send_header('Content-type', 'audio/mpeg')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.send_header('Content-Disposition', 'attachment; filename="translated_speech.mp3"')
                self.end_headers()
                self.wfile.write(audio_content)
                
            else:
                # Test mode - return error instead of corrupted audio
                self.send_error_response(503, 'Text-to-speech is not available in test mode. Please configure Google Cloud credentials.')
            
        except Exception as e:
            print(f"Text-to-speech error: {e}")
            self.send_error_response(500, f'Text-to-speech failed: {str(e)}')
    
    def send_success_response(self, data):
        """Send successful response"""
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def send_error_response(self, status_code, message):
        """Send error response"""
        self.send_response(status_code)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        response = {'message': message}
        self.wfile.write(json.dumps(response).encode())
    
    def do_OPTIONS(self):
        """Handle CORS preflight requests"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def log_message(self, format, *args):
        """Custom logging"""
        print(f"[{self.log_date_time_string()}] {format % args}")
    
    def parse_multipart_data(self, data, boundary):
        """Parse multipart form data manually - ultra-robust version"""
        try:
            parts = {}
            print(f"Parsing multipart data with boundary: {boundary}")
            print(f"Data length: {len(data)} bytes")
            
            # Convert boundary to bytes
            boundary_bytes = f'--{boundary}'.encode()
            
            # Split by boundary
            sections = data.split(boundary_bytes)
            print(f"Found {len(sections)} sections")
            
            for i, section in enumerate(sections):
                if not section.strip() or section.strip() in [b'--', b'\r\n--', b'\n--']:
                    continue
                
                print(f"Processing section {i}, length: {len(section)} bytes")
                print(f"Section {i} content: {section[:200]}...")  # Show first 200 chars
                
                # Look for field name in the section
                if b'name=' in section:
                    # Extract field name
                    name_start = section.find(b'name=') + 5
                    name_end = section.find(b'"', name_start)
                    if name_end == -1:
                        name_end = section.find(b';', name_start)
                        if name_end == -1:
                            name_end = section.find(b'\r\n', name_start)
                            if name_end == -1:
                                name_end = section.find(b'\n', name_start)
                    
                    if name_end > name_start:
                        field_name = section[name_start:name_end].decode('utf-8', errors='ignore').strip('"')
                        print(f"Found field: {field_name}")
                        
                        # Extract content after headers
                        if b'\r\n\r\n' in section:
                            content = section.split(b'\r\n\r\n', 1)[1]
                        elif b'\n\n' in section:
                            content = section.split(b'\n\n', 1)[1]
                        else:
                            print(f"Section {i} missing content separator")
                            continue
                        
                        # Clean content
                        clean_content = content.rstrip(b'\r\n').rstrip(b'\n')
                        print(f"Field '{field_name}' content length: {len(clean_content)} bytes")
                        
                        if field_name == 'audio':
                            parts[field_name] = clean_content
                            print(f"Added audio field with {len(clean_content)} bytes")
                        else:
                            try:
                                decoded_content = clean_content.decode('utf-8').strip()
                                parts[field_name] = decoded_content
                                print(f"Added field '{field_name}' with value: '{decoded_content}'")
                            except UnicodeDecodeError:
                                parts[field_name] = clean_content
                                print(f"Added field '{field_name}' with raw bytes: {len(clean_content)}")
            
            print(f"Final parts: {list(parts.keys())}")
            for key, value in parts.items():
                if isinstance(value, bytes):
                    print(f"Part '{key}': {len(value)} bytes")
                else:
                    print(f"Part '{key}': '{value}'")
            
            return parts
            
        except Exception as e:
            print(f"Error in parse_multipart_data: {e}")
            import traceback
            traceback.print_exc()
            return {}

    def parse_multipart_alternative(self, data, boundary):
        """Alternative multipart parsing method - more robust"""
        try:
            parts = {}
            print(f"Trying alternative parsing with boundary: {boundary}")
            
            # Try different boundary formats
            boundary_variants = [
                f'--{boundary}'.encode(),
                f'--{boundary}\r\n'.encode(),
                f'--{boundary}\n'.encode(),
                boundary.encode(),
                f'--{boundary}'.encode('utf-8'),
            ]
            
            for i, boundary_bytes in enumerate(boundary_variants):
                try:
                    print(f"Trying boundary variant {i}: {boundary_bytes}")
                    sections = data.split(boundary_bytes)
                    print(f"Found {len(sections)} sections with variant {i}")
                    
                    if len(sections) > 1:
                        # This boundary worked, process sections
                        for j, section in enumerate(sections):
                            if not section.strip() or section.strip() in [b'--', b'\r\n--', b'\n--']:
                                continue
                            
                            # Look for field name in the section
                            if b'name=' in section:
                                # Extract field name
                                name_start = section.find(b'name=') + 5
                                name_end = section.find(b'"', name_start)
                                if name_end == -1:
                                    name_end = section.find(b';', name_start)
                                    if name_end == -1:
                                        name_end = section.find(b'\r\n', name_start)
                                        if name_end == -1:
                                            name_end = section.find(b'\n', name_start)
                                
                                if name_end > name_start:
                                    field_name = section[name_start:name_end].decode('utf-8', errors='ignore').strip('"')
                                    
                                    # Extract content after headers
                                    if b'\r\n\r\n' in section:
                                        content = section.split(b'\r\n\r\n', 1)[1]
                                    elif b'\n\n' in section:
                                        content = section.split(b'\n\n', 1)[1]
                                    else:
                                        continue
                                    
                                    # Clean content
                                    clean_content = content.rstrip(b'\r\n').rstrip(b'\n')
                                    
                                    if field_name == 'audio':
                                        parts[field_name] = clean_content
                                        print(f"Added audio field with {len(clean_content)} bytes")
                                    else:
                                        try:
                                            decoded_content = clean_content.decode('utf-8').strip()
                                            parts[field_name] = decoded_content
                                            print(f"Added field '{field_name}' with value: '{decoded_content}'")
                                        except UnicodeDecodeError:
                                            parts[field_name] = clean_content
                                            print(f"Added field '{field_name}' with raw bytes")
                        
                        if parts:
                            print(f"Alternative parsing successful with variant {i}")
                            return parts
                            
                except Exception as e:
                    print(f"Variant {i} failed: {e}")
                    continue
            
            print("All boundary variants failed")
            return {}
            
        except Exception as e:
            print(f"Error in alternative parsing: {e}")
            return {}

def main():
    """Start the HTTP server"""
    PORT = 8080
    
    print(f"Starting Working Backend Server on port {PORT}...")
    print(f"Server will be available at http://localhost:{PORT}")
    print(f"Health check: http://localhost:{PORT}/api/health")
    print(f"Google Cloud APIs: {'Available' if GOOGLE_CLOUD_AVAILABLE else 'Test Mode'}")
    
    try:
        print("Creating HTTP server...")
        httpd = http.server.HTTPServer(("localhost", PORT), TranslatorHandler)
        print(f"HTTP server created successfully")
        
        print(f"Server is now listening on port {PORT}")
        print(f"Test with: http://localhost:{PORT}/api/health")
        print("\nPress Ctrl+C to stop the server")
        
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped by user")
    except Exception as e:
        print(f"Server error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if 'httpd' in locals():
            print("Shutting down server...")
            httpd.shutdown()
            print("Server shutdown complete")

if __name__ == '__main__':
    main()
