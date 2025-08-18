import React, { createContext, useContext, useReducer, useEffect } from 'react';
import axios from 'axios';

const TranslationContext = createContext();

const initialState = {
  inputText: '',
  outputText: '',
  inputAudio: null,
  outputAudio: null,
  translationDirection: 'tamil-to-english',
  isRecording: false,
  isTranslating: false,
  isGeneratingAudio: false,
  error: null,
  history: [],
  supportedLanguages: [
    { value: 'tamil-to-english', label: 'Tamil → English', inputLang: 'ta', outputLang: 'en' },
    { value: 'english-to-tamil', label: 'English → Tamil', inputLang: 'en', outputLang: 'ta' }
  ]
};

const actionTypes = {
  SET_INPUT_TEXT: 'SET_INPUT_TEXT',
  SET_OUTPUT_TEXT: 'SET_OUTPUT_TEXT',
  SET_INPUT_AUDIO: 'SET_INPUT_AUDIO',
  SET_OUTPUT_AUDIO: 'SET_OUTPUT_AUDIO',
  SET_TRANSLATION_DIRECTION: 'SET_TRANSLATION_DIRECTION',
  SET_RECORDING: 'SET_RECORDING',
  SET_TRANSLATING: 'SET_TRANSLATING',
  SET_GENERATING_AUDIO: 'SET_GENERATING_AUDIO',
  SET_ERROR: 'SET_ERROR',
  CLEAR_ERROR: 'CLEAR_ERROR',
  ADD_TO_HISTORY: 'ADD_TO_HISTORY',
  CLEAR_HISTORY: 'CLEAR_HISTORY',
  RESET: 'RESET'
};

function translationReducer(state, action) {
  switch (action.type) {
    case actionTypes.SET_INPUT_TEXT:
      return { ...state, inputText: action.payload };
    case actionTypes.SET_OUTPUT_TEXT:
      return { ...state, outputText: action.payload };
    case actionTypes.SET_INPUT_AUDIO:
      return { ...state, inputAudio: action.payload };
    case actionTypes.SET_OUTPUT_AUDIO:
      return { ...state, outputAudio: action.payload };
    case actionTypes.SET_TRANSLATION_DIRECTION:
      return { ...state, translationDirection: action.payload };
    case actionTypes.SET_RECORDING:
      return { ...state, isRecording: action.payload };
    case actionTypes.SET_TRANSLATING:
      return { ...state, isTranslating: action.payload };
    case actionTypes.SET_GENERATING_AUDIO:
      return { ...state, isGeneratingAudio: action.payload };
    case actionTypes.SET_ERROR:
      return { ...state, error: action.payload };
    case actionTypes.CLEAR_ERROR:
      return { ...state, error: null };
    case actionTypes.ADD_TO_HISTORY:
      return { 
        ...state, 
        history: [action.payload, ...state.history.slice(0, 9)] // Keep last 10
      };
    case actionTypes.CLEAR_HISTORY:
      return { ...state, history: [] };
    case actionTypes.RESET:
      return { ...initialState, history: state.history };
    default:
      return state;
  }
}

