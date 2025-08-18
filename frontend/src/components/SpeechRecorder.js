import React, { useState, useRef, useEffect } from 'react';

function SpeechRecorder({ onRecordingToggle, onRecordingComplete, isRecording, disabled }) {
  const [isSupported, setIsSupported] = useState(true);
  const [isRequestingPermission, setIsRequestingPermission] = useState(false);
  const [recordingDuration, setRecordingDuration] = useState(0);
  const streamRef = useRef(null);
  const audioContextRef = useRef(null);
  const recordingIntervalRef = useRef(null);
  const audioChunksRef = useRef([]);

  useEffect(() => {
    // Check if audio recording is supported
    if (!navigator.mediaDevices || !window.AudioContext) {
      setIsSupported(false);
      return;
    }
    
    console.log('=== Audio Recording Support Check ===');
    console.log('navigator.mediaDevices supported:', !!navigator.mediaDevices);
    console.log('AudioContext supported:', !!window.AudioContext);
    console.log('====================================');
  }, []);

  // Enhance audio for better speech recognition
  const enhanceSpeechAudio = (audioData) => {
    console.log('Enhancing audio for speech recognition...');
    
    const enhancedData = new Int16Array(audioData.length);
    
    // Speech frequencies are typically between 85-255 Hz (fundamental) and up to 8kHz (harmonics)
    // Apply gentle filtering and enhancement
    for (let i = 0; i < audioData.length; i++) {
      let sample = audioData[i];
      
      // Convert to float for processing
      let floatSample = sample / 32768.0;
      
      // Apply gentle amplification for speech frequencies
      // This helps with quiet speech
      floatSample = floatSample * 1.2;
      
      // Prevent clipping
      floatSample = Math.max(-0.95, Math.min(0.95, floatSample));
      
      // Convert back to int16
      enhancedData[i] = Math.round(floatSample * 32767);
    }
    
    console.log('Audio enhancement completed');
    return enhancedData;
  };

  // Resample audio data to target sample rate
  const resampleAudio = (audioData, fromSampleRate, toSampleRate) => {
    if (fromSampleRate === toSampleRate) {
      return audioData;
    }
    
    console.log(`Resampling audio from ${fromSampleRate}Hz to ${toSampleRate}Hz`);
    
    const ratio = fromSampleRate / toSampleRate;
    const newLength = Math.round(audioData.length / ratio);
    const resampledData = new Int16Array(newLength);
    
    for (let i = 0; i < newLength; i++) {
      const oldIndex = Math.round(i * ratio);
      if (oldIndex < audioData.length) {
        resampledData[i] = audioData[oldIndex];
      }
    }
    
    console.log(`Resampled audio: ${audioData.length} samples → ${resampledData.length} samples`);
    return resampledData;
  };

  const startRecording = async () => {
    try {
      console.log('=== Starting Audio Recording ===');
      setIsRequestingPermission(true);
      
      // Clear any existing chunks
      audioChunksRef.current = [];
      
      const stream = await navigator.mediaDevices.getUserMedia({ 
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          sampleRate: 16000,  // Use 16kHz for better speech recognition compatibility
          channelCount: 1,    // Mono for better speech recognition
          autoGainControl: true,  // Enable auto gain for better volume
          // Add additional constraints for better speech quality
          latency: 0.01,      // Low latency
          googEchoCancellation: true,  // Google's echo cancellation
          googAutoGainControl: true,   // Google's auto gain control
          googNoiseSuppression: true,  // Google's noise suppression
          googHighpassFilter: true,    // High-pass filter to remove low-frequency noise
          googTypingNoiseDetection: true,  // Detect typing noise
          googAudioMirroring: false    // Disable audio mirroring
        } 
      });
      
      console.log('Microphone access granted, stream tracks:', stream.getTracks().length);
      streamRef.current = stream;
      
      // Start direct audio recording using AudioContext
      await startDirectAudioRecording(stream);
      
      setIsRequestingPermission(false);
      onRecordingToggle(true);
      
      // Start duration timer
      setRecordingDuration(0);
      recordingIntervalRef.current = setInterval(() => {
        setRecordingDuration(prev => prev + 1);
      }, 1000);
      
    } catch (error) {
      console.error('Error starting recording:', error);
      setIsRequestingPermission(false);
      
      if (error.name === 'NotAllowedError') {
        alert('Microphone access denied. Please allow microphone access to use speech input.');
      } else {
        alert('Error accessing microphone. Please check your microphone settings.');
      }
    }
  };

  // Direct audio recording using AudioContext - more reliable than MediaRecorder
  const startDirectAudioRecording = async (stream) => {
    try {
      console.log('=== Starting Direct Audio Recording ===');
      
      // Create AudioContext
      audioContextRef.current = new (window.AudioContext || window.webkitAudioContext)();
      const audioContext = audioContextRef.current;
      
      // Resume AudioContext if suspended
      if (audioContext.state === 'suspended') {
        await audioContext.resume();
      }
      
      console.log('AudioContext state:', audioContext.state);
      console.log('AudioContext sample rate:', audioContext.sampleRate);
      
      const source = audioContext.createMediaStreamSource(stream);
      
      // Use smaller buffer size for better real-time processing
      const bufferSize = 2048; // Reduced from 4096 for better quality
      const processor = audioContext.createScriptProcessor(bufferSize, 1, 1);
      
      processor.onaudioprocess = (event) => {
        const inputBuffer = event.inputBuffer;
        const inputData = inputBuffer.getChannelData(0);
        
        // Apply advanced audio enhancement for better speech recognition
        const enhancedData = new Float32Array(inputData.length);
        
        // Calculate RMS for normalization
        let rms = 0;
        for (let i = 0; i < inputData.length; i++) {
          rms += inputData[i] * inputData[i];
        }
        rms = Math.sqrt(rms / inputData.length);
        
        // Apply noise gate and enhancement
        for (let i = 0; i < inputData.length; i++) {
          let sample = inputData[i];
          
          // Noise gate - only process samples above threshold
          if (Math.abs(sample) > 0.003) { // Lower threshold for better sensitivity
            // Apply gentle compression and normalization
            if (rms > 0) {
              sample = sample * (0.4 / rms); // Normalize to target level
            }
            
            // Apply slight amplification for speech frequencies
            sample = sample * 1.8;
            
            // Prevent clipping
            sample = Math.max(-0.95, Math.min(0.95, sample));
          } else {
            // Apply noise reduction for quiet samples
            sample = sample * 0.05;
          }
          
          enhancedData[i] = sample;
        }
        
        // Convert Float32Array to Int16Array for better compatibility
        const int16Array = new Int16Array(enhancedData.length);
        for (let i = 0; i < enhancedData.length; i++) {
          int16Array[i] = Math.max(-32768, Math.min(32767, enhancedData[i] * 32767));
        }
        
        // Store the audio chunk
        audioChunksRef.current.push(int16Array);
        
        // Log progress every 100 chunks
        if (audioChunksRef.current.length % 100 === 0) {
          console.log(`Recording progress: ${audioChunksRef.current.length} chunks collected`);
        }
      };
      
      // Connect the audio nodes
      source.connect(processor);
      processor.connect(audioContext.destination);
      
      console.log('Direct audio recording started successfully');
      
      // Store references for cleanup
      audioContextRef.current.processor = processor;
      audioContextRef.current.source = source;
      
    } catch (error) {
      console.error('Direct audio recording failed:', error);
      throw error;
    }
  };

  const stopRecording = () => {
    console.log('=== Stopping Audio Recording ===');
    
    try {
      // Stop the audio processing
      if (audioContextRef.current && audioContextRef.current.processor) {
        const { processor, source } = audioContextRef.current;
        
        // Disconnect nodes
        source.disconnect();
        processor.disconnect();
        
        console.log('Audio nodes disconnected');
      }
      
      // Stop all stream tracks
      if (streamRef.current) {
        streamRef.current.getTracks().forEach(track => {
          console.log('Stopping track:', track.kind, track.readyState);
          track.stop();
        });
        streamRef.current = null;
      }
      
      // Create audio blob from collected chunks
      createAudioBlobFromChunks();
      
      // Cleanup AudioContext
      if (audioContextRef.current) {
        audioContextRef.current.close();
        audioContextRef.current = null;
      }
      
      // Clear duration timer
      if (recordingIntervalRef.current) {
        clearInterval(recordingIntervalRef.current);
        recordingIntervalRef.current = null;
      }
      setRecordingDuration(0);
      
      onRecordingToggle(false);
      
    } catch (error) {
      console.error('Error stopping recording:', error);
      onRecordingToggle(false);
    }
  };

  const createAudioBlobFromChunks = () => {
    try {
      console.log('=== Creating Audio Blob ===');
      console.log('Audio chunks collected:', audioChunksRef.current.length);
      
      if (audioChunksRef.current.length === 0) {
        console.error('No audio chunks to process');
        alert('No audio recorded. Please try again.');
        return;
      }
      
      // Calculate total length of all chunks
      let totalLength = 0;
      audioChunksRef.current.forEach(chunk => {
        totalLength += chunk.length;
      });
      
      console.log('Total audio samples:', totalLength);
      
      // Check minimum recording duration (at least 1 second)
      const sampleRate = 16000;  // Use 16kHz for speech recognition
      const minSamples = sampleRate * 1; // 1 second minimum
      
      if (totalLength < minSamples) {
        console.warn(`Recording too short: ${totalLength} samples (${(totalLength/sampleRate).toFixed(2)}s). Minimum: ${minSamples} samples (1s)`);
        // Don't return here - continue with the short recording
      }
      
      // Create a single Int16Array with all samples
      const finalArray = new Int16Array(totalLength);
      let offset = 0;
      
      audioChunksRef.current.forEach(chunk => {
        finalArray.set(chunk, offset);
        offset += chunk.length;
      });
      
      console.log('Combined audio array length:', finalArray.length);
      console.log('Recording duration:', (totalLength / sampleRate).toFixed(2), 'seconds');
      
      // Resample audio to 16kHz if needed
      const targetSampleRate = 16000;
      const actualSampleRate = audioContextRef.current?.sampleRate || 44100;
      let resampledArray = finalArray;
      
      if (actualSampleRate !== targetSampleRate) {
        console.log(`Resampling audio from ${actualSampleRate}Hz to ${targetSampleRate}Hz`);
        resampledArray = resampleAudio(finalArray, actualSampleRate, targetSampleRate);
        console.log(`Resampled audio length: ${resampledArray.length} samples`);
      }
      
      // Apply speech enhancement for better recognition
      console.log('Applying speech enhancement...');
      const enhancedArray = enhanceSpeechAudio(resampledArray);
      console.log('Speech enhancement completed');
      
      // Check for sufficient audio activity (not just silence)
      let activeSamples = 0;
      for (let i = 0; i < enhancedArray.length; i++) {
        if (Math.abs(enhancedArray[i]) > 100) { // Threshold for active audio
          activeSamples++;
        }
      }
      
      const activityRatio = activeSamples / enhancedArray.length;
      if (activityRatio < 0.1) { // At least 10% should be active audio
        console.warn(`Recording too quiet: ${(activityRatio * 100).toFixed(1)}% active audio. Please speak more clearly.`);
        // Don't return here - continue with the quiet recording
      }
      
      console.log(`Audio activity: ${(activityRatio * 100).toFixed(1)}% active samples`);
      
      // Create WAV header with 16kHz sample rate
      const wavHeader = createWAVHeader(enhancedArray.length, targetSampleRate, 1, 16);
      console.log('WAV header created, size:', wavHeader.length, 'bytes');
      
      // Combine header and audio data
      const finalArrayWithHeader = new Uint8Array(wavHeader.length + enhancedArray.byteLength);
      finalArrayWithHeader.set(wavHeader, 0);
      finalArrayWithHeader.set(new Uint8Array(enhancedArray.buffer), wavHeader.length);
      
      console.log('Final array with header size:', finalArrayWithHeader.length, 'bytes');
      
      // Create the final blob with proper WAV format
      const audioBlob = new Blob([finalArrayWithHeader], { 
        type: 'audio/wav'
      });
      
      console.log('Final audio blob created, size:', audioBlob.size, 'bytes');
      console.log('Audio format: WAV, 16-bit PCM, 16kHz, Mono');
      console.log('Blob type:', audioBlob.type);
      console.log('Blob MIME type:', audioBlob.type);
      console.log('Expected MIME type: audio/wav');
      
      // Verify the blob type is correct
      if (!audioBlob.type.includes('wav')) {
        console.warn('⚠️  Warning: Blob type is not WAV:', audioBlob.type);
        console.warn('   This may cause backend recognition issues');
      }
      
      // Also create a backup PCM format for better compatibility
      try {
        // Create a simple PCM blob as fallback
        const pcmBlob = new Blob([finalArray], { 
          type: 'audio/pcm'
        });
        
        // Store both formats globally for testing
        window.testAudioBlob = audioBlob;
        window.testPCMBlob = pcmBlob;
        
        console.log('🔍 Audio blobs stored globally for testing:');
        console.log('   WAV:', audioBlob.size, 'bytes, type:', audioBlob.type);
        console.log('   PCM:', pcmBlob.size, 'bytes, type:', pcmBlob.type);
        
      } catch (error) {
        console.warn('⚠️  Could not create PCM fallback:', error);
        window.testAudioBlob = audioBlob;
      }
      
      // Always send the audio blob, even if validation checks failed
      if (audioBlob.size > 0) {
        console.log('✅ Audio recording successful!');
        
        // Store the audio blob globally for testing
        window.testAudioBlob = audioBlob;
        console.log('🔍 Audio blob stored globally for testing (window.testAudioBlob)');
        
        // Show warnings if validation failed but still send the audio
        if (totalLength < minSamples) {
          console.warn('⚠️  Recording is short but will be sent to backend');
        }
        if (activityRatio < 0.1) {
          console.warn('⚠️  Recording is quiet but will be sent to backend');
        }
        
        onRecordingComplete(audioBlob);
      } else {
        console.error('❌ Created blob has 0 bytes!');
        alert('Audio recording failed. Please try again.');
      }
      
      // Clear chunks for next recording
      audioChunksRef.current = [];
      
    } catch (error) {
      console.error('Error creating audio blob:', error);
      alert('Error creating audio file. Please try again.');
    }
  };

  // Create WAV file header
  const createWAVHeader = (dataLength, sampleRate, channels, bitsPerSample) => {
    // Use 16kHz sample rate for better speech recognition compatibility
    const targetSampleRate = 16000;
    
    const buffer = new ArrayBuffer(44);
    const view = new DataView(buffer);
    
    // RIFF chunk descriptor
    view.setUint32(0, 0x52494646, false); // "RIFF"
    view.setUint32(4, 36 + dataLength * 2, true); // File size (little-endian for RIFF)
    view.setUint32(8, 0x57415645, false); // "WAVE"
    
    // fmt sub-chunk
    view.setUint32(12, 0x666D7420, false); // "fmt "
    view.setUint32(16, 16, true); // Subchunk1Size (16 for PCM) - little-endian
    view.setUint16(20, 1, true); // AudioFormat (1 for PCM) - little-endian
    view.setUint16(22, channels, true); // NumChannels (1 for mono) - little-endian
    view.setUint32(24, targetSampleRate, true); // SampleRate (16000) - little-endian
    view.setUint32(28, targetSampleRate * channels * bitsPerSample / 8, true); // ByteRate - little-endian
    view.setUint16(32, channels * bitsPerSample / 8, true); // BlockAlign - little-endian
    view.setUint16(34, bitsPerSample, true); // BitsPerSample (16) - little-endian
    
    // data sub-chunk
    view.setUint32(36, 0x64617461, false); // "data"
    view.setUint32(40, dataLength * 2, true); // Subchunk2Size - little-endian
    
    console.log('WAV Header Details:');
    console.log('  Original Sample Rate:', sampleRate);
    console.log('  Target Sample Rate:', targetSampleRate);
    console.log('  Channels:', channels);
    console.log('  Bits Per Sample:', bitsPerSample);
    console.log('  Data Length:', dataLength);
    console.log('  File Size:', 36 + dataLength * 2);
    console.log('  Header Hex:', Array.from(new Uint8Array(buffer)).map(b => b.toString(16).padStart(2, '0')).join(' '));
    
    // Verify header integrity
    const headerBytes = new Uint8Array(buffer);
    console.log('  RIFF:', String.fromCharCode(...headerBytes.slice(0, 4)));
    console.log('  WAVE:', String.fromCharCode(...headerBytes.slice(8, 12)));
    console.log('  fmt:', String.fromCharCode(...headerBytes.slice(12, 16)));
    console.log('  data:', String.fromCharCode(...headerBytes.slice(36, 40)));
    
    return new Uint8Array(buffer);
  };

  const handleToggleRecording = () => {
    if (isRecording) {
      stopRecording();
    } else {
      startRecording();
    }
  };

  const handleTestRecording = () => {
    if (isRecording) {
      stopRecording();
    } else {
      startRecording();
    }
  };

  // Test recording function - creates audio but doesn't send to translation
  const createTestAudio = () => {
    if (audioChunksRef.current.length === 0) {
      console.log('No audio recorded yet. Please record some audio first.');
      return;
    }
    
    console.log('🧪 Creating test audio...');
    createAudioBlobFromChunks();
  };

  if (!isSupported) {
    return (
      <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
        <div className="flex items-center space-x-2">
          <svg className="w-5 h-5 text-yellow-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L3.732 16.5c-.77.833.192 2.5 1.732 2.5z" />
          </svg>
          <span className="text-yellow-700 text-sm">
            Speech recording is not supported in your browser. Please use text input instead.
          </span>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col items-center justify-center space-y-4">
      {/* Recording Tips */}
      {!isRecording && (
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-3 max-w-md">
          <div className="flex items-start space-x-2">
            <svg className="w-5 h-5 text-blue-500 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <div className="text-blue-700 text-sm">
              <p className="font-medium mb-1">💡 Recording Tips for Better Speech Recognition:</p>
              <ul className="space-y-1 text-xs">
                <li>• Speak clearly and at normal volume</li>
                <li>• Record in a quiet environment</li>
                <li>• Speak complete sentences (2-3 seconds minimum)</li>
                <li>• Avoid background music or noise</li>
                <li>• Keep microphone close to your mouth</li>
              </ul>
            </div>
          </div>
        </div>
      )}
      
      {/* Recording Status */}
      {isRecording && (
        <div className="bg-green-50 border border-green-200 rounded-lg p-3 max-w-md">
          <div className="flex items-center space-x-2">
            <div className="w-3 h-3 bg-red-500 rounded-full animate-pulse"></div>
            <span className="text-green-700 text-sm font-medium">
              Recording... {recordingDuration}s
            </span>
          </div>
          <div className="mt-2 text-green-600 text-xs">
            <p>🎤 Speak clearly into your microphone</p>
            <p>⏱️ Record for at least 2-3 seconds</p>
            <p>🔇 Ensure quiet environment</p>
          </div>
        </div>
      )}
      
      {/* Recording Button */}
      <button
        onClick={handleToggleRecording}
        disabled={disabled || isRequestingPermission}
        className={`
          relative w-20 h-20 rounded-full flex items-center justify-center transition-all duration-300 transform hover:scale-105 focus:outline-none focus:ring-4 focus:ring-blue-300
          ${isRecording 
            ? 'bg-red-500 hover:bg-red-600 animate-pulse-slow' 
            : 'bg-blue-500 hover:bg-blue-600'
          }
          ${disabled || isRequestingPermission ? 'opacity-50 cursor-not-allowed' : ''}
        `}
      >
        {isRequestingPermission ? (
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-white"></div>
        ) : isRecording ? (
          <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 10a1 1 0 011-1h4a1 1 0 011 1v4a1 1 0 01-1 1h-4a1 1 0 01-1-1v-4z" />
          </svg>
        ) : (
          <svg className="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z" />
          </svg>
        )}
        
        {/* Recording indicator */}
        {isRecording && (
          <div className="absolute -top-1 -right-1 w-4 h-4 bg-red-500 rounded-full animate-ping"></div>
        )}
      </button>
      
      <div className="ml-4 text-sm text-gray-600">
        {isRequestingPermission && 'Requesting microphone access...'}
        {!isRequestingPermission && !isRecording && 'Click to start recording'}
        {!isRequestingPermission && isRecording && (
          <div className="flex items-center space-x-2">
            <span>Recording... {recordingDuration}s</span>
            {recordingDuration < 1 && (
              <span className="text-yellow-600 text-xs">(Keep recording for at least 1 second)</span>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default SpeechRecorder;
