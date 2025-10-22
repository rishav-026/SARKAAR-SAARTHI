import React from 'react';
import SourceCard from './SourceCard';
import ReactMarkdown from 'react-markdown';
import { formatTime } from '../utils/helpers';

function MessageList({ messages, onFollowupClick }) {
  return (
    <div className="space-y-4">
      {messages.map((message, index) => (
        <Message key={index} message={message} onFollowupClick={onFollowupClick} />
      ))}
    </div>
  );
}

function Message({ message, onFollowupClick }) {
  const isUser = message.role === 'user';

  return (
    <div className={`message ${isUser ? 'user' : 'assistant'} animate-fade-in`}>
      <div className="flex gap-3 items-start">
        {/* Avatar */}
        <div className="flex-shrink-0">
          {isUser ? (
            <div className="w-8 h-8 rounded-full bg-blue-500 flex items-center justify-center text-white font-semibold text-sm">
              U
            </div>
          ) : (
            <div className="w-8 h-8 rounded-full bg-green-500 flex items-center justify-center text-white text-lg">
              🤖
            </div>
          )}
        </div>

        {/* Message Content */}
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1">
            <span className="text-xs font-medium text-gray-700">
              {isUser ? 'You' : 'Sarkaar Saathi'}
            </span>
            <span className="text-xs text-gray-500">
              {formatTime(message.timestamp)}
            </span>
          </div>

          <div
            className={`message-bubble p-3 rounded-lg ${
              message.isError
                ? 'bg-red-50 border border-red-200 text-red-800'
                : isUser
                ? 'bg-blue-500 text-white'
                : 'bg-white border border-gray-200 text-gray-800'
            }`}
          >
            <ReactMarkdown className="prose prose-sm max-w-none">
              {message.content}
            </ReactMarkdown>

            {message.confidence !== undefined && !isUser && (
              <div className="mt-2 pt-2 border-t border-gray-200 text-xs text-gray-600">
                Confidence: {(message.confidence * 100).toFixed(0)}%
              </div>
            )}
          </div>

          {/* Sources */}
          {message.sources && message.sources.length > 0 && (
            <div className="mt-3 space-y-2">
              <p className="text-xs font-semibold text-gray-600">Sources:</p>
              {message.sources.map((source, idx) => (
                <SourceCard key={idx} source={source} />
              ))}
            </div>
          )}

          {/* Follow-up questions */}
          {message.followups && message.followups.length > 0 && (
            <div className="mt-3">
              <p className="text-xs font-semibold text-gray-600 mb-2">
                You might also want to ask:
              </p>
              <div className="space-y-1">
                {message.followups.map((followup, idx) => (
                  <button
                    key={idx}
                    onClick={() => onFollowupClick && onFollowupClick(followup)}
                    className="block w-full text-left text-xs text-blue-600 hover:text-blue-800 hover:bg-blue-50 p-2 rounded transition"
                  >
                    💡 {followup}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default MessageList;
