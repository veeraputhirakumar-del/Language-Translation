import React, { useState, useRef, useEffect } from 'react';
import { useTranslation } from '../context/TranslationContext';

function OutputSection() {
  const { 
    outputText, 
    outputAudio, 
    isGeneratingAudio, 
    generateSpeech,
    translationDirection,
    supportedLanguages 
  } = useTranslation();

  const [audioError, setAudioError] = useState(null);
  const [isAudioPlaying, setIsAudioPlaying] = useState(false);
  const audioRef = useRef(null);

  const currentLang = supportedLanguages.find(
    lang => lang.value === translationDirection
  );

  const handlePlayAudio = () => {
    if (outputText.trim()) {
      setAudioError(null); // Clear any previous errors
      generateSpeech(outputText);
    }
  };

  const handleAudioError = (error) => {
    console.error('Audio playback error:', error);
    setAudioError('Audio playback failed. Please try generating audio again.');
    
    // Clean up the invalid audio URL
    if (outputAudio) {
      URL.revokeObjectURL(outputAudio);
    }
  };

  const handleAudioLoad = () => {
    setAudioError(null);
  };

  const handleAudioPlay = () => {
    setIsAudioPlaying(true);
  };

  const handleAudioPause = () => {
    setIsAudioPlaying(false);
  };

  const handleAudioEnded = () => {
    setIsAudioPlaying(false);
  };

  // Clean up audio URL when component unmounts or audio changes
  useEffect(() => {
    return () => {
      if (outputAudio && outputAudio.startsWith('blob:')) {
        URL.revokeObjectURL(outputAudio);
      }
    };
  }, [outputAudio]);

  // Additional safety check for audio validity
  useEffect(() => {
    if (outputAudio && !audioError) {
      // Validate audio URL
      const audio = new Audio();
      audio.onerror = () => {
        console.error('Audio validation failed');
        setAudioError('Audio file is invalid or corrupted. Please try generating audio again.');
        // Clean up the invalid audio URL
        if (outputAudio.startsWith('blob:')) {
          URL.revokeObjectURL(outputAudio);
        }
      };
      audio.oncanplay = () => {
        // Audio is valid
        audio.onerror = null;
        audio.oncanplay = null;
      };
      audio.src = outputAudio;
    }
  }, [outputAudio, audioError]);

  const formatTimestamp = (timestamp) => {
    return new Date(timestamp).toLocaleTimeString();
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center space-x-3">
        <h3 className="text-lg font-semibold text-gray-800">Output</h3>
        <div className="flex space-x-2">
          <span className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded-full font-medium">
            {currentLang?.outputLang.toUpperCase()}
          </span>
        </div>
      </div>

      {/* Translated Text */}
      <div className="bg-gray-50 rounded-xl p-6 border border-gray-200">
        <div className="flex items-center justify-between mb-3">
          <h4 className="text-md font-medium text-gray-700">Translated Text</h4>
          <div className="text-xs text-gray-500">
            {currentLang?.label}
          </div>
        </div>
        
        <div className="bg-white rounded-lg p-4 border border-gray-200 min-h-[120px]">
          <p className="text-lg text-gray-800 leading-relaxed whitespace-pre-wrap">
            {outputText}
          </p>
        </div>
      </div>

      {/* Audio Controls */}
      <div className="bg-blue-50 rounded-xl p-6 border border-blue-200">
        <div className="flex items-center justify-between mb-4">
          <h4 className="text-md font-medium text-blue-800">Audio Output</h4>
          <button
            onClick={handlePlayAudio}
            disabled={!outputText.trim() || isGeneratingAudio}
            className="px-6 py-3 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white font-medium rounded-lg transition-colors duration-200 flex items-center space-x-2 disabled:cursor-not-allowed"
          >
            {isGeneratingAudio ? (
              <>
                <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                <span>Generating...</span>
              </>
            ) : (
              <>
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15.536 8.464a5 5 0 010 7.072m2.828-9.9a9 9 0 010 12.728M5.586 15H4a1 1 0 01-1-1v-4a1 1 0 011-1h1.586l4.707-4.707C10.923 3.663 12 4.109 12 5v14c0 .891-1.077 1.337-1.707.707L5.586 15z" />
                </svg>
                <span>Generate Audio</span>
              </>
            )}
          </button>
        </div>

        {/* Audio Player */}
        {outputAudio && !audioError && (
          <div className="bg-white rounded-lg p-4 border border-blue-300">
            <div className="flex items-center space-x-3">
              <svg className="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19V6l12-3v13M9 19c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zm12-3c0 1.105-1.343 2-3 2s-3-.895-3-2 1.343-2 3-2 3 .895 3 2zM9 10l12-3" />
              </svg>
              <audio
                ref={audioRef}
                controls
                className="flex-1"
                src={outputAudio}
                onError={handleAudioError}
                onLoadStart={handleAudioLoad}
                onPlay={handleAudioPlay}
                onPause={handleAudioPause}
                onEnded={handleAudioEnded}
                preload="metadata"
              >
                Your browser does not support the audio element.
              </audio>
            </div>
            
            <div className="mt-3 text-xs text-blue-600">
              <span className="font-medium">Generated at:</span> {formatTimestamp(Date.now())}
              {isAudioPlaying && (
                <span className="ml-2 text-green-600">● Playing</span>
              )}
            </div>
          </div>
        )}

        {/* Audio Error Display */}
        {audioError && (
          <div className="bg-red-50 rounded-lg p-4 border border-red-200">
            <div className="flex items-center space-x-2 text-red-700">
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              <span className="text-sm font-medium">{audioError}</span>
            </div>
            <button
              onClick={handlePlayAudio}
              className="mt-2 px-4 py-2 bg-red-600 hover:bg-red-700 text-white text-sm rounded-md transition-colors duration-200"
            >
              Try Again
            </button>
          </div>
        )}

        {!outputAudio && !isGeneratingAudio && !audioError && (
          <div className="text-center py-8 text-gray-500">
            <svg className="w-16 h-16 mx-auto text-gray-300 mb-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15.536 8.464a5 5 0 010 7.072m2.828-9.9a9 9 0 010 12.728M5.586 15H4a1 1 0 01-1-1v-4a1 1 0 011-1h1.586l4.707-4.707C10.923 3.663 12 4.109 12 5v14c0 .891-1.077 1.337-1.707.707L5.586 15z" />
            </svg>
            <p className="text-sm">Click "Generate Audio" to hear the translation</p>
          </div>
        )}
      </div>

      {/* Translation Info */}
      <div className="bg-gray-50 rounded-lg p-4 border border-gray-200">
        <div className="flex items-center justify-between text-sm text-gray-600">
          <span>Translation completed successfully</span>
          <span>{formatTimestamp(Date.now())}</span>
        </div>
      </div>
    </div>
  );
}

export default OutputSection;
