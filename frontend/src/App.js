import React, { useState, useEffect } from 'react';
import Header from './components/Header';
import Translator from './components/Translator';
import HistoryPanel from './components/HistoryPanel';
import { TranslationProvider } from './context/TranslationContext';

function App() {
  const [showHistory, setShowHistory] = useState(false);

  return (
    <TranslationProvider>
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
        <Header onHistoryToggle={() => setShowHistory(!showHistory)} />
        
        <div className="container mx-auto px-4 py-8">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            {/* Main Translator */}
            <div className="lg:col-span-2">
              <Translator />
            </div>
            
            {/* History Panel */}
            <div className="lg:col-span-1">
              <HistoryPanel isVisible={showHistory} />
            </div>
          </div>
        </div>
      </div>
    </TranslationProvider>
  );
}

export default App;
