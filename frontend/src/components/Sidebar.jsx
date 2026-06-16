import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import { api } from '../utils/api';
import { MessageSquare, Plus, Trash2, LogOut, Settings, ShieldAlert, X, Shield, FileText, ClipboardList } from 'lucide-react';

export default function Sidebar({
  sessions,
  activeSessionId,
  onSelectSession,
  onCreateSession,
  onDeleteSession,
  showAdmin,
  setShowAdmin,
  prescriptions = [],
  onSelectPrescription = () => {},
  onDeletePrescription = () => {}
}) {
  const { user, logout, updateProfile } = useAuth();
  const [showSettingsModal, setShowSettingsModal] = useState(false);
  const [newName, setNewName] = useState(user?.full_name || '');
  const [newPassword, setNewPassword] = useState('');
  const [newLicenseNumber, setNewLicenseNumber] = useState(user?.license_number || '');
  const [newClinicName, setNewClinicName] = useState(user?.clinic_name || '');
  const [newSignatureText, setNewSignatureText] = useState(user?.signature_text || '');
  
  const [updateError, setUpdateError] = useState('');
  const [updateSuccess, setUpdateSuccess] = useState(false);
  const [updating, setUpdating] = useState(false);

  // Tab state: 'chats' or 'prescriptions'
  const [activeTab, setActiveTab] = useState('chats');
  const [llmConnected, setLlmConnected] = useState(false);

  useEffect(() => {
    const checkLlm = () => {
      api.checkStatus()
        .then(res => setLlmConnected(res.llm_connected))
        .catch(() => setLlmConnected(false));
    };
    checkLlm();
    const interval = setInterval(checkLlm, 4000);
    return () => clearInterval(interval);
  }, []);

  const handleUpdateProfile = async (e) => {
    e.preventDefault();
    setUpdateError('');
    setUpdateSuccess(false);
    setUpdating(true);
    try {
      await updateProfile(
        newName,
        newPassword || null,
        newLicenseNumber || null,
        newClinicName || null,
        newSignatureText || null
      );
      setUpdateSuccess(true);
      setNewPassword('');
    } catch (err) {
      setUpdateError(err.message || 'Failed to update profile');
    } finally {
      setUpdating(false);
    }
  };

  const openSettings = () => {
    setNewName(user?.full_name || '');
    setNewPassword('');
    setNewLicenseNumber(user?.license_number || '');
    setNewClinicName(user?.clinic_name || '');
    setNewSignatureText(user?.signature_text || '');
    setShowSettingsModal(true);
  };

  return (
    <div className="w-80 bg-[#101117]/90 border-r border-white/5 flex flex-col h-full relative z-20 no-print">
      {/* Brand Header */}
      <div className="p-4 border-b border-white/5 flex items-center justify-between">
        <div className="flex items-center gap-2 flex-1">
          <Shield className="w-5 h-5 text-purple-400" />
          <span className="font-heading font-bold text-white text-lg tracking-tight">MedGPT CDSS</span>
          {llmConnected ? (
            <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse border border-emerald-400/30" title="CDSS Online (Gemini Connected)" />
          ) : (
            <span className="w-2 h-2 rounded-full bg-amber-500 border border-amber-400/30" title="CDSS Local Mode (No API Key)" />
          )}
        </div>
        
        {user?.role === 'admin' && (
          <button
            onClick={() => setShowAdmin(!showAdmin)}
            className={`p-1.5 rounded-lg border transition-all cursor-pointer flex items-center gap-1 text-xs font-semibold ${
              showAdmin
                ? 'bg-purple-600/15 border-purple-500/30 text-purple-400'
                : 'border-white/5 text-gray-400 hover:bg-white/5 hover:text-white'
            }`}
            title="Toggle Admin Telemetries"
          >
            <ShieldAlert className="w-4 h-4" />
            <span>Telemetry</span>
          </button>
        )}
      </div>

      {/* New Conversation Button */}
      <div className="p-4">
        <button
          onClick={onCreateSession}
          className="w-full py-2.5 px-4 bg-purple-600 hover:bg-purple-500 text-white rounded-xl text-sm font-semibold flex items-center justify-center gap-2 shadow-lg shadow-purple-600/15 active:scale-[0.98] transition-all cursor-pointer"
        >
          <Plus className="w-4 h-4" />
          <span>New Chat</span>
        </button>
      </div>

      {/* Navigation Tabs */}
      <div className="flex px-4 pb-3 border-b border-white/5 gap-2">
        <button
          onClick={() => {
            setShowAdmin(false);
            setActiveTab('chats');
          }}
          className={`flex-1 py-1.5 rounded-lg text-xs font-bold cursor-pointer transition-all flex items-center justify-center gap-1.5 ${
            activeTab === 'chats' && !showAdmin
              ? 'bg-purple-600/15 border border-purple-500/30 text-purple-400'
              : 'border border-white/5 text-gray-500 hover:text-gray-300'
          }`}
        >
          <MessageSquare className="w-3.5 h-3.5" />
          Chats
        </button>
        <button
          onClick={() => {
            setShowAdmin(false);
            setActiveTab('prescriptions');
          }}
          className={`flex-1 py-1.5 rounded-lg text-xs font-bold cursor-pointer transition-all flex items-center justify-center gap-1.5 ${
            activeTab === 'prescriptions' && !showAdmin
              ? 'bg-medical/15 border border-medical/30 text-medical'
              : 'border border-white/5 text-gray-500 hover:text-gray-300'
          }`}
        >
          <ClipboardList className="w-3.5 h-3.5" />
          Prescriptions
        </button>
      </div>

      {/* Conversation or Prescriptions List */}
      <div className="flex-1 overflow-y-auto px-3 py-3 space-y-1">
        {showAdmin ? (
          <div className="text-xs text-gray-500 p-4 text-center">
            Viewing Admin Telemetry Dashboard
          </div>
        ) : activeTab === 'chats' ? (
          <>
            <div className="text-[10px] font-bold tracking-wider text-gray-500 uppercase px-3 mb-2">
              Recent Conversations
            </div>
            
            {sessions.length === 0 ? (
              <div className="text-center text-xs text-gray-500 py-8 px-4">
                No conversations yet. Start one above!
              </div>
            ) : (
              sessions.map((session) => (
                <div
                  key={session.id}
                  onClick={() => {
                    setShowAdmin(false);
                    onSelectSession(session.id);
                  }}
                  className={`group flex items-center justify-between px-3 py-2.5 rounded-xl text-sm transition-all cursor-pointer border ${
                    activeSessionId === session.id && !showAdmin
                      ? 'bg-white/5 border-white/10 text-white font-medium'
                      : 'border-transparent text-gray-400 hover:bg-white/5 hover:text-gray-200'
                  }`}
                >
                  <div className="flex items-center gap-2.5 overflow-hidden flex-1">
                    <MessageSquare className="w-4 h-4 shrink-0 text-purple-400/80" />
                    <span className="truncate">{session.title}</span>
                  </div>
                  
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      onDeleteSession(session.id);
                    }}
                    className="opacity-0 group-hover:opacity-100 p-1 hover:bg-red-500/10 hover:text-red-400 rounded transition-all cursor-pointer"
                    title="Delete Conversation"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              ))
            )}
          </>
        ) : (
          <>
            <div className="text-[10px] font-bold tracking-wider text-gray-500 uppercase px-3 mb-2">
              Saved Prescriptions
            </div>
            
            {prescriptions.length === 0 ? (
              <div className="text-center text-xs text-gray-500 py-8 px-4">
                No saved prescriptions yet. Complete one on the Rx Pad!
              </div>
            ) : (
              prescriptions.map((rx) => (
                <div
                  key={rx.id}
                  onClick={() => onSelectPrescription(rx)}
                  className="group flex items-center justify-between px-3 py-2.5 rounded-xl text-sm transition-all cursor-pointer border border-transparent text-gray-400 hover:bg-white/5 hover:text-gray-200"
                >
                  <div className="flex items-center gap-2.5 overflow-hidden flex-1">
                    <FileText className="w-4 h-4 shrink-0 text-medical/80" />
                    <div className="overflow-hidden">
                      <div className="font-semibold text-gray-200 truncate">{rx.patient_name}</div>
                      <div className="text-xs text-gray-500 truncate">{rx.diagnosis}</div>
                    </div>
                  </div>
                  
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      onDeletePrescription(rx.id);
                    }}
                    className="opacity-0 group-hover:opacity-100 p-1 hover:bg-red-500/10 hover:text-red-400 rounded transition-all cursor-pointer ml-1.5"
                    title="Delete Prescription"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              ))
            )}
          </>
        )}
      </div>

      {/* User Section */}
      <div className="p-4 border-t border-white/5 bg-[#0a0b0f]/60 space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2.5 overflow-hidden">
            <div className="w-9 h-9 rounded-full bg-purple-500/10 border border-purple-500/20 flex items-center justify-center font-bold text-purple-400 text-sm shrink-0">
              {user?.full_name?.charAt(0).toUpperCase() || user?.email.charAt(0).toUpperCase()}
            </div>
            <div className="overflow-hidden">
              <div className="text-sm font-semibold text-white truncate">
                {user?.full_name || 'Medical Officer'}
              </div>
              <div className="text-xs text-gray-500 uppercase font-bold tracking-wider">
                {user?.license_number ? `LIC: ${user.license_number}` : 'LIC: Not Configured'}
              </div>
            </div>
          </div>
          
          <div className="flex items-center gap-0.5">
            <button
              onClick={openSettings}
              className="p-2 hover:bg-white/5 text-gray-400 hover:text-white rounded-lg transition-all cursor-pointer"
              title="Settings"
            >
              <Settings className="w-4.5 h-4.5" />
            </button>
            <button
              onClick={logout}
              className="p-2 hover:bg-red-500/10 text-gray-400 hover:text-red-400 rounded-lg transition-all cursor-pointer"
              title="Log Out"
            >
              <LogOut className="w-4.5 h-4.5" />
            </button>
          </div>
        </div>
      </div>

      {/* Settings Modal */}
      {showSettingsModal && (
        <div className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="w-full max-w-sm glass-panel rounded-2xl p-6 relative animate-fade-in">
            <button
              onClick={() => {
                setShowSettingsModal(false);
                setUpdateSuccess(false);
                setUpdateError('');
              }}
              className="absolute top-4 right-4 p-1 hover:bg-white/5 text-gray-400 hover:text-white rounded-lg transition-all cursor-pointer"
            >
              <X className="w-4.5 h-4.5" />
            </button>
            
            <h2 className="text-xl font-bold font-heading text-white mb-4">Clinician Settings</h2>
            
            <form onSubmit={handleUpdateProfile} className="space-y-4">
              {updateError && (
                <div className="p-2.5 bg-red-950/40 border border-red-500/30 text-red-400 text-xs rounded-lg">
                  {updateError}
                </div>
              )}
              {updateSuccess && (
                <div className="p-2.5 bg-green-950/40 border border-green-500/30 text-green-400 text-xs rounded-lg">
                  Clinician settings updated successfully!
                </div>
              )}
              
              <div className="space-y-1">
                <label className="text-xs font-semibold text-gray-400">Full Name</label>
                <input
                  type="text"
                  required
                  value={newName}
                  onChange={(e) => setNewName(e.target.value)}
                  className="w-full px-3 py-2 glass-input rounded-lg text-sm text-white focus:outline-none"
                />
              </div>

              <div className="space-y-1">
                <label className="text-xs font-semibold text-gray-400">Medical License Number</label>
                <input
                  type="text"
                  placeholder="e.g. LIC-123456"
                  value={newLicenseNumber}
                  onChange={(e) => setNewLicenseNumber(e.target.value)}
                  className="w-full px-3 py-2 glass-input rounded-lg text-sm text-white focus:outline-none"
                />
              </div>

              <div className="space-y-1">
                <label className="text-xs font-semibold text-gray-400">Clinic / Hospital Name</label>
                <input
                  type="text"
                  placeholder="e.g. Metro Health Hospital"
                  value={newClinicName}
                  onChange={(e) => setNewClinicName(e.target.value)}
                  className="w-full px-3 py-2 glass-input rounded-lg text-sm text-white focus:outline-none"
                />
              </div>

              <div className="space-y-1">
                <label className="text-xs font-semibold text-gray-400">Digital Signature Text</label>
                <input
                  type="text"
                  placeholder="e.g. Dr. Jane Smith, MD"
                  value={newSignatureText}
                  onChange={(e) => setNewSignatureText(e.target.value)}
                  className="w-full px-3 py-2 glass-input rounded-lg text-sm text-white focus:outline-none"
                />
              </div>
              
              <div className="space-y-1">
                <label className="text-xs font-semibold text-gray-400">Change Password (Optional)</label>
                <input
                  type="password"
                  placeholder="Leave blank to keep current"
                  value={newPassword}
                  onChange={(e) => setNewPassword(e.target.value)}
                  className="w-full px-3 py-2 glass-input rounded-lg text-sm text-white focus:outline-none"
                />
              </div>
              
              <button
                type="submit"
                disabled={updating}
                className="w-full py-2 bg-purple-600 hover:bg-purple-500 text-white rounded-lg text-sm font-semibold transition-all cursor-pointer"
              >
                {updating ? 'Saving...' : 'Save Settings'}
              </button>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
