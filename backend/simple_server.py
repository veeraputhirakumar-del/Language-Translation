#!/usr/bin/env python3
"""
Simple working Flask server
"""

from app import app

if __name__ == '__main__':
    print("🚀 Starting Simple Flask Server...")
    print("🌐 Server will run on http://127.0.0.1:5001")
    print("📚 API endpoints available:")
    print("   - GET  /api/health")
    print("   - GET  /api/supported-languages")
    print("   - POST /api/translate-text")
    print("   - POST /api/translate-speech")
    print("   - POST /api/tts")
    print("   - POST /api/test-speech")
    print("\nPress Ctrl+C to stop the server")
    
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
