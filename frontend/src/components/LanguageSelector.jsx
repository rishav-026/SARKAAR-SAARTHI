import React from 'react';
import { LANGUAGE_NAMES } from '../utils/constants';

const LANGUAGES = [
  { code: 'en', name: 'English', native: 'English' },
  { code: 'hi', name: 'Hindi', native: 'हिंदी' },
  { code: 'bn', name: 'Bengali', native: 'বাংলা' },
  { code: 'te', name: 'Telugu', native: 'తెలుగు' },
  { code: 'ta', name: 'Tamil', native: 'தமிழ்' },
  { code: 'mr', name: 'Marathi', native: 'मराठी' },
  { code: 'gu', name: 'Gujarati', native: 'ગુજરાતી' },
  { code: 'kn', name: 'Kannada', native: 'ಕನ್ನಡ' },
  { code: 'ml', name: 'Malayalam', native: 'മലയാളം' },
  { code: 'pa', name: 'Punjabi', native: 'ਪੰਜਾਬੀ' },
];

function LanguageSelector({ value, onChange }) {
  return (
    <div className="flex items-center gap-2">
      <label htmlFor="language-select" className="text-sm font-medium text-white">
        Language:
      </label>
      <select
        id="language-select"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="px-3 py-2 border border-white/30 bg-white/20 text-white rounded-lg focus:outline-none focus:ring-2 focus:ring-white/50 backdrop-blur-sm"
      >
        {LANGUAGES.map((lang) => (
          <option key={lang.code} value={lang.code} className="text-gray-900">
            {lang.native}
          </option>
        ))}
      </select>
    </div>
  );
}

export default LanguageSelector;
