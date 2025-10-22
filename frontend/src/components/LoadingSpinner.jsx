import React from 'react';

function LoadingSpinner() {
  return (
    <div className="flex items-center gap-2">
      <div className="spinner border-4 border-gray-200 border-t-blue-600 rounded-full w-6 h-6 animate-spin"></div>
      <span className="text-sm text-gray-600">Thinking...</span>
    </div>
  );
}

export default LoadingSpinner;