export function TranslationProvider({ children }) {
  const [state, dispatch] = useReducer(translationReducer, initialState);

  // Load history from localStorage on mount
  useEffect(() => {
    const savedHistory = localStorage.getItem('translationHistory');
    if (savedHistory) {
      try {
        const history = JSON.parse(savedHistory);
        history.forEach(item => {
          dispatch({ type: actionTypes.ADD_TO_HISTORY, payload: item });
        });
      } catch (error) {
        console.error('Error loading history:', error);
      }
    }
  }, []);

  // Save history to localStorage whenever it changes
  useEffect(() => {
    localStorage.setItem('translationHistory', JSON.stringify(state.history));
  }, [state.history]);

  const translateText = async (text) => {
    if (!text.trim()) return;

    dispatch({ type: actionTypes.SET_TRANSLATING, payload: true });
    dispatch({ type: actionTypes.CLEAR_ERROR });

    try {
      const currentLang = state.supportedLanguages.find(
        lang => lang.value === state.translationDirection
      );

      // Validate language configuration
      if (!currentLang || !currentLang.outputLang) {
        throw new Error('Invalid language configuration. Please refresh the page and try again.');
      }

      console.log('=== Frontend Text Translation Debug ===');
      console.log('Input text:', text);
      console.log('Target language:', currentLang.outputLang);
      console.log('Translation direction:', state.translationDirection);
      console.log('=====================================');

      const response = await axios.post('/api/translate-text', {
        text: text.trim(),
        target_language: currentLang.outputLang
      });

      const translatedText = response.data.translatedText;
      dispatch({ type: actionTypes.SET_OUTPUT_TEXT, payload: translatedText });

      // Add to history
      dispatch({
        type: actionTypes.ADD_TO_HISTORY,
        payload: {
          id: Date.now(),
          inputText: text.trim(),
          outputText: translatedText,
          direction: state.translationDirection,
          timestamp: new Date().toISOString(),
          type: 'text'
        }
      });

    } catch (error) {
      console.error('Translation error:', error);
      console.error('Error response:', error.response);
      
      let errorMessage = 'Translation failed. Please try again.';
      let suggestions = [];
      
      if (error.response?.data) {
        const errorData = error.response.data;
        errorMessage = errorData.message || errorMessage;
        
        // Handle specific error types
        if (errorData.error_type === 'quota_exceeded') {
          errorMessage = 'Translation service quota exceeded. Please try again later.';
          suggestions = [
            'Wait a few minutes before trying again',
            'Check if you have exceeded your Google Cloud quota',
            'Contact administrator if the issue persists'
          ];
        } else if (errorData.error_type === 'authentication_error') {
          errorMessage = 'Translation service authentication failed.';
          suggestions = [
            'Please refresh the page and try again',
            'Contact administrator to check credentials',
            'Service may be temporarily unavailable'
          ];
        } else if (errorData.error_type === 'invalid_request') {
          errorMessage = 'Invalid translation request.';
          suggestions = [
            'Check that your text is not empty',
            'Ensure you are using supported languages',
            'Try with a different text'
          ];
        } else if (errorData.error_type === 'service_unavailable') {
          errorMessage = 'Translation service temporarily unavailable.';
          suggestions = [
            'Please try again in a few minutes',
            'Check your internet connection',
            'Service may be experiencing issues'
          ];
        } else if (errorData.error_type === 'service_error') {
          errorMessage = 'Translation service error.';
          suggestions = [
            'Please try again',
            'Check your internet connection',
            'If the problem persists, contact support'
          ];
        }
        
        // Add debug info for development
        if (process.env.NODE_ENV === 'development' && errorData.details) {
          console.log('Error details:', errorData.details);
        }
      } else if (error.message) {
        errorMessage = error.message;
      }
      
      // Add suggestions to error message
      if (suggestions.length > 0) {
        errorMessage += '\n\nSuggestions:\n' + suggestions.map(s => `• ${s}`).join('\n');
      }
      
      dispatch({ type: actionTypes.SET_ERROR, payload: errorMessage });
    } finally {
      dispatch({ type: actionTypes.SET_TRANSLATING, payload: false });
    }
  };

  const translateSpeech = async (audioBlob) => {
    dispatch({ type: actionTypes.SET_TRANSLATING, payload: true });
    dispatch({ type: actionTypes.CLEAR_ERROR });

    try {
      const currentLang = state.supportedLanguages.find(
        lang => lang.value === state.translationDirection
      );

      // Validate language configuration
      if (!currentLang || !currentLang.outputLang) {
        throw new Error('Invalid language configuration. Please refresh the page and try again.');
      }

      const formData = new FormData();
      
      // Use correct filename based on blob type
      let filename = 'speech_recording';
      if (audioBlob.type.includes('wav')) {
        filename += '.wav';
      } else if (audioBlob.type.includes('mp3')) {
        filename += '.mp3';
      } else if (audioBlob.type.includes('webm')) {
        filename += '.webm';
      } else {
        filename += '.wav'; // Default to WAV
      }
      
      formData.append('audio', audioBlob, filename);
      formData.append('target_language', currentLang.outputLang);

      // Debug logging
      console.log('=== Frontend Speech Translation Debug ===');
      console.log('Audio blob:', audioBlob);
      console.log('Audio blob type:', audioBlob.type);
      console.log('Audio blob size:', audioBlob.size);
      console.log('Target language:', currentLang.outputLang);
      console.log('Translation direction:', state.translationDirection);
      console.log('FormData entries:');
      for (let [key, value] of formData.entries()) {
        console.log(`  ${key}:`, value);
      }
      console.log('Content-Type header:', 'multipart/form-data');
      console.log('=====================================');

      const response = await axios.post('/api/translate-speech', formData);

      const translatedText = response.data.translatedText;
      const transcribedText = response.data.transcribedText;
      
      console.log('✅ Speech translation successful:');
      console.log('   Transcribed text:', transcribedText);
      console.log('   Translated text:', translatedText);
      
      dispatch({ type: actionTypes.SET_OUTPUT_TEXT, payload: translatedText });

      // Add to history
      dispatch({
        type: actionTypes.ADD_TO_HISTORY,
        payload: {
          id: Date.now(),
          inputText: `[Speech: ${transcribedText}]`,
          outputText: translatedText,
          direction: state.translationDirection,
          timestamp: new Date().toISOString(),
          type: 'speech'
        }
      });

    } catch (error) {
      console.error('=== Speech Translation Error ===');
      console.error('Error object:', error);
      console.error('Error message:', error.message);
      console.error('Error name:', error.name);
      console.error('Error stack:', error.stack);
      
      if (error.response) {
        console.error('=== Error Response Details ===');
        console.error('Status:', error.response.status);
        console.error('Status text:', error.response.statusText);
        console.error('Headers:', error.response.headers);
        console.error('Data:', error.response.data);
        console.error('Data type:', typeof error.response.data);
        console.error('Data keys:', Object.keys(error.response.data || {}));
        
        // Try to parse the data if it's a string
        if (typeof error.response.data === 'string') {
          try {
            const parsedData = JSON.parse(error.response.data);
            console.error('Parsed data:', parsedData);
          } catch (parseError) {
            console.error('Could not parse response data as JSON:', parseError);
          }
        }
      } else if (error.request) {
        console.error('=== Request Error ===');
        console.error('Request object:', error.request);
      } else {
        console.error('=== Other Error ===');
        console.error('Error config:', error.config);
      }
      
      let errorMessage = 'Speech translation failed. Please try again.';
      let suggestions = [];
      
      if (error.response?.data) {
        const errorData = error.response.data;
        console.log('Processing error data:', errorData);
        errorMessage = errorData.message || errorMessage;
        
        // Handle specific error types
        if (errorData.error_type === 'service_unavailable') {
          errorMessage = 'Speech translation service is not available.';
          suggestions = [
            'Please check your Google Cloud credentials',
            'Contact administrator to verify service configuration',
            'Service may be temporarily unavailable'
          ];
        } else if (errorData.error_type === 'transcription_failed') {
          errorMessage = 'Could not understand the speech. Please try recording again.';
          suggestions = errorData.suggestions || [
            'Record for at least 2-3 seconds',
            'Speak clearly and avoid background noise',
            'Check microphone permissions and settings',
            'Try recording in a quieter environment'
          ];
          
          // Add audio analysis information if available
          if (errorData.audio_analysis) {
            const analysis = errorData.audio_analysis;
            console.log('Audio analysis:', analysis);
            
            // Add specific feedback based on audio characteristics
            if (analysis.duration_seconds < 1.0) {
              errorMessage = 'Recording too short. Please record for at least 2-3 seconds.';
            } else if (analysis.duration_seconds < 2.0) {
              errorMessage = 'Recording is too short. Please record for at least 2-3 seconds.';
            }
            
            // Add audio details to the error message
            errorMessage += `\n\nAudio Details:\n• Duration: ${analysis.duration_seconds}s\n• File size: ${Math.round(analysis.file_size_bytes / 1024)}KB\n• Sample rate: ${analysis.sample_rate}Hz`;
          }
        } else if (errorData.error_type === 'translation_failed') {
          errorMessage = 'Speech was transcribed but translation failed.';
          suggestions = [
            'Your speech was understood correctly',
            'Please try the translation again',
            'Check your internet connection',
            'Service may be experiencing issues'
          ];
        } else if (errorData.error_type === 'quota_exceeded') {
          errorMessage = 'Translation service quota exceeded. Please try again later.';
          suggestions = [
            'Wait a few minutes before trying again',
            'Check if you have exceeded your Google Cloud quota',
            'Contact administrator if the issue persists'
          ];
        } else if (errorData.error_type === 'authentication_error') {
          errorMessage = 'Translation service authentication failed.';
          suggestions = [
            'Please refresh the page and try again',
            'Contact administrator to check credentials',
            'Service may be temporarily unavailable'
          ];
        } else if (errorData.error_type === 'internal_error') {
          errorMessage = 'An internal error occurred during speech translation.';
          suggestions = [
            'Please try again',
            'Check your internet connection',
            'If the problem persists, contact support'
          ];
        }
        
        // Add debug info for development
        if (process.env.NODE_ENV === 'development' && errorData.details) {
          console.log('Error details:', errorData.details);
        }
        
        // Add audio info if available
        if (errorData.audio_info) {
          console.log('Audio info:', errorData.audio_info);
        }
      } else if (error.message) {
        errorMessage = error.message;
      }
      
      // Add suggestions to error message
      if (suggestions.length > 0) {
        errorMessage += '\n\nSuggestions:\n' + suggestions.map(s => `• ${s}`).join('\n');
      }
      
      console.error('Final error message:', errorMessage);
      dispatch({ type: actionTypes.SET_ERROR, payload: errorMessage });
    } finally {
      dispatch({ type: actionTypes.SET_TRANSLATING, payload: false });
    }
  };

  const generateSpeech = async (text) => {
    if (!text.trim()) return;

    dispatch({ type: actionTypes.SET_GENERATING_AUDIO, payload: true });
    dispatch({ type: actionTypes.CLEAR_ERROR });

    try {
      const currentLang = state.supportedLanguages.find(
        lang => lang.value === state.translationDirection
      );

      const response = await axios.post('/api/tts', {
        text: text.trim(),
        language: currentLang.outputLang
      }, {
        responseType: 'blob'
      });

      // Validate the response
      if (!response.data || response.data.size === 0) {
        throw new Error('Received empty audio data from server');
      }

      // Check if the response is actually audio
      const contentType = response.headers['content-type'];
      if (!contentType || !contentType.includes('audio/')) {
        throw new Error('Server did not return valid audio data');
      }

      // Create audio blob with proper MIME type
      const audioBlob = new Blob([response.data], { 
        type: contentType || 'audio/mpeg' 
      });
      
      // Validate blob size
      if (audioBlob.size < 100) { // Audio files should be at least 100 bytes
        throw new Error('Generated audio file is too small, may be corrupted');
      }

      const audioUrl = URL.createObjectURL(audioBlob);
      dispatch({ type: actionTypes.SET_OUTPUT_AUDIO, payload: audioUrl });

    } catch (error) {
      console.error('Audio generation error:', error);
      
      let errorMessage = 'Audio generation failed. Please try again.';
      
      // Handle different types of errors
      if (error.response?.status === 503) {
        // Service unavailable - TTS not configured
        if (error.response.data?.fallback) {
          errorMessage = 'Text-to-speech is not available. Please configure Google Cloud credentials or try again later.';
        } else {
          errorMessage = 'Text-to-speech service is temporarily unavailable. Please try again later.';
        }
      } else if (error.response?.data?.message) {
        errorMessage = error.response.data.message;
      } else if (error.message) {
        errorMessage = error.message;
      }
      
      // Provide more specific error messages
      if (errorMessage.includes('empty audio data')) {
        errorMessage = 'Server returned empty audio. Please try again.';
      } else if (errorMessage.includes('valid audio data')) {
        errorMessage = 'Server returned invalid audio format. Please try again.';
      } else if (errorMessage.includes('too small')) {
        errorMessage = 'Generated audio is corrupted. Please try again.';
      } else if (errorMessage.includes('Google Cloud credentials')) {
        errorMessage = 'Text-to-speech requires Google Cloud setup. Please contact administrator.';
      }
      
      dispatch({ type: actionTypes.SET_ERROR, payload: errorMessage });
    } finally {
      dispatch({ type: actionTypes.SET_GENERATING_AUDIO, payload: false });
    }
  };

  const clearError = () => {
    dispatch({ type: actionTypes.CLEAR_ERROR });
  };

  const reset = () => {
    dispatch({ type: actionTypes.RESET });
  };

  const clearHistory = () => {
    dispatch({ type: actionTypes.CLEAR_HISTORY });
  };

  const value = {
    ...state,
    translateText,
    translateSpeech,
    generateSpeech,
    clearError,
    reset,
    clearHistory,
    dispatch
  };

  return (
    <TranslationContext.Provider value={value}>
      {children}
    </TranslationContext.Provider>
  );
}

export function useTranslation() {
  const context = useContext(TranslationContext);
  if (!context) {
    throw new Error('useTranslation must be used within a TranslationProvider');
  }
  return context;
}
