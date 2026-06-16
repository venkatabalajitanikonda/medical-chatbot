import React, { useState, useEffect } from 'react';
import { useAuth } from './context/AuthContext';
import { api } from './utils/api';
import Sidebar from './components/Sidebar';
import ChatContainer from './components/ChatContainer';
import PrescriptionCreator from './components/PrescriptionCreator';
import Login from './components/Login';
import AdminDashboard from './components/AdminDashboard';
import { Loader2 } from 'lucide-react';

export default function App() {
  const { user, loading: authLoading } = useAuth();
  
  const [sessions, setSessions] = useState([]);
  const [activeSessionId, setActiveSessionId] = useState(null);
  const [activeSession, setActiveSession] = useState(null);
  
  const [prescriptions, setPrescriptions] = useState([]);
  const [selectedPrescription, setSelectedPrescription] = useState(null);
  
  const [loadingSessions, setLoadingSessions] = useState(false);
  const [loadingSession, setLoadingSession] = useState(false);
  const [sendingMessage, setSendingMessage] = useState(false);
  const [uploadingDoc, setUploadingDoc] = useState(false);
  const [showAdmin, setShowAdmin] = useState(false);

  // Load user sessions list when user logs in or switches
  const loadSessions = async (selectDefault = false) => {
    if (!user) return;
    setLoadingSessions(true);
    try {
      const data = await api.getSessions();
      setSessions(data);
      if (selectDefault && data.length > 0) {
        handleSelectSession(data[0].id);
      }
    } catch (err) {
      console.error('Failed to load sessions:', err);
    } finally {
      setLoadingSessions(false);
    }
  };

  // Load prescriptions list when user logs in
  const loadPrescriptions = async () => {
    if (!user) return;
    try {
      const data = await api.getPrescriptions();
      setPrescriptions(data);
    } catch (err) {
      console.error('Failed to load prescriptions:', err);
    }
  };

  useEffect(() => {
    if (user) {
      loadSessions(true);
      loadPrescriptions();
    } else {
      // Clear state when user logs out
      setSessions([]);
      setPrescriptions([]);
      setSelectedPrescription(null);
      setActiveSessionId(null);
      setActiveSession(null);
      setShowAdmin(false);
    }
  }, [user]);

  const handleSelectSession = async (sessionId) => {
    setActiveSessionId(sessionId);
    setLoadingSession(true);
    setShowAdmin(false);
    try {
      const details = await api.getSessionDetails(sessionId);
      setActiveSession(details);
    } catch (err) {
      console.error('Failed to load session details:', err);
    } finally {
      setLoadingSession(false);
    }
  };

  const handleCreateSession = async () => {
    try {
      const newSess = await api.createSession();
      // Reload sessions list
      const data = await api.getSessions();
      setSessions(data);
      // Auto-select the newly created session
      handleSelectSession(newSess.id);
    } catch (err) {
      console.error('Failed to create session:', err);
    }
  };

  const handleDeleteSession = async (sessionId) => {
    try {
      await api.deleteSession(sessionId);
      
      const remaining = sessions.filter(s => s.id !== sessionId);
      setSessions(remaining);
      
      // If the currently open session was deleted, open the next available one
      if (activeSessionId === sessionId) {
        if (remaining.length > 0) {
          handleSelectSession(remaining[0].id);
        } else {
          setActiveSessionId(null);
          setActiveSession(null);
        }
      }
    } catch (err) {
      console.error('Failed to delete session:', err);
    }
  };

  const handleSelectPrescription = (rx) => {
    setSelectedPrescription(rx);
    setShowAdmin(false);
  };

  const handleDeletePrescription = async (rxId) => {
    if (!window.confirm("Are you sure you want to delete this prescription from history?")) {
      return;
    }
    try {
      await api.deletePrescription(rxId);
      setPrescriptions(prev => prev.filter(r => r.id !== rxId));
      if (selectedPrescription?.id === rxId) {
        setSelectedPrescription(null);
      }
    } catch (err) {
      console.error('Failed to delete prescription:', err);
    }
  };

  const handleSendMessage = async (content) => {
    if (!activeSessionId) return;
    setSendingMessage(true);
    
    // Add optimistic user message locally to prevent input delay lag
    const tempUserMsg = {
      id: Date.now(),
      session_id: activeSessionId,
      role: 'user',
      content: content,
      domain: 'general',
      created_at: new Date().toISOString()
    };
    
    setActiveSession((prev) => prev ? {
      ...prev,
      messages: [...prev.messages, tempUserMsg]
    } : null);

    try {
      const response = await api.sendMessage(activeSessionId, content);
      
      // Replace optimistic message and append assistant response
      setActiveSession((prev) => {
        if (!prev) return null;
        const baseMsgs = prev.messages.filter(m => m.id !== tempUserMsg.id);
        
        const serverUserMsg = {
          id: response.id - 1,
          session_id: activeSessionId,
          role: 'user',
          content: content,
          domain: response.domain,
          created_at: new Date().toISOString()
        };
        
        return {
          ...prev,
          messages: [...baseMsgs, serverUserMsg, response]
        };
      });
      
      // Refresh session titles in sidebar
      loadSessions(false);
    } catch (err) {
      console.error('Failed to send message:', err);
      // Revert optimistic user bubble on error
      setActiveSession((prev) => prev ? {
        ...prev,
        messages: prev.messages.filter(m => m.id !== tempUserMsg.id)
      } : null);
      alert('Failed to obtain AI response: ' + err.message);
    } finally {
      setSendingMessage(false);
    }
  };

  const handleUploadDoc = async (file) => {
    if (!activeSessionId) return;
    setUploadingDoc(true);
    try {
      await api.uploadDoc(activeSessionId, file);
      
      // Inject document feedback message to confirm parser ingestion
      const systemMessage = {
        id: Date.now(),
        session_id: activeSessionId,
        role: 'assistant',
        content: `📄 **Document Ingested Successfully!**\n\nI have parsed and vector-indexed **${file.name}**.\n\nYou can now query the document directly. I will pull the most relevant context blocks from the file to answer your questions.`,
        domain: 'general',
        doc_name: file.name,
        created_at: new Date().toISOString()
      };
      
      setActiveSession((prev) => prev ? {
        ...prev,
        messages: [...prev.messages, systemMessage]
      } : null);
      
    } catch (err) {
      alert('Failed to upload document: ' + err.message);
    } finally {
      setUploadingDoc(false);
    }
  };

  if (authLoading) {
    return (
      <div className="min-h-screen w-screen flex flex-col items-center justify-center bg-[#0c0d12]">
        <Loader2 className="w-10 h-10 text-purple-500 animate-spin" />
        <span className="text-gray-400 text-sm mt-3 font-semibold">Initializing MedGPT Handshake...</span>
      </div>
    );
  }

  if (!user) {
    return <Login />;
  }

  return (
    <div className="flex-1 flex h-screen w-screen overflow-hidden">
      <Sidebar
        sessions={sessions}
        activeSessionId={activeSessionId}
        onSelectSession={handleSelectSession}
        onCreateSession={handleCreateSession}
        onDeleteSession={handleDeleteSession}
        showAdmin={showAdmin}
        setShowAdmin={setShowAdmin}
        prescriptions={prescriptions}
        onSelectPrescription={handleSelectPrescription}
        onDeletePrescription={handleDeletePrescription}
      />
      
      {showAdmin ? (
        <AdminDashboard onClose={() => setShowAdmin(false)} />
      ) : (
        <div className="flex-1 flex h-full overflow-hidden">
          {/* Chat Workspace (Left 50%) */}
          <div className="w-1/2 h-full flex flex-col">
            <ChatContainer
              session={activeSession}
              onSendMessage={handleSendMessage}
              onUploadDoc={handleUploadDoc}
              loadingSession={loadingSession}
              sendingMessage={sendingMessage}
              uploadingDoc={uploadingDoc}
            />
          </div>
          
          {/* Interactive Prescription Pad (Right 50%) */}
          <div className="w-1/2 h-full flex flex-col">
            <PrescriptionCreator 
              initialData={selectedPrescription}
              onSaved={loadPrescriptions}
            />
          </div>
        </div>
      )}
    </div>
  );
}
