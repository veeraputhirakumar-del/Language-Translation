from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import sys
import logging

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create Flask app
app = Flask(__name__)
CORS(app)

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'Test server is running',
        'mode': 'test'
    })

@app.route('/api/translate-text', methods=['POST'])
def translate_text():
    """Text translation endpoint (Test Mode)"""
    try:
        # Log request
        logger.info(f"📥 Text translation request")
        logger.info(f"Headers: {dict(request.headers)}")
        
        # Get and validate data
        data = request.get_json()
        if not data:
            logger.error("No JSON data received")
            return jsonify({'error': 'No JSON data received'}), 400
        
        text = data.get('text', '').strip()
        target_language = data.get('target_language', '')
        
        logger.info(f"Text: {text}")
        logger.info(f"Target language: {target_language}")
        
        if not text or not target_language:
            logger.error("Missing text or target_language")
            return jsonify({'error': 'Missing text or target_language'}), 400
        
        # Generate test response
        source_language = 'en' if target_language == 'ta' else 'ta'
        translated_text = f'[TEST] {text} -> {target_language}'
        
        response_data = {
            'success': True,
            'translatedText': translated_text,
            'source_language': source_language,
            'target_language': target_language,
            'original_text': text
        }
        
        logger.info(f"✅ Response: {response_data}")
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"❌ Error: {str(e)}", exc_info=True)
        return jsonify({
            'error': 'Translation failed',
            'message': str(e)
        }), 500

@app.route('/api/translate-speech', methods=['POST'])
def translate_speech():
    """Speech translation endpoint (Test Mode)"""
    try:
        # Log request
        logger.info(f"📥 Speech translation request")
        logger.info(f"Headers: {dict(request.headers)}")
        logger.info(f"Files: {list(request.files.keys())}")
        logger.info(f"Form: {dict(request.form)}")
        
        # Get target language
        target_language = request.form.get('target_language', 'en')
        source_language = 'en' if target_language == 'ta' else 'ta'
        
        # Generate test response
        response_data = {
            'success': True,
            'transcribedText': '[TEST] Speech transcribed successfully',
            'translatedText': f'[TEST] Speech translated to {target_language}',
            'source_language': source_language,
            'target_language': target_language
        }
        
        logger.info(f"✅ Response: {response_data}")
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"❌ Error: {str(e)}", exc_info=True)
        return jsonify({
            'error': 'Speech translation failed',
            'message': str(e)
        }), 500

@app.route('/api/test-speech', methods=['POST'])
def test_speech():
    """Test speech endpoint"""
    try:
        # Log request
        logger.info(f"📥 Test speech request")
        logger.info(f"Headers: {dict(request.headers)}")
        
        # Get data
        data = request.get_json()
        target_language = data.get('target_language', 'en') if data else 'en'
        source_language = 'en' if target_language == 'ta' else 'ta'
        
        # Generate test response
        response_data = {
            'success': True,
            'transcribedText': '[TEST] Speech test successful',
            'translatedText': f'[TEST] Translation to {target_language}',
            'source_language': source_language,
            'target_language': target_language
        }
        
        logger.info(f"✅ Response: {response_data}")
        return jsonify(response_data)
        
    except Exception as e:
        logger.error(f"❌ Error: {str(e)}", exc_info=True)
        return jsonify({
            'error': 'Test speech failed',
            'message': str(e)
        }), 500

def main():
    """Main entry point"""
    try:
        # Get port from environment or use default
        port = int(os.environ.get('PORT', 5001))
        
        print("\n🚀 Starting test server...")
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