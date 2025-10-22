export const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const SUPPORTED_LANGUAGES = [
  'en', 'hi', 'bn', 'te', 'ta', 'mr', 'gu', 'kn', 'ml', 'pa'
];

export const LANGUAGE_NAMES = {
  en: 'English',
  hi: 'Hindi (हिंदी)',
  bn: 'Bengali (বাংলা)',
  te: 'Telugu (తెలుగు)',
  ta: 'Tamil (தமிழ்)',
  mr: 'Marathi (मराठी)',
  gu: 'Gujarati (ગુજરાતી)',
  kn: 'Kannada (ಕನ್ನಡ)',
  ml: 'Malayalam (മലയാളം)',
  pa: 'Punjabi (ਪੰਜਾਬੀ)',
};

export const SCHEME_CATEGORIES = [
  'General',
  'Agriculture',
  'Education',
  'Health',
  'Social Welfare',
  'Women & Child',
  'Employment',
  'Housing',
];

export const DEFAULT_LANGUAGE = 'en';

export const MAX_QUERY_LENGTH = 1000;
export const MIN_QUERY_LENGTH = 3;

export default {
  API_BASE_URL,
  SUPPORTED_LANGUAGES,
  LANGUAGE_NAMES,
  SCHEME_CATEGORIES,
  DEFAULT_LANGUAGE,
  MAX_QUERY_LENGTH,
  MIN_QUERY_LENGTH,
};
