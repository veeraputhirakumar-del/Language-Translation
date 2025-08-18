#!/usr/bin/env python3
"""
Simple HTTP server using Python's built-in http.server
"""

import http.server
import socketserver
import json
import urllib.parse
import os
from urllib.parse import parse_qs, urlparse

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
                'version': '1.0.0'
            }
            self.wfile.write(json.dumps(response).encode())
            
        elif parsed_url.path == '/api/test':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            response = {'message': 'Test endpoint working!'}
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
            # Simple text translation endpoint
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            response = {
                'success': True,
                'translated_text': 'Test translation (backend not fully configured)',
                'source_language': 'en',
                'target_language': 'ta',
                'original_text': 'Test text'
            }
            self.wfile.write(json.dumps(response).encode())
            
        elif parsed_url.path == '/api/translate-speech':
            # Simple speech translation endpoint
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            response = {
                'success': True,
                'transcribed_text': 'Test speech transcription',
                'translated_text': 'Test speech translation',
                'source_language': 'en',
                'target_language': 'ta'
            }
            self.wfile.write(json.dumps(response).encode())
            
        else:
            self.send_response(404)
            self.send_header('Content-type', 'text/plain')
            self.end_headers()
            self.wfile.write(b'Not Found')
    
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

def main():
    """Start the HTTP server"""
    PORT = 5001
    
    print(f"🚀 Starting Simple HTTP Server on port {PORT}...")
    print(f"🌐 Server will be available at http://localhost:{PORT}")
    print(f"📚 Test endpoint: http://localhost:{PORT}/api/health")
    print("\nPress Ctrl+C to stop the server")
    
    try:
        with socketserver.TCPServer(("", PORT), TranslatorHandler) as httpd:
            print(f"✅ Server started successfully on port {PORT}")
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Server error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
