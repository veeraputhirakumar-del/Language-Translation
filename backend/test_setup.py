#!/usr/bin/env python3
"""
Test script to verify backend setup and dependencies
"""

import sys
import importlib

def test_imports():
    """Test if all required packages can be imported"""
    required_packages = [
        'flask',
        'flask_cors',
        'google.cloud.translate_v2',
        'google.cloud.speech',
        'google.cloud.texttospeech',
        'dotenv'
    ]
    
    print("🧪 Testing package imports...")
    
    for package in required_packages:
        try:
            importlib.import_module(package)
            print(f"✅ {package}")
        except ImportError as e:
            print(f"❌ {package}: {e}")
            return False
    
    return True

def test_config():
    """Test configuration loading"""
    print("\n🔧 Testing configuration...")
    
    try:
        from config import Config
        print("✅ Configuration module loaded")
        
        # Test config validation
        if Config.validate_config():
            print("✅ Configuration validation passed")
        else:
            print("⚠️  Configuration validation failed (expected without .env)")
        
        return True
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False

def test_flask_app():
    """Test Flask app creation"""
    print("\n🌐 Testing Flask app...")
    
    try:
        from app import app
        print("✅ Flask app created successfully")
        print(f"✅ App name: {app.name}")
        return True
    except Exception as e:
        print(f"❌ Flask app error: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 Tamil ↔ English Translator Backend Setup Test")
    print("=" * 50)
    
    # Test Python version
    print(f"🐍 Python version: {sys.version}")
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher required")
        return False
    else:
        print("✅ Python version OK")
    
    # Run tests
    tests = [
        test_imports,
        test_config,
        test_flask_app
    ]
    
    all_passed = True
    for test in tests:
        if not test():
            all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 All tests passed! Backend is ready to run.")
        print("\nNext steps:")
        print("1. Set up Google Cloud credentials")
        print("2. Copy env.example to .env and configure it")
        print("3. Run: python run.py")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        print("\nTroubleshooting:")
        print("1. Install missing packages: pip install -r requirements.txt")
        print("2. Check Python version (3.8+ required)")
        print("3. Verify all files are in place")
    
    return all_passed

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
