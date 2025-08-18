#!/usr/bin/env python3
"""
Minimal test server to isolate the issue
"""

from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route('/api/health', methods=['GET'])
def health_check():
    """Simple health check"""
    return jsonify({'status': 'healthy', 'message': 'Server is running!'})

@app.route('/api/test', methods=['GET'])
def test():
    """Test endpoint"""
    return jsonify({'message': 'Test endpoint working!'})

if __name__ == '__main__':
    print("🚀 Starting Minimal Test Server...")
    print("🌐 Server starting on http://localhost:5001")
    
    try:
        app.run(host='127.0.0.1', port=5001, debug=False, use_reloader=False)
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
