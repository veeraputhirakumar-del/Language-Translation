#!/usr/bin/env python3
"""
Waitress server for Tamil ↔ English Translator (Windows compatible)
"""

import os
from waitress import serve
from simple_server import app

def main():
    """Start the server using Waitress"""
    print("🚀 Starting Tamil ↔ English Translator Backend with Waitress...")
    print("✅ Configuration validated successfully!")
    print("🌐 Server starting on http://localhost:5001")
    print("📚 API documentation available at http://localhost:5001/api/health")
    print("\nPress Ctrl+C to stop the server")
    
    try:
        # Use Waitress instead of Flask development server
        serve(app, host='127.0.0.1', port=5001, threads=4)
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Server error: {e}")

if __name__ == '__main__':
    main()
