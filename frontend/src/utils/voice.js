// Web Speech API Helpers for Multilingual Speech-To-Text (STT) and Text-To-Speech (TTS)

// Check if Speech Recognition is supported by the user's browser
export const isSpeechRecognitionSupported = () => {
  return !!(window.SpeechRecognition || window.webkitSpeechRecognition);
};

// Create and configure a SpeechRecognition instance for the chosen language
export const createSpeechRecognition = (langCode = 'en-US') => {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) return null;

  const recognition = new SpeechRecognition();
  recognition.continuous = false;
  recognition.interimResults = false;
  recognition.lang = langCode;

  return recognition;
};

// Speak a string using Web Speech Synthesis, clean markdown for normal speech
export const speak = (text, langCode = 'en-US') => {
  if (!window.speechSynthesis) {
    console.warn('Speech synthesis is not supported in this browser.');
    return;
  }

  // Cancel any active speak queues
  window.speechSynthesis.cancel();

  // Strip Markdown tags, code snippets, and emojis to prevent awkward spelling
  const cleanText = text
    .replace(/```[\s\S]*?```/g, '') // Remove code blocks
    .replace(/`[^`]+`/g, '')        // Remove inline code
    .replace(/[#*`_~\[\]()\-+]/g, ' ') // Remove markdown formatting
    .replace(/\s+/g, ' ')             // Squash spacing
    .trim();

  if (!cleanText) return;

  const utterance = new SpeechSynthesisUtterance(cleanText);
  utterance.lang = langCode;

  // Select a voice that matches the language code
  const voices = window.speechSynthesis.getVoices();
  const matchingVoice = voices.find(v => v.lang.toLowerCase().startsWith(langCode.substring(0, 2).toLowerCase()));
  if (matchingVoice) {
    utterance.voice = matchingVoice;
  }

  utterance.rate = 1.0;  // Normal speed
  utterance.pitch = 1.0; // Normal pitch

  window.speechSynthesis.speak(utterance);
};

// Stop any currently playing speech synthesis audio immediately
export const stopSpeaking = () => {
  if (window.speechSynthesis) {
    window.speechSynthesis.cancel();
  }
};
