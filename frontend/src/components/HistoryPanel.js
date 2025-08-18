import React from 'react';
import { useTranslation } from '../context/TranslationContext';

function HistoryPanel({ isVisible }) {
  const { history, clearHistory, supportedLanguages } = useTranslation();

  const formatTimestamp = (timestamp) => {
    const date = new Date(timestamp);
    const now = new Date();
    const diffInHours = Math.floor((now - date) / (1000 * 60 * 60));
    
    if (diffInHours < 1) {
      return 'Just now';
    } else if (diffInHours < 24) {
      return `${diffInHours} hour${diffInHours > 1 ? 's' : ''} ago`;
    } else {
      return date.toLocaleDateString();
    }
  };

  const getLanguageLabel = (direction) => {
    return supportedLanguages.find(lang => lang.value === direction)?.label || direction;
  };

  const getTypeIcon = (type) => {
    if (type === 'speech') {
      return (
        <svg className="w-4 h-4 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z" />
        </svg>
      );
    }
    return (
      <svg className="w-4 h-4 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
      </svg>
    );
  };

  if (!isVisible) {
    return null;
  }

  return (
    <div className="bg-white rounded-2xl shadow-xl border border-gray-200 overflow-hidden">
      {/* Header */}
      <div className="bg-gradient-to-r from-green-600 to-blue-600 px-6 py-4">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-semibold text-white">Translation History</h2>
          <button
            onClick={clearHistory}
            disabled={history.length === 0}
            className="px-3 py-1 bg-white bg-opacity-20 hover:bg-opacity-30 text-white text-sm rounded-lg transition-colors duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            Clear
          </button>
        </div>
      </div>

      <div className="p-4">
        {history.length === 0 ? (
          <div className="text-center py-12 text-gray-500">
            <svg className="w-16 h-16 mx-auto text-gray-300 mb-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            <p className="text-lg font-medium mb-2">No translations yet</p>
            <p className="text-sm">Your translation history will appear here</p>
          </div>
        ) : (
          <div className="space-y-3 max-h-[600px] overflow-y-auto">
            {history.map((item) => (
              <div
                key={item.id}
                className="bg-gray-50 rounded-lg p-4 border border-gray-200 hover:border-gray-300 transition-colors duration-200"
              >
                {/* Header */}
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center space-x-2">
                    {getTypeIcon(item.type)}
                    <span className="text-xs font-medium text-gray-600 uppercase">
                      {item.type}
                    </span>
                  </div>
                  <span className="text-xs text-gray-500">
                    {formatTimestamp(item.timestamp)}
                  </span>
                </div>

                {/* Language Direction */}
                <div className="mb-3">
                  <span className="text-xs text-gray-600 bg-gray-200 px-2 py-1 rounded">
                    {getLanguageLabel(item.direction)}
                  </span>
                </div>

                {/* Input */}
                <div className="mb-2">
                  <div className="text-xs text-gray-500 mb-1">Input:</div>
                  <div className="text-sm text-gray-800 bg-white px-3 py-2 rounded border border-gray-200">
                    {item.inputText}
                  </div>
                </div>

                {/* Output */}
                <div>
                  <div className="text-xs text-gray-500 mb-1">Output:</div>
                  <div className="text-sm text-gray-800 bg-white px-3 py-2 rounded border border-gray-200">
                    {item.outputText}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Footer */}
      {history.length > 0 && (
        <div className="bg-gray-50 px-6 py-3 border-t border-gray-200">
          <div className="text-center text-sm text-gray-600">
            {history.length} translation{history.length > 1 ? 's' : ''} in history
          </div>
        </div>
      )}
    </div>
  );
}

export default HistoryPanel;
