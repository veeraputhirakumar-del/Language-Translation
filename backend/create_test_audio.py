#!/usr/bin/env python3
"""
Create a proper test audio file for speech recognition testing
"""

import wave
import struct
import math

def create_test_audio():
    """Create a simple test audio file with a sine wave"""
    
    # Audio parameters
    sample_rate = 16000  # 16 kHz
    duration = 2.0  # 2 seconds
    frequency = 440  # 440 Hz (A note)
    
    # Generate samples
    num_samples = int(sample_rate * duration)
    samples = []
    
    for i in range(num_samples):
        # Generate sine wave
        sample = math.sin(2 * math.pi * frequency * i / sample_rate)
        # Convert to 16-bit PCM
        sample_16bit = int(sample * 32767)
        samples.append(sample_16bit)
    
    # Create WAV file
    with wave.open('test_audio.wav', 'wb') as wav_file:
        wav_file.setnchannels(1)  # Mono
        wav_file.setsampwidth(2)  # 16-bit
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(struct.pack('<%dh' % len(samples), *samples))
    
    print(f"✅ Created test audio file: test_audio.wav")
    print(f"   Sample rate: {sample_rate} Hz")
    print(f"   Duration: {duration} seconds")
    print(f"   Frequency: {frequency} Hz")
    print(f"   Channels: 1 (mono)")
    print(f"   Bit depth: 16-bit")
    print(f"   File size: {len(samples) * 2} bytes")

if __name__ == '__main__':
    create_test_audio()
