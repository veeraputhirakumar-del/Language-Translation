import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for the Flask application"""
    
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = os.environ.get('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Google Cloud settings
    GOOGLE_APPLICATION_CREDENTIALS = os.environ.get('GOOGLE_APPLICATION_CREDENTIALS')
    
    # API settings
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    
    # Supported languages
    SUPPORTED_LANGUAGES = {
        'tamil': 'ta',
        'english': 'en'
    }
    
    # Audio settings
    AUDIO_SAMPLE_RATE = 16000  # Hz
    AUDIO_ENCODING = 'LINEAR16'
    
    # TTS settings
    TTS_SAMPLE_RATE = 22050  # Hz
    TTS_AUDIO_ENCODING = 'MP3'
    
    @staticmethod
    def validate_config():
        """Validate that required configuration is set"""
        if not Config.GOOGLE_APPLICATION_CREDENTIALS:
            print("Warning: GOOGLE_APPLICATION_CREDENTIALS not set")
            print("Google Cloud APIs will not work without proper credentials")
            return False
        return True
