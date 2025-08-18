#!/usr/bin/env python3
"""
Simple server runner
"""

import subprocess
import sys
import os

def main():
    print("🚀 Starting simple server...")
    
    # Get the directory of this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    # Check if simple.py exists
    if not os.path.exists('simple.py'):
        print("❌ Error: simple.py not found!")
        return 1
    
    try:
        # Start the server
        print("📍 Server will run on http://127.0.0.1:5001")
        print("📝 Available endpoints:")
        print("   GET  /api/health")
        print("   POST /api/translate-text")
        print("   POST /api/translate-speech")
        print("\n⚡ Starting server...\n")
        
        # Run the server
        subprocess.run([sys.executable, 'simple.py'], check=True)
        
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
        return 0
    except subprocess.CalledProcessError as e:
        print(f"❌ Server failed to start: {e}")
        return 1
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return 1

if __name__ == '__main__':
    sys.exit(main())
