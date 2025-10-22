export const formatDate = (dateString) => {
  const date = new Date(dateString);
  return date.toLocaleDateString('en-IN', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  });
};

export const formatTime = (dateString) => {
  const date = new Date(dateString);
  return date.toLocaleTimeString('en-IN', {
    hour: '2-digit',
    minute: '2-digit',
  });
};

export const truncateText = (text, maxLength = 100) => {
  if (text.length <= maxLength) return text;
  return text.substring(0, maxLength) + '...';
};

export const getLanguageFlag = (langCode) => {
  const flags = {
    en: '🇬🇧',
    hi: '🇮🇳',
    bn: '🇮🇳',
    te: '🇮🇳',
    ta: '🇮🇳',
    mr: '🇮🇳',
    gu: '🇮🇳',
    kn: '🇮🇳',
    ml: '🇮🇳',
    pa: '🇮🇳',
  };
  return flags[langCode] || '🌐';
};

export const validateQuery = (query) => {
  if (!query || query.trim().length < 3) {
    return 'Query is too short. Please enter at least 3 characters.';
  }
  if (query.length > 1000) {
    return 'Query is too long. Maximum 1000 characters allowed.';
  }
  return null;
};

export const copyToClipboard = async (text) => {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch (err) {
    console.error('Failed to copy:', err);
    return false;
  }
};

export default {
  formatDate,
  formatTime,
  truncateText,
  getLanguageFlag,
  validateQuery,
  copyToClipboard,
};
