from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'Simple server is running'
    })

@app.route('/api/translate-text', methods=['POST'])
def translate_text():
    """Simple text translation endpoint"""
    try:
        print("\n=== Text Translation Request ===")
        print(f"Headers: {dict(request.headers)}")
        
        data = request.get_json()
        print(f"Request data: {data}")
        
        if not data:
            return jsonify({'error': 'No data received'}), 400
            
        text = data.get('text', '')
        target_language = data.get('target_language', '')
        
        print(f"Text: {text}")
        print(f"Target language: {target_language}")
        
        if not text or not target_language:
            return jsonify({'error': 'Missing text or target_language'}), 400
            
        # Simple test response
        response = {
            'success': True,
            'translatedText': f'[TEST] {text} -> {target_language}',
            'source_language': 'en' if target_language == 'ta' else 'ta',
            'target_language': target_language,
            'original_text': text
        }
        
        print(f"Response: {response}")
        return jsonify(response)
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/translate-speech', methods=['POST'])
def translate_speech():
    """Simple speech translation endpoint"""
    try:
        print("\n=== Speech Translation Request ===")
        print(f"Headers: {dict(request.headers)}")
        print(f"Files: {list(request.files.keys())}")
        print(f"Form data: {dict(request.form)}")
        
        target_language = request.form.get('target_language', 'en')
        
        # Simple test response
        response = {
            'success': True,
            'transcribedText': '[TEST] Speech transcribed successfully',
            'translatedText': f'[TEST] Translated to {target_language}',
            'source_language': 'en' if target_language == 'ta' else 'ta',
            'target_language': target_language
        }
        
        print(f"Response: {response}")
        return jsonify(response)
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("\n🚀 Starting simple server...")
    print("📍 Server will run on http://127.0.0.1:5001")
    print("📝 Available endpoints:")
    print("   GET  /api/health")
    print("   POST /api/translate-text")
    print("   POST /api/translate-speech")
    print("\n⚡ Server is starting...\n")
    
    app.run(host='127.0.0.1', port=5001, debug=True)