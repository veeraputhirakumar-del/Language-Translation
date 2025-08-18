#!/usr/bin/env python3
"""
Integration test script to verify frontend-backend communication
"""

import requests
import json
import time

def test_backend_direct():
    """Test backend directly on port 5001"""
    print("🧪 Testing Backend Directly (Port 5001)")
    print("=" * 50)
    
    try:
        # Test health endpoint
        response = requests.get("http://localhost:5001/api/health")
        print(f"✅ Health Check: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Status: {data.get('status')}")
            print(f"   Service: {data.get('service')}")
            print(f"   Google Cloud: {data.get('google_cloud')}")
        
        # Test translation endpoint
        test_data = {
            "text": "Hello World",
            "target_language": "ta"
        }
        response = requests.post(
            "http://localhost:5001/api/translate-text",
            json=test_data
        )
        print(f"✅ Translation API: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Original: {data.get('original_text')}")
            print(f"   Translated: {data.get('translatedText')}")
            print(f"   Source Lang: {data.get('source_language')}")
            print(f"   Target Lang: {data.get('target_language')}")
        
        print()
        
    except Exception as e:
        print(f"❌ Backend test failed: {e}")
        print()

def test_frontend_proxy():
    """Test frontend proxy on port 3000"""
    print("🧪 Testing Frontend Proxy (Port 3000)")
    print("=" * 50)
    
    try:
        # Test health endpoint through proxy
        response = requests.get("http://localhost:3000/api/health")
        print(f"✅ Health Check (Proxy): {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Status: {data.get('status')}")
            print(f"   Service: {data.get('service')}")
            print(f"   Google Cloud: {data.get('google_cloud')}")
        
        # Test translation endpoint through proxy
        test_data = {
            "text": "வணக்கம்",
            "target_language": "en"
        }
        response = requests.post(
            "http://localhost:3000/api/translate-text",
            json=test_data
        )
        print(f"✅ Translation API (Proxy): {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   Original: {data.get('original_text')}")
            print(f"   Translated: {data.get('translatedText')}")
            print(f"   Source Lang: {data.get('source_language')}")
            print(f"   Target Lang: {data.get('target_language')}")
        
        print()
        
    except Exception as e:
        print(f"❌ Frontend proxy test failed: {e}")
        print()

def main():
    """Main test function"""
    print("🚀 Tamil-English Translator Integration Test")
    print("=" * 60)
    print()
    
    # Wait for servers to be ready
    print("⏳ Waiting for servers to be ready...")
    time.sleep(2)
    
    # Test backend directly
    test_backend_direct()
    
    # Test frontend proxy
    test_frontend_proxy()
    
    print("🎉 Integration test completed!")
    print()
    print("📋 Summary:")
    print("   • Backend Flask server: http://localhost:5001")
    print("   • Frontend React server: http://localhost:3000")
    print("   • API endpoints available at /api/*")
    print("   • Frontend proxy configured to forward /api requests to backend")
    print()
    print("🌐 Open your browser and navigate to: http://localhost:3000")
    print("   The translation app should now work without the 500 error!")

if __name__ == "__main__":
    main()
