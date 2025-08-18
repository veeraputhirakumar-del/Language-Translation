from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import sys
import logging
import traceback

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,  # Set to DEBUG for more details
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create Flask app
app = Flask(__name__)
CORS(app)

# Request logging
@app.before_request
def log_request():
    """Log all requests"""
    logger.info(f"\n{'='*50}")
    logger.info(f"📥 Incoming {request.method} {request.path}")
    logger.info(f"Headers: {dict(request.headers)}")
    
    if request.method == 'POST':
        if request.is_json:
            try:
                data = request.get_json()
                logger.info(f"JSON Data: {data}")
            except Exception as e:
                logger.error(f"Failed to parse JSON: {e}")
        elif request.files:
            logger.info(f"Files: {list(request.files.keys())}")
            for key, file in request.files.items():
                logger.info(f"File {key}:")
                logger.info(f"  - Filename: {file.filename}")
                logger.info(f"  - Content Type: {file.content_type}")
                logger.info(f"  - Headers: {file.headers}")
        elif request.form:
            logger.info(f"Form Data: {dict(request.form)}")
    logger.info(f"{'='*50}\n")

@app.after_request
def log_response(response):
    """Log all responses"""
    logger.info(f"\n{'='*50}")
    logger.info(f"📤 Response Status: {response.status_code}")
    logger.info(f"Response Headers: {dict(response.headers)}")
    try:
        if response.is_json:
            logger.info(f"Response Data: {response.get_json()}")
    except:
        pass
    logger.info(f"{'='*50}\n")
    return response

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'Server is running',
        'endpoints': [
            'GET /api/health',
            'POST /api/translate-text',
            'POST /api/translate-speech',
            'POST /api/test-speech'
        ]
    })

@app.route('/api/translate-text', methods=['POST'])
def translate_text():
    """Text translation endpoint"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No JSON data received'}), 400
        
        text = data.get('text', '').strip()
        target_language = data.get('target_language', '')
        
        if not text or not target_language:
            return jsonify({'error': 'Missing text or target_language'}), 400
            
        source_language = 'en' if target_language == 'ta' else 'ta'
        
        # Test response
        translated_text = f'[TEST] {text} -> {target_language}'
        logger.info(f"✅ Translated: {text} -> {translated_text}")
        
        return jsonify({
            'success': True,
            'translatedText': translated_text,
            'source_language': source_language,
            'target_language': target_language,
            'original_text': text
        })
    except Exception as e:
        logger.error("❌ Text translation error:")
        logger.error(traceback.format_exc())
        return jsonify({
            'error': 'Translation failed',
            'message': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/translate-speech', methods=['POST'])
def translate_speech():
    """Speech translation endpoint"""
    try:
        logger.info("\n=== Speech Translation Request ===")
        logger.info(f"Content-Type: {request.content_type}")
        logger.info(f"Files: {list(request.files.keys())}")
        logger.info(f"Form data: {dict(request.form)}")
        
        # Check for audio file
        if 'audio' not in request.files:
            logger.error("❌ No audio file in request")
            return jsonify({
                'error': 'No audio file received',
                'details': 'The request must include an audio file with key "audio"'
            }), 400
            
        audio = request.files['audio']
        if not audio.filename:
            logger.error("❌ Invalid audio file (no filename)")
            return jsonify({
                'error': 'Invalid audio file',
                'details': 'The audio file must have a filename'
            }), 400
            
        # Get target language
        target_language = request.form.get('target_language', 'en')
        source_language = 'en' if target_language == 'ta' else 'ta'
        
        # Log audio details
        logger.info("Audio file details:")
        logger.info(f"  - Filename: {audio.filename}")
        logger.info(f"  - Content type: {audio.content_type}")
        logger.info(f"  - Headers: {audio.headers}")
        
        # Save and analyze audio
        try:
            audio_content = audio.read()
            content_size = len(audio_content)
            logger.info(f"  - Content size: {content_size} bytes")
            
            # Analyze WAV header if present
            if content_size >= 44 and audio_content.startswith(b'RIFF'):
                logger.info("  - Found WAV header:")
                logger.info(f"    - Format: {audio_content[8:12].decode('ascii')}")
                sample_rate = int.from_bytes(audio_content[24:28], 'little')
                channels = int.from_bytes(audio_content[22:24], 'little')
                bits_per_sample = int.from_bytes(audio_content[34:36], 'little')
                logger.info(f"    - Sample rate: {sample_rate} Hz")
                logger.info(f"    - Channels: {channels}")
                logger.info(f"    - Bits per sample: {bits_per_sample}")
            else:
                logger.info("  - No WAV header found or invalid format")
            
            audio.seek(0)  # Reset file pointer
        except Exception as e:
            logger.error(f"❌ Failed to analyze audio content: {e}")
            logger.error(traceback.format_exc())
        
        # Test response
        transcribed_text = '[TEST] Speech transcribed successfully'
        translated_text = f'[TEST] Translated to {target_language}'
        
        logger.info("✅ Processing successful")
        logger.info(f"  - Transcribed: {transcribed_text}")
        logger.info(f"  - Translated: {translated_text}")
        
        return jsonify({
            'success': True,
            'transcribedText': transcribed_text,
            'translatedText': translated_text,
            'source_language': source_language,
            'target_language': target_language
        })
        
    except Exception as e:
        logger.error("❌ Speech translation error:")
        logger.error(traceback.format_exc())
        return jsonify({
            'error': 'Speech translation failed',
            'message': str(e),
            'traceback': traceback.format_exc()
        }), 500

@app.route('/api/test-speech', methods=['POST'])
def test_speech():
    """Test speech endpoint"""
    try:
        data = request.get_json()
        target_language = data.get('target_language', 'en') if data else 'en'
        source_language = 'en' if target_language == 'ta' else 'ta'
        
        return jsonify({
            'success': True,
            'transcribedText': '[TEST] Speech test successful',
            'translatedText': f'[TEST] Translation to {target_language}',
            'source_language': source_language,
            'target_language': target_language
        })
    except Exception as e:
        logger.error("❌ Test speech error:")
        logger.error(traceback.format_exc())
        return jsonify({
            'error': 'Test speech failed',
            'message': str(e),
            'traceback': traceback.format_exc()
        }), 500

def main():
    """Main entry point"""
    try:
        # Get port from environment or use default
        port = int(os.environ.get('PORT', 5001))
        
        print("\n🚀 Starting server...")
        print(f"📍 Server will run on http://127.0.0.1:{port}")
        print("📝 Available endpoints:")
        print("   GET  /api/health")
        print("   POST /api/translate-text")
        print("   POST /api/translate-speech")
        print("   POST /api/test-speech")
        print("\n⚡ Server is starting...\n")
        
        # Start server
        app.run(
            host='127.0.0.1',
            port=port,
            debug=True,  # Enable debug mode for better error messages
            use_reloader=False
        )
    except Exception as e:
        print(f"\n❌ Failed to start server: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()