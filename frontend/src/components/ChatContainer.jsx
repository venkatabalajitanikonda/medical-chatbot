import React, { useState, useRef, useEffect } from 'react';
import { createSpeechRecognition, isSpeechRecognitionSupported } from '../utils/voice';
import MessageItem from './MessageItem';
import { Send, Mic, Paperclip, Loader2, Sparkles, Languages, FileText } from 'lucide-react';

export default function ChatContainer({
  session,
  onSendMessage,
  onUploadDoc,
  loadingSession,
  sendingMessage,
  uploadingDoc
}) {
  const [input, setInput] = useState('');
  const [langCode, setLangCode] = useState('en-US');
  const [isRecording, setIsRecording] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  
  const fileInputRef = useRef(null);
  const messagesEndRef = useRef(null);
  const recognitionRef = useRef(null);

  // Auto-scroll messages container when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [session?.messages, sendingMessage]);

  const handleSend = (e) => {
    e.preventDefault();
    if (!input.trim() && !selectedFile) return;
    
    // If a file is pending upload, send it first
    if (selectedFile) {
      onUploadDoc(selectedFile);
      setSelectedFile(null);
    }
    
    if (input.trim()) {
      onSendMessage(input.trim());
      setInput('');
    }
  };

  const handleSuggestionClick = (query) => {
    setInput(query);
  };

  const startSpeechRecognition = () => {
    if (!isSpeechRecognitionSupported()) {
      alert('Speech recognition is not supported in this browser.');
      return;
    }

    if (isRecording) {
      recognitionRef.current?.stop();
      setIsRecording(false);
      return;
    }

    const rec = createSpeechRecognition(langCode);
    if (!rec) return;

    recognitionRef.current = rec;
    setIsRecording(true);

    rec.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      setInput((prev) => (prev ? `${prev} ${transcript}` : transcript));
    };

    rec.onerror = (err) => {
      console.error('Speech recognition error:', err);
      setIsRecording(false);
    };

    rec.onend = () => {
      setIsRecording(false);
    };

    rec.start();
  };

  const handleFileChange = (e) => {
    const file = e.target.files ? e.target.files[0] : null;
    if (file) {
      setSelectedFile(file);
    }
  };

  const handleAttachClick = () => {
    fileInputRef.current?.click();
  };

  if (loadingSession) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center bg-[#0c0d12]">
        <Loader2 className="w-8 h-8 text-purple-500 animate-spin" />
        <span className="text-gray-400 text-sm mt-3">Syncing session history...</span>
      </div>
    );
  }

  const messages = session?.messages || [];
  const hasMessages = messages.length > 0;

  // Prompts for zero-state onboarding
  const suggestions = [
    {
      title: "🩺 Clinical Checkup",
      query: "I have severe headache and fever",
      desc: "Local symptom extraction & medications search"
    },
    {
      title: "💻 Quicksort Algorithm",
      query: "Write a quicksort function in python 3 lines",
      desc: "Coding reference query in triple line format"
    },
    {
      title: "🔬 Chemistry Education",
      query: "Explain the structure of an atom in 2 sentences",
      desc: "Science concepts within double line constraints"
    },
    {
      title: "🌐 HTML Boilerplate",
      query: "Write a simple html template in single line",
      desc: "Standard markup in concise single line formatting"
    }
  ];

  return (
    <div className="flex-1 flex flex-col h-full bg-[#0c0d12] overflow-hidden relative">
      {/* Top Session Bar */}
      <div className="p-4 border-b border-white/5 flex items-center justify-between bg-[#0e0f14]/80 backdrop-blur-md relative z-10">
        <div>
          <h2 className="text-sm font-semibold text-white truncate max-w-md">
            {session ? session.title : 'No Conversation Selected'}
          </h2>
          <p className="text-[10px] text-gray-500">
            {session ? `Session ID: ${session.id.substring(0, 8)}...` : 'Select a session from the sidebar to start'}
          </p>
        </div>
        
        {/* Language selector for Voice STT/TTS */}
        <div className="flex items-center gap-1.5 bg-[#171923] border border-white/5 px-2.5 py-1.5 rounded-lg">
          <Languages className="w-3.5 h-3.5 text-gray-400" />
          <select
            value={langCode}
            onChange={(e) => setLangCode(e.target.value)}
            className="bg-transparent text-xs text-gray-300 font-semibold focus:outline-none border-none cursor-pointer"
          >
            <option value="en-US" className="bg-[#171923] text-white">English (US)</option>
            <option value="hi-IN" className="bg-[#171923] text-white">Hindi (India)</option>
            <option value="te-IN" className="bg-[#171923] text-white">Telugu (India)</option>
          </select>
        </div>
      </div>

      {/* Messages / Welcome onboarding */}
      <div className="flex-1 overflow-y-auto p-6 flex flex-col">
        {!hasMessages ? (
          <div className="flex-1 flex flex-col items-center justify-center max-w-2xl mx-auto text-center space-y-8 my-auto">
            <div className="w-16 h-16 bg-purple-500/10 rounded-2xl flex items-center justify-center border border-purple-500/20 shadow-xl shadow-purple-500/5 animate-pulse">
              <Sparkles className="w-8 h-8 text-purple-400" />
            </div>

            <div className="space-y-3">
              <h1 className="text-3xl font-extrabold font-heading text-white tracking-tight leading-none">
                Welcome to <span className="bg-gradient-to-r from-purple-400 to-indigo-400 bg-clip-text text-transparent">MedGPT AI</span>
              </h1>
              <p className="text-sm text-gray-400 leading-relaxed max-w-lg mx-auto">
                A highly optimized, multi-domain chat assistant specializing in clinical diagnostics, RAG search, and coding resolutions.
              </p>
            </div>

            {/* Suggestions Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 w-full pt-4">
              {suggestions.map((sug, i) => (
                <button
                  key={i}
                  onClick={() => handleSuggestionClick(sug.query)}
                  className="p-4 glass-card hover:bg-white/5 border border-white/5 hover:border-white/10 rounded-xl text-left transition-all active:scale-[0.98] cursor-pointer"
                >
                  <div className="text-xs font-bold text-white mb-1">{sug.title}</div>
                  <div className="text-xs text-gray-400 line-clamp-1 italic">"{sug.query}"</div>
                  <div className="text-[10px] text-gray-500 mt-2 font-medium">{sug.desc}</div>
                </button>
              ))}
            </div>
          </div>
        ) : (
          <div className="w-full max-w-3xl mx-auto flex flex-col pb-4">
            {messages.map((msg) => (
              <MessageItem key={msg.id} message={msg} language={langCode} />
            ))}
            
            {/* Thinking Skeleton Indicator */}
            {sendingMessage && (
              <div className="flex flex-col items-start mb-6 animate-pulse">
                <div className="flex items-center gap-2 mb-1.5 px-1">
                  <div className="w-5 h-5 rounded-full bg-purple-500/10 flex items-center justify-center border border-purple-500/30">
                    <Sparkles className="w-3 h-3 text-purple-400" />
                  </div>
                  <span className="text-xs text-gray-400 font-semibold">MedGPT is reasoning...</span>
                </div>
                <div className="ml-1 px-4 py-3 bg-[#181a24] border border-white/5 rounded-2xl rounded-tl-sm text-sm text-gray-400 flex items-center gap-2">
                  <Loader2 className="w-4 h-4 animate-spin text-purple-500" />
                  <span>Synthesizing medical advice and RAG contexts...</span>
                </div>
              </div>
            )}
            
            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      {/* Attachment staging banner */}
      {selectedFile && (
        <div className="px-6 py-2 bg-purple-950/20 border-t border-purple-500/20 flex items-center justify-between text-xs text-purple-300">
          <div className="flex items-center gap-1.5">
            <FileText className="w-4 h-4 text-purple-400" />
            <span>Ready to ingest: <strong>{selectedFile.name}</strong> ({(selectedFile.size/1024).toFixed(0)} KB)</span>
          </div>
          <button
            onClick={() => setSelectedFile(null)}
            className="text-gray-400 hover:text-white cursor-pointer"
          >
            Cancel
          </button>
        </div>
      )}

      {/* Input / Control Bar */}
      <div className="p-4 border-t border-white/5 bg-[#0e0f14]/90 backdrop-blur-md relative z-10 shrink-0">
        <form onSubmit={handleSend} className="max-w-3xl mx-auto flex items-center gap-2 relative">
          <input
            type="file"
            ref={fileInputRef}
            onChange={handleFileChange}
            className="hidden"
            accept=".pdf,.docx,.doc,.txt,.md,.json,.csv"
          />
          
          <button
            type="button"
            onClick={handleAttachClick}
            disabled={!session || uploadingDoc || sendingMessage}
            className="p-3 bg-[#171923] hover:bg-[#202330] disabled:opacity-40 text-gray-400 hover:text-white rounded-xl border border-white/5 transition-all cursor-pointer flex items-center justify-center shrink-0"
            title="Ingest document (PDF, Word, TXT) for session context"
          >
            {uploadingDoc ? (
              <Loader2 className="w-4 h-4 animate-spin text-purple-400" />
            ) : (
              <Paperclip className="w-4 h-4" />
            )}
          </button>

          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={!session || sendingMessage}
            placeholder={
              session 
                ? "Describe clinical symptoms, ask educational questions, or request code..."
                : "Select or create a conversation to begin chatting..."
            }
            className="flex-1 py-3 px-4 glass-input rounded-xl text-sm text-white focus:outline-none placeholder-gray-500 disabled:opacity-40"
          />

          <button
            type="button"
            onClick={startSpeechRecognition}
            disabled={!session || sendingMessage}
            className={`p-3 rounded-xl border transition-all shrink-0 cursor-pointer flex items-center justify-center ${
              isRecording
                ? 'bg-red-600 border-red-500 text-white recording-pulse'
                : 'bg-[#171923] hover:bg-[#202330] text-gray-400 hover:text-white border-white/5'
            }`}
            title="Start voice transcription input"
          >
            <Mic className="w-4 h-4" />
          </button>

          <button
            type="submit"
            disabled={!session || sendingMessage || (!input.trim() && !selectedFile)}
            className="p-3 bg-purple-600 hover:bg-purple-500 disabled:opacity-40 text-white rounded-xl shadow-lg shadow-purple-600/15 active:scale-[0.98] transition-all cursor-pointer flex items-center justify-center shrink-0"
          >
            <Send className="w-4 h-4" />
          </button>
        </form>
        
        {/* Safety disclaimers note */}
        <div className="text-center text-[10px] text-gray-600 mt-2 font-medium">
          MedGPT AI provides medical classifications and advice. In case of emergency (chest pain, stroke symptoms), immediately dial local emergency assistance.
        </div>
      </div>
    </div>
  );
}
