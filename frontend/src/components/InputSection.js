import React, { useState, useRef, useEffect } from 'react';
import { useTranslation } from '../context/TranslationContext';
import SpeechRecorder from './SpeechRecorder';

function InputSection() {
  const { 
    inputText, 
    dispatch, 
    translateText, 
    translateSpeech,
    isTranslating 
  } = useTranslation();

  const [isRecording, setIsRecording] = useState(false);
  const textareaRef = useRef(null);

  const handleTextChange = (event) => {
    dispatch({
      type: 'SET_INPUT_TEXT',
      payload: event.target.value
    });
  };

  const handleTextSubmit = () => {
    if (inputText.trim() && !isTranslating) {
      translateText(inputText);
    }
  };

  const handleKeyPress = (event) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      handleTextSubmit();
    }
  };

  const handleSpeechRecording = async (audioBlob) => {
    if (audioBlob && !isTranslating) {
      translateSpeech(audioBlob);
    }
  };

  const handleTestAudio = async (audioBlob) => {
    if (audioBlob) {
      try {
        console.log('🧪 Testing audio recording...');
        console.log('Audio blob:', audioBlob);
        console.log('Audio size:', audioBlob.size, 'bytes');
        console.log('Audio type:', audioBlob.type);
        
        // Create FormData for the test
        const formData = new FormData();
        formData.append('audio', audioBlob, 'test_recording.wav');
        
        // Test the audio with the backend
        const response = await fetch('/api/test-audio', {
          method: 'POST',
          body: formData
        });
        
        const result = await response.json();
        
        if (response.ok) {
          console.log('✅ Audio test successful:', result);
          alert(`Audio test successful!\n\nFormat: ${result.analysis.format}\nSize: ${result.analysis.size_kb} KB\nValid WAV: ${result.analysis.is_valid_wav ? 'Yes' : 'No'}`);
        } else {
          console.error('❌ Audio test failed:', result);
          alert(`Audio test failed: ${result.message}`);
        }
        
      } catch (error) {
        console.error('❌ Audio test error:', error);
        alert(`Audio test error: ${error.message}`);
      }
    }
  };

  const handleRecordingToggle = (recording) => {
    setIsRecording(recording);
    dispatch({
      type: 'SET_RECORDING',
      payload: recording
    });
  };

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`;
    }
  }, [inputText]);

  return (
    <div className="space-y-4">
      <div className="flex items-center space-x-3">
        <h3 className="text-lg font-semibold text-gray-800">Input</h3>
        <div className="flex space-x-2">
          <span className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-full font-medium">
            Text
          </span>
          <span className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded-full font-medium">
            Speech
          </span>
        </div>
      </div>

      {/* Text Input */}
      <div className="space-y-3">
        <div className="relative">
          <textarea
            ref={textareaRef}
            value={inputText}
            onChange={handleTextChange}
            onKeyPress={handleKeyPress}
            placeholder="Type your text here... (Press Enter to translate)"
            className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 resize-none min-h-[120px] max-h-[300px]"
            disabled={isTranslating}
          />
          <div className="absolute bottom-3 right-3 text-xs text-gray-400">
            {inputText.length} characters
          </div>
        </div>

        <div className="flex items-center justify-between">
          <button
            onClick={handleTextSubmit}
            disabled={!inputText.trim() || isTranslating}
            className="px-6 py-3 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white font-medium rounded-lg transition-colors duration-200 flex items-center space-x-2 disabled:cursor-not-allowed"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16V4m0 0L3 8m4-4l4 4m6 0v12m0 0l4-4m-4 4l-4-4" />
            </svg>
            <span>Translate Text</span>
          </button>

          <div className="text-sm text-gray-500">
            Or use speech input below
          </div>
        </div>
      </div>

      {/* Divider */}
      <div className="relative">
        <div className="absolute inset-0 flex items-center">
          <div className="w-full border-t border-gray-300"></div>
        </div>
        <div className="relative flex justify-center text-sm">
          <span className="px-2 bg-white text-gray-500">OR</span>
        </div>
      </div>

      {/* Speech Input */}
      <div className="space-y-3">
        <div className="flex items-center space-x-3">
          <h4 className="text-md font-medium text-gray-700">Speech Input</h4>
          {isRecording && (
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-red-500 rounded-full animate-pulse"></div>
              <span className="text-sm text-red-600 font-medium">Recording...</span>
            </div>
          )}
        </div>

        <SpeechRecorder
          onRecordingToggle={handleRecordingToggle}
          onRecordingComplete={handleSpeechRecording}
          isRecording={isRecording}
          disabled={isTranslating}
        />

        {/* Test Audio Button */}
        <div className="flex justify-center">
          <button
            onClick={() => {
              // Create a test recording to analyze the format
              if (window.testAudioBlob) {
                handleTestAudio(window.testAudioBlob);
              } else {
                alert('Please record some audio first, then try again. The test will analyze the last recorded audio.');
              }
            }}
            className="px-4 py-2 bg-yellow-500 hover:bg-yellow-600 text-white text-sm rounded-md transition-colors duration-200 flex items-center space-x-2"
            title="Record audio first, then click this to test the format"
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <span>Test Audio Format</span>
          </button>
        </div>
        
        <div className="text-center text-xs text-gray-500">
          <p>💡 <strong>Debug Tip:</strong> Record audio first, then check the console for detailed information</p>
          <p>The test endpoint will analyze your audio file format and compatibility</p>
        </div>
      </div>
    </div>
  );
}

export default InputSection;
