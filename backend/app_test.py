from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import tempfile
import io
import datetime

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

# Test mode - no Google Cloud required
print("🧪 Running in TEST MODE - No Google Cloud credentials required")
print("✅ Server will provide mock responses for testing")

@app.route('/api/translate-text', methods=['POST'])
def translate_text():
    """Translate text between Tamil and English (TEST MODE)"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data or 'target_language' not in data:
            return jsonify({'message': 'Missing required fields: text and target_language'}), 400
        
        text = data['text'].strip()
        target_language = data['target_language']
        
        if not text:
            return jsonify({'message': 'Text cannot be empty'}), 400
        
        # Determine source language (opposite of target)
        source_language = 'en' if target_language == 'ta' else 'ta'
        
        # Test mode - return mock translation
        translated_text = f"[TEST] {text} translated to {target_language}"
        
        print(f"✅ Text translation successful: '{text}' -> '{translated_text}'")
        
        return jsonify({
            'success': True,
            'translatedText': translated_text,
            'source_language': source_language,
            'target_language': target_language,
            'original_text': text
        })
        
    except Exception as e:
        print(f"❌ Translation error: {str(e)}")
        return jsonify({'message': f'Translation failed: {str(e)}'}), 500

@app.route('/api/translate-speech', methods=['POST'])
def translate_speech():
    """Translate speech audio between Tamil and English (TEST MODE)"""
    try:
        if 'audio' not in request.files:
            return jsonify({'message': 'No audio file provided'}), 400
        
        audio_file = request.files['audio']
        target_language = request.form.get('target_language', 'en')
        
        if not audio_file.filename:
            return jsonify({'message': 'Invalid audio file'}), 400
        
        print(f"🎵 Audio file received: {audio_file.filename}")
        print(f"🎯 Target language: {target_language}")
        
        # Determine source language (opposite of target)
        source_language = 'en' if target_language == 'ta' else 'ta'
        
        # Test mode - return mock transcription and translation
        transcribed_text = "[TEST] Speech transcribed successfully"
        translated_text = f"[TEST] Speech translated to {target_language}"
        
        print(f"✅ Speech translation successful: '{transcribed_text}' -> '{translated_text}'")
        
        return jsonify({
            'success': True,
            'transcribedText': transcribed_text,
            'translatedText': translated_text,
            'source_language': source_language,
            'target_language': target_language,
            'note': 'This is a test response - no actual speech recognition performed'
        })
        
    except Exception as e:
        print(f"❌ Speech translation error: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'message': f'Speech translation failed: {str(e)}'}), 500

@app.route('/api/tts', methods=['POST'])
def text_to_speech():
    """Convert text to speech in the specified language (TEST MODE)"""
    try:
        data = request.get_json()
        
        if not data or 'text' not in data or 'language' not in data:
            return jsonify({'message': 'Missing required fields: text and language'}), 400
        
        text = data['text'].strip()
        language = data['language']
        
        if not text:
            return jsonify({'message': 'Text cannot be empty'}), 400
        
        print(f"🔊 TTS request: '{text}' in {language}")
        
        # Test mode - return empty audio
        audio_io = io.BytesIO(b'\x00' * 1000)  # Empty audio data
        audio_io.seek(0)
        
        print(f"✅ TTS successful: '{text}' -> audio generated")
        
        return send_file(
            audio_io,
            mimetype='audio/mpeg',
            as_attachment=True,
            download_name='translated_speech.mp3'
        )
        
    except Exception as e:
        print(f"❌ Text-to-speech error: {str(e)}")
        return jsonify({'message': f'Text-to-speech failed: {str(e)}'}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'Tamil-English Translator API (TEST MODE)',
        'version': '1.0.0',
        'google_cloud': False,
        'mode': 'test',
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
        
        print(f"🧪 Test speech request: {target_language}")
        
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
        print(f"❌ Test speech error: {str(e)}")
        return jsonify({'message': f'Test speech failed: {str(e)}'}), 500

if __name__ == '__main__':
    print("🚀 Starting Tamil ↔ English Translator Backend (TEST MODE)...")
    print("🌐 Server will run on http://127.0.0.1:5001")
    print("📚 API endpoints available:")
    print("   - GET  /api/health")
    print("   - GET  /api/supported-languages")
    print("   - POST /api/translate-text")
    print("   - POST /api/translate-speech")
    print("   - POST /api/tts")
    print("   - POST /api/test-speech")
    print("\n🧪 Running in TEST MODE - No Google Cloud required!")
    print("Press Ctrl+C to stop the server")
    
    try:
        app.run(
            debug=False,
            host='127.0.0.1',
            port=5001,
            use_reloader=False
        )
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Server error: {e}")
        import traceback
        traceback.print_exc()
