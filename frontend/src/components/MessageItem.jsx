import React, { useState, useEffect } from 'react';
import ReactMarkdown from 'react-markdown';
import { Volume2, VolumeX, ShieldAlert, Award, FileText, User, Sparkles } from 'lucide-react';
import { speak, stopSpeaking } from '../utils/voice';

export default function MessageItem({ message, language }) {
  const [isSpeaking, setIsSpeaking] = useState(false);
  const { role, content, domain, doc_name, recommendation } = message;

  // Attempt to parse structured recommendation metadata (specialists & breakthrough summaries)
  let parsedRec = null;
  if (recommendation) {
    try {
      parsedRec = typeof recommendation === 'string' ? JSON.parse(recommendation) : recommendation;
    } catch (e) {
      console.error('Failed to parse message recommendations object:', e);
    }
  }

  // Theme styling configurations based on query intent classification
  const domainColors = {
    medical: 'border-cyan-500/30 text-cyan-400 bg-cyan-950/20',
    programming: 'border-emerald-500/30 text-emerald-400 bg-emerald-950/20',
    education: 'border-amber-500/30 text-amber-400 bg-amber-950/20',
    general: 'border-purple-500/30 text-purple-400 bg-purple-950/20'
  };

  const domainLabels = {
    medical: 'Clinical AI',
    programming: 'Programming',
    education: 'Education',
    general: 'MedGPT Assistant'
  };

  const toggleSpeech = () => {
    if (isSpeaking) {
      stopSpeaking();
      setIsSpeaking(false);
    } else {
      setIsSpeaking(true);
      speak(content, language);
    }
  };

  // Halt active speech synthesis if the message object gets swapped or unmounted
  useEffect(() => {
    return () => {
      stopSpeaking();
    };
  }, []);

  const isUser = role === 'user';

  return (
    <div className={`flex flex-col max-w-3xl w-full ${isUser ? 'self-end items-end' : 'self-start items-start'} mb-6 animate-fade-in`}>
      {/* Sender Header Nameplates */}
      <div className="flex items-center gap-2 mb-1.5 px-1">
        {isUser ? (
          <>
            <span className="text-xs text-gray-500 font-semibold">You</span>
            <div className="w-5 h-5 rounded-full bg-white/10 flex items-center justify-center">
              <User className="w-3 h-3 text-gray-400" />
            </div>
          </>
        ) : (
          <>
            <div className="w-5 h-5 rounded-full bg-purple-500/10 flex items-center justify-center border border-purple-500/30">
              <Sparkles className="w-3 h-3 text-purple-400" />
            </div>
            <span className="text-xs text-gray-400 font-semibold">{domainLabels[domain] || 'Assistant'}</span>
            {domain && (
              <span className={`text-[9px] px-1.5 py-0.5 border rounded-full font-bold uppercase ${domainColors[domain]}`}>
                {domain}
              </span>
            )}
          </>
        )}
      </div>

      {/* Bubble Containers */}
      <div className="flex items-start gap-2 max-w-full group">
        {!isUser && (
          <button
            onClick={toggleSpeech}
            className={`p-2 rounded-lg border border-white/5 bg-white/2 hover:bg-white/10 hover:text-white transition-all shrink-0 mt-1.5 cursor-pointer ${
              isSpeaking ? 'text-purple-400 border-purple-500/30 bg-purple-950/20' : 'text-gray-400'
            }`}
            title={isSpeaking ? 'Stop readback' : 'Read response aloud'}
          >
            {isSpeaking ? <VolumeX className="w-4 h-4" /> : <Volume2 className="w-4 h-4" />}
          </button>
        )}

        <div className={`px-4 py-3 rounded-2xl text-sm leading-relaxed overflow-x-auto ${
          isUser
            ? 'bg-purple-600 text-white rounded-tr-sm shadow-lg shadow-purple-600/10'
            : 'bg-[#181a24] border border-white/5 text-gray-200 rounded-tl-sm'
        }`}>
          {/* Document attachment label if the query was contextualized with a file */}
          {doc_name && (
            <div className="mb-2 flex items-center gap-1.5 text-xs text-purple-300 font-semibold bg-purple-950/45 px-2.5 py-1 rounded-lg border border-purple-500/25 w-max">
              <FileText className="w-3.5 h-3.5" />
              <span>Context Document: {doc_name}</span>
            </div>
          )}

          {/* Render Assistant Text / Code Snippets */}
          <div className="prose prose-invert max-w-none prose-sm prose-p:my-1 prose-pre:my-1 prose-ul:my-1 prose-li:my-0.5">
            <ReactMarkdown>{content}</ReactMarkdown>
          </div>
        </div>
      </div>

      {/* Clinical Specialist & Historical Breakthrough Card */}
      {parsedRec && (
        <div className="mt-3 ml-12 p-4 glass-card border-cyan-500/15 border rounded-xl max-w-xl self-start w-full">
          <div className="flex items-center gap-2 mb-3 border-b border-white/5 pb-2">
            <ShieldAlert className="w-4.5 h-4.5 text-cyan-400" />
            <span className="text-xs font-bold tracking-wide text-cyan-400 uppercase">Clinical Referral Directory</span>
          </div>

          {/* Specialist tags list */}
          {parsedRec.suggested_specialists && parsedRec.suggested_specialists.length > 0 && (
            <div className="space-y-1.5 mb-3">
              <div className="text-[10px] font-bold text-gray-400 uppercase tracking-wider">Suggested Specialists</div>
              <div className="flex flex-wrap gap-1.5">
                {parsedRec.suggested_specialists.map((spec, i) => (
                  <span key={i} className="text-xs px-2.5 py-1 bg-cyan-950/30 text-cyan-300 border border-cyan-500/20 rounded-lg font-medium">
                    {spec}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Science breakthroughs and history */}
          {parsedRec.historical_context && parsedRec.historical_context.length > 0 && (
            <div className="space-y-1.5">
              <div className="text-[10px] font-bold text-gray-400 uppercase tracking-wider flex items-center gap-1">
                <Award className="w-3 h-3 text-amber-400" />
                <span>Historical Context & Science</span>
              </div>
              <div className="space-y-2">
                {parsedRec.historical_context.map((hist, i) => (
                  <div key={i} className="text-xs text-gray-300 bg-white/2 p-2.5 rounded-lg border border-white/5">
                    <ReactMarkdown>{hist}</ReactMarkdown>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
