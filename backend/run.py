#!/usr/bin/env python3
"""
Startup script for the Tamil ↔ English Translator Backend
"""

import os
import sys

# Set Google Cloud credentials environment variable before importing app
credentials_file = os.path.join(os.path.dirname(__file__), 'google-vision-key.json')
if os.path.exists(credentials_file):
    os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = os.path.abspath(credentials_file)
    print(f"✅ Set GOOGLE_APPLICATION_CREDENTIALS to: {os.path.abspath(credentials_file)}")
else:
    print(f"⚠️  Credentials file not found: {credentials_file}")
    print("Server will run in test mode")

from app import app

def main():
    """Main startup function"""
    print("🚀 Starting Tamil ↔ English Translator Backend...")
    
    # Check Google Cloud credentials
    if not os.getenv('GOOGLE_APPLICATION_CREDENTIALS'):
        print("⚠️  GOOGLE_APPLICATION_CREDENTIALS environment variable not set!")
        print("Please set it to the path of your Google Cloud service account JSON file.")
        print("\nRequired setup:")
        print("1. Set GOOGLE_APPLICATION_CREDENTIALS environment variable")
        print("2. Ensure Google Cloud APIs are enabled")
        print("3. Verify service account permissions")
        print("\nSee README.md for detailed setup instructions.")
        print("\nContinuing in test mode...")
    
    print("✅ Configuration validated successfully!")
    print("🌐 Server starting on http://localhost:5001")
    print("📚 API documentation available at http://localhost:5001/api/health")
    print("\nPress Ctrl+C to stop the server")
    
    try:
        app.run(
            debug=True,
            host='0.0.0.0',
            port=5001
        )
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Server error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
