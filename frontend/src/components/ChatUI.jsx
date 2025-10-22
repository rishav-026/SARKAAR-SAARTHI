import React, { useState, useRef, useEffect } from 'react';
import VoiceRecorder from './VoiceRecorder';
import MessageList from './MessageList';
import LanguageSelector from './LanguageSelector';
import LoadingSpinner from './LoadingSpinner';
import api from '../services/api';
import { useAuth } from '../hooks/useAuth';
import { validateQuery } from '../utils/helpers';

function ChatUI() {
  const [messages, setMessages] = useState([]);
  const [inputText, setInputText] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [language, setLanguage] = useState('en');
  const [audioData, setAudioData] = useState(null);
  const [error, setError] = useState(null);
  const messagesEndRef = useRef(null);
  const { user } = useAuth();

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async () => {
    // Validate query
    const validationError = validateQuery(inputText);
    if (!inputText.trim() && !audioData) {
      setError('Please enter a query or record voice');
      return;
    }

    if (validationError && !audioData) {
      setError(validationError);
      return;
    }

    setError(null);

    const userMessage = {
      role: 'user',
      content: inputText || 'Voice message',
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInputText('');
    setIsLoading(true);

    try {
      const response = await api.post('/query', {
        user_id: user?.email || 'anonymous_' + Date.now(),
        query: inputText,
        language: language,
        audio: audioData,
      });

      const assistantMessage = {
        role: 'assistant',
        content: response.data.answer,
        sources: response.data.sources,
        confidence: response.data.confidence,
        followups: response.data.followups,
        query_id: response.data.query_id,
        timestamp: new Date().toISOString(),
      };

      setMessages((prev) => [...prev, assistantMessage]);
      setAudioData(null);
    } catch (error) {
      console.error('Query failed:', error);
      const errorMessage = {
        role: 'assistant',
        content: error.response?.data?.detail || 'Sorry, I encountered an error. Please try again.',
        timestamp: new Date().toISOString(),
        isError: true,
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleAudioCapture = (base64Audio) => {
    setAudioData(base64Audio);
    setInputText('[Voice Message]');
  };

  const handleFollowupClick = (question) => {
    setInputText(question);
  };

  return (
    <div className="chat-container">
      <div className="bg-white rounded-lg shadow-card h-full flex flex-col">
        {/* Header */}
        <div className="p-4 border-b border-gray-200 flex justify-between items-center bg-gradient-to-r from-blue-500 to-blue-600 text-white rounded-t-lg">
          <div>
            <h2 className="text-xl font-semibold">
              Ask about Government Schemes
            </h2>
            <p className="text-sm mt-1 opacity-90">
              Get information in your language
            </p>
          </div>
          <LanguageSelector value={language} onChange={setLanguage} />
        </div>

        {/* Messages */}
        <div className="messages-container flex-1 overflow-y-auto p-4 bg-gray-50">
          {messages.length === 0 ? (
            <WelcomeScreen onQuestionClick={setInputText} />
          ) : (
            <MessageList messages={messages} onFollowupClick={handleFollowupClick} />
          )}
          {isLoading && (
            <div className="flex justify-center py-4">
              <LoadingSpinner />
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Error Message */}
        {error && (
          <div className="px-4 py-2 bg-red-50 text-red-700 text-sm">
            {error}
          </div>
        )}

        {/* Input */}
        <div className="input-container border-t border-gray-200 bg-white rounded-b-lg">
          <div className="input-wrapper p-4">
            <div className="flex gap-2 items-end">
              <textarea
                className="input-field resize-none flex-1 p-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                placeholder="Type your question here..."
                value={inputText}
                onChange={(e) => setInputText(e.target.value)}
                onKeyPress={handleKeyPress}
                rows={2}
                disabled={isLoading}
              />
              <VoiceRecorder onAudioCapture={handleAudioCapture} disabled={isLoading} />
              <button
                className="btn btn-primary px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-lg font-medium transition disabled:opacity-50 disabled:cursor-not-allowed"
                onClick={handleSend}
                disabled={isLoading || (!inputText.trim() && !audioData)}
              >
                {isLoading ? 'Sending...' : 'Send'}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

function WelcomeScreen({ onQuestionClick }) {
  const sampleQuestions = [
    'What is PM-KISAN scheme?',
    'Who is eligible for Ayushman Bharat?',
    'How to apply for PM Awas Yojana?',
    'What are the benefits of Sukanya Samriddhi Yojana?',
  ];

  return (
    <div className="flex flex-col items-center justify-center h-full text-center p-8">
      <div className="text-6xl mb-4">🇮🇳</div>
      <h3 className="text-2xl font-bold text-gray-800 mb-2">
        Welcome to Sarkaar Saathi!
      </h3>
      <p className="text-gray-600 mb-6 max-w-md">
        Your AI-powered assistant for Government of India schemes.
        Ask questions in your language.
      </p>
      <div className="w-full max-w-lg">
        <h4 className="text-sm font-semibold text-gray-700 mb-3">
          Try asking:
        </h4>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
          {sampleQuestions.map((question, idx) => (
            <button
              key={idx}
              onClick={() => onQuestionClick(question)}
              className="p-3 bg-blue-50 hover:bg-blue-100 rounded-lg text-left text-sm text-blue-700 transition shadow-sm hover:shadow-md"
            >
              {question}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}

export default ChatUI;
