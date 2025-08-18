import React from 'react';
import { useTranslation } from '../context/TranslationContext';

function LanguageSelector() {
  const { translationDirection, supportedLanguages, dispatch } = useTranslation();

  const handleDirectionChange = (event) => {
    dispatch({
      type: 'SET_TRANSLATION_DIRECTION',
      payload: event.target.value
    });
  };

  return (
    <div className="bg-gray-50 rounded-xl p-4">
      <label className="block text-sm font-medium text-gray-700 mb-2">
        Translation Direction
      </label>
      <div className="relative">
        <select
          value={translationDirection}
          onChange={handleDirectionChange}
          className="block w-full px-4 py-3 text-gray-900 bg-white border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 appearance-none cursor-pointer"
        >
          {supportedLanguages.map((language) => (
            <option key={language.value} value={language.value}>
              {language.label}
            </option>
          ))}
        </select>
        <div className="absolute inset-y-0 right-0 flex items-center px-2 pointer-events-none">
          <svg className="w-4 h-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 9l-7 7-7-7" />
          </svg>
        </div>
      </div>
      
      <div className="mt-3 flex items-center justify-center space-x-2 text-sm text-gray-600">
        <span className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full font-medium">
          {supportedLanguages.find(lang => lang.value === translationDirection)?.inputLang.toUpperCase()}
        </span>
        <svg className="w-4 h-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16V4m0 0L3 8m4-4l4 4m6 0v12m0 0l4-4m-4 4l-4-4" />
        </svg>
        <span className="px-3 py-1 bg-green-100 text-green-800 rounded-full font-medium">
          {supportedLanguages.find(lang => lang.value === translationDirection)?.outputLang.toUpperCase()}
        </span>
      </div>
    </div>
  );
}

export default LanguageSelector;
