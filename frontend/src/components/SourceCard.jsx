import React from 'react';

function SourceCard({ source }) {
  return (
    <div className="bg-gray-50 border border-gray-200 rounded-lg p-3 text-sm hover:shadow-md transition">
      <div className="flex justify-between items-start">
        <div className="flex-1">
          <h4 className="font-semibold text-gray-800 mb-1">{source.scheme}</h4>
          <div className="flex gap-2 flex-wrap mb-2">
            <span className="inline-block px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded">
              {source.category}
            </span>
            <span className="inline-block px-2 py-1 bg-green-100 text-green-800 text-xs rounded">
              {source.state}
            </span>
          </div>
          {source.url && (
            <a
              href={source.url}
              target="_blank"
              rel="noopener noreferrer"
              className="text-xs text-blue-600 hover:underline inline-flex items-center gap-1"
            >
              View Official Source →
            </a>
          )}
        </div>
        <div className="ml-3">
          <span className="inline-block px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded font-medium">
            {(source.relevance_score * 100).toFixed(0)}% match
          </span>
        </div>
      </div>
    </div>
  );
}

export default SourceCard;
