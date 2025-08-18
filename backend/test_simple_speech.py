#!/usr/bin/env python3
"""
Simple test for speech recognition only
"""

import os
import sys

# Set Google Cloud credentials
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = 'google-vision-key.json'

try:
    from google.cloud import speech
    print("✅ Google Cloud Speech imported successfully")
    
    # Test speech client creation
    speech_client = speech.SpeechClient()
    print("✅ Speech client created successfully")
    
    # Read test audio file
    with open('test_audio.wav', 'rb') as f:
        audio_content = f.read()
    
    print(f"✅ Test audio loaded: {len(audio_content)} bytes")
    
    # Test audio format detection
    if len(audio_content) >= 4:
        header = audio_content[:4]
        print(f"✅ Audio header: {header.hex()}")
        
        if header.startswith(b'RIFF'):
            print("✅ Valid WAV file detected")
            encoding = speech.RecognitionConfig.AudioEncoding.LINEAR16
            sample_rate = 16000
        else:
            print("⚠️  Not a standard WAV file, using LINEAR16")
            encoding = speech.RecognitionConfig.AudioEncoding.LINEAR16
            sample_rate = 16000
    else:
        print("⚠️  Audio file too small")
        encoding = speech.RecognitionConfig.AudioEncoding.LINEAR16
        sample_rate = 16000
    
    print(f"✅ Using encoding: {encoding}, sample rate: {sample_rate}Hz")
    
    # Create recognition config
    config = speech.RecognitionConfig(
        encoding=encoding,
        sample_rate_hertz=sample_rate,
        language_code='en',
        enable_automatic_punctuation=True,
        enable_word_time_offsets=False,
        enable_word_confidence=False
        # Removed model and use_enhanced to use defaults
    )
    
    print("✅ Recognition config created")
    
    # Create recognition audio
    audio = speech.RecognitionAudio(content=audio_content)
    print("✅ Recognition audio created")
    
    # Test the API call
    print("🔄 Testing Google Cloud Speech-to-Text API...")
    response = speech_client.recognize(config=config, audio=audio)
    
    if response.results:
        transcript = response.results[0].alternatives[0].transcript
        confidence = response.results[0].alternatives[0].confidence
        print(f"✅ Speech recognition successful!")
        print(f"   Transcript: '{transcript}'")
        print(f"   Confidence: {confidence:.2f}")
    else:
        print("⚠️  No transcription results (this is normal for test audio)")
        print("   The API worked, but no speech was detected in the test audio")
    
except Exception as e:
    print(f"❌ Error: {e}")
    print(f"   Error type: {type(e).__name__}")
    import traceback
    traceback.print_exc()
