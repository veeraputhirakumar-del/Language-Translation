import wave
import struct
import math
import random

def create_speech_test_audio():
    """Create a test audio file that mimics speech patterns"""
    sample_rate = 16000  # 16 kHz
    duration = 3.0  # 3 seconds
    num_samples = int(sample_rate * duration)
    
    # Create a more speech-like signal with varying frequencies and amplitudes
    samples = []
    
    # Speech typically has frequencies between 85-255 Hz for fundamental frequency
    # and harmonics up to 8kHz
    base_freq = 150  # Hz - typical male voice fundamental frequency
    
    for i in range(num_samples):
        time = i / sample_rate
        
        # Create a complex signal that mimics speech
        # Main frequency component
        main_component = math.sin(2 * math.pi * base_freq * time)
        
        # Add harmonics (speech has multiple frequency components)
        harmonic1 = 0.3 * math.sin(2 * math.pi * base_freq * 2 * time)
        harmonic2 = 0.2 * math.sin(2 * math.pi * base_freq * 3 * time)
        harmonic3 = 0.1 * math.sin(2 * math.pi * base_freq * 4 * time)
        
        # Add some variation to make it more realistic
        variation = 0.1 * math.sin(2 * math.pi * 5 * time)  # 5 Hz modulation
        
        # Combine all components
        sample = main_component + harmonic1 + harmonic2 + harmonic3 + variation
        
        # Add some "breathiness" (random noise component)
        noise = 0.05 * (random.random() - 0.5)
        sample += noise
        
        # Normalize and convert to 16-bit
        sample = max(-1.0, min(1.0, sample))  # Clamp to [-1, 1]
        sample_16bit = int(sample * 16383)  # Use 16383 instead of 32767 for headroom
        samples.append(sample_16bit)
    
    # Write to WAV file
    with wave.open('speech_test_audio.wav', 'wb') as wav_file:
        wav_file.setnchannels(1)  # Mono
        wav_file.setsampwidth(2)  # 16-bit
        wav_file.setframerate(sample_rate)
        wav_file.writeframes(struct.pack('<%dh' % len(samples), *samples))
    
    print(f"✅ Created speech test audio file: speech_test_audio.wav")
    print(f"   Sample rate: {sample_rate} Hz")
    print(f"   Duration: {duration} seconds")
    print(f"   Base frequency: {base_freq} Hz (typical male voice)")
    print(f"   Harmonics: 2x, 3x, 4x base frequency")
    print(f"   Channels: 1 (mono)")
    print(f"   Bit depth: 16-bit")
    print(f"   File size: {len(samples) * 2} bytes")
    print(f"   Note: This is a synthetic speech-like signal for testing")

if __name__ == '__main__':
    create_speech_test_audio()
