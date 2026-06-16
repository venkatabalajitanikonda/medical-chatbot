import React, { useState, useEffect } from 'react';
import { api } from '../utils/api';
import { Users, MessageSquare, Clock, LayoutGrid, ShieldCheck, UserMinus, ShieldAlert, ArrowLeft, Loader2 } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function AdminDashboard({ onClose }) {
  const { user: currentUser } = useAuth();
  const [analytics, setAnalytics] = useState(null);
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadData = async () => {
    try {
      setLoading(true);
      const [analyticsData, usersData] = await Promise.all([
        api.getAnalytics(),
        api.getUsers()
      ]);
      setAnalytics(analyticsData);
      setUsers(usersData);
    } catch (err) {
      setError(err.message || 'Failed to fetch admin dashboard telemetries.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleRoleChange = async (userId, currentRole) => {
    const newRole = currentRole === 'admin' ? 'user' : 'admin';
    try {
      await api.updateUserRole(userId, newRole);
      setUsers(users.map(u => u.id === userId ? { ...u, role: newRole } : u));
      loadData();
    } catch (err) {
      alert(err.message || 'Failed to update user role');
    }
  };

  const handleDeleteUser = async (userId) => {
    if (!window.confirm('Are you sure you want to delete this user? All their conversations and logs will be permanently deleted.')) {
      return;
    }
    try {
      await api.deleteUser(userId);
      setUsers(users.filter(u => u.id !== userId));
      loadData();
    } catch (err) {
      alert(err.message || 'Failed to delete user');
    }
  };

  if (loading) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center bg-[#0a0b0f]">
        <Loader2 className="w-8 h-8 text-purple-500 animate-spin" />
        <span className="text-gray-400 text-sm mt-3">Loading clinical telemetries...</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center bg-[#0a0b0f] p-4">
        <ShieldAlert className="w-12 h-12 text-red-500 mb-4" />
        <span className="text-white text-lg font-bold">Access Denied</span>
        <span className="text-gray-400 text-sm mt-1">{error}</span>
        <button
          onClick={onClose}
          className="mt-6 px-4 py-2 bg-purple-600 hover:bg-purple-500 text-white rounded-lg text-sm font-semibold transition-all cursor-pointer"
        >
          Return to Chat
        </button>
      </div>
    );
  }

  // Calculate domain percentages for distribution chart
  const domainCounts = analytics?.domain_counts || {};
  const totalDomainMsgs = Object.values(domainCounts).reduce((a, b) => a + b, 0) || 1;
  const domainColors = {
    medical: 'bg-cyan-500',
    programming: 'bg-emerald-500',
    education: 'bg-amber-500',
    general: 'bg-purple-500'
  };

  return (
    <div className="flex-1 bg-[#0a0b0f] flex flex-col overflow-hidden animate-fade-in">
      {/* Header */}
      <div className="p-4 border-b border-white/5 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <button
            onClick={onClose}
            className="p-1.5 hover:bg-white/5 text-gray-400 hover:text-white rounded-lg transition-all cursor-pointer"
          >
            <ArrowLeft className="w-5 h-5" />
          </button>
          <div>
            <h1 className="text-xl font-bold font-heading text-white">System Admin & Telemetry</h1>
            <p className="text-xs text-gray-500">Real-time metrics, audit logs, and account registry</p>
          </div>
        </div>
        <button
          onClick={loadData}
          className="px-3 py-1.5 border border-white/5 hover:bg-white/5 text-gray-300 hover:text-white rounded-lg text-xs font-semibold transition-all cursor-pointer"
        >
          Refresh Data
        </button>
      </div>

      {/* Content Container */}
      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="glass-card p-4 rounded-xl flex items-center gap-4">
            <div className="w-10 h-10 rounded-lg bg-blue-500/10 border border-blue-500/20 flex items-center justify-center text-blue-400">
              <Users className="w-5 h-5" />
            </div>
            <div>
              <div className="text-[10px] font-bold text-gray-500 uppercase tracking-wider">Total Registries</div>
              <div className="text-xl font-bold text-white mt-0.5">{analytics?.total_users || 0}</div>
            </div>
          </div>

          <div className="glass-card p-4 rounded-xl flex items-center gap-4">
            <div className="w-10 h-10 rounded-lg bg-purple-500/10 border border-purple-500/20 flex items-center justify-center text-purple-400">
              <LayoutGrid className="w-5 h-5" />
            </div>
            <div>
              <div className="text-[10px] font-bold text-gray-500 uppercase tracking-wider">Active Sessions</div>
              <div className="text-xl font-bold text-white mt-0.5">{analytics?.total_sessions || 0}</div>
            </div>
          </div>

          <div className="glass-card p-4 rounded-xl flex items-center gap-4">
            <div className="w-10 h-10 rounded-lg bg-green-500/10 border border-green-500/20 flex items-center justify-center text-green-400">
              <MessageSquare className="w-5 h-5" />
            </div>
            <div>
              <div className="text-[10px] font-bold text-gray-500 uppercase tracking-wider">Total Messages</div>
              <div className="text-xl font-bold text-white mt-0.5">{analytics?.total_messages || 0}</div>
            </div>
          </div>

          <div className="glass-card p-4 rounded-xl flex items-center gap-4">
            <div className="w-10 h-10 rounded-lg bg-amber-500/10 border border-amber-500/20 flex items-center justify-center text-amber-400">
              <Clock className="w-5 h-5" />
            </div>
            <div>
              <div className="text-[10px] font-bold text-gray-500 uppercase tracking-wider">Avg Latency</div>
              <div className="text-xl font-bold text-white mt-0.5">
                {analytics?.average_response_time ? `${(analytics.average_response_time / 1000).toFixed(2)}s` : '0s'}
              </div>
            </div>
          </div>
        </div>

        {/* Chart Card */}
        <div className="glass-card p-5 rounded-xl space-y-4">
          <h2 className="text-xs font-bold text-gray-400 uppercase tracking-wider">Query Domain Distribution</h2>
          
          <div className="h-6 w-full bg-[#111218] rounded-lg overflow-hidden flex">
            {Object.entries(domainCounts).map(([domain, count]) => {
              const pct = (count / totalDomainMsgs) * 100;
              if (count === 0) return null;
              return (
                <div
                  key={domain}
                  style={{ width: `${pct}%` }}
                  className={`${domainColors[domain]} h-full transition-all`}
                  title={`${domain}: ${count} (${pct.toFixed(1)}%)`}
                />
              );
            })}
          </div>

          <div className="flex flex-wrap gap-6 mt-2">
            {Object.entries(domainCounts).map(([domain, count]) => {
              const pct = (count / totalDomainMsgs) * 100;
              return (
                <div key={domain} className="flex items-center gap-2">
                  <div className={`w-3 h-3 rounded-full ${domainColors[domain]}`} />
                  <span className="text-xs font-semibold text-gray-300 capitalize">{domain}</span>
                  <span className="text-xs text-gray-500">({count} - {pct.toFixed(0)}%)</span>
                </div>
              );
            })}
          </div>
        </div>

        {/* Split lists */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* User management list */}
          <div className="glass-card p-5 rounded-xl flex flex-col h-[400px]">
            <h2 className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-3 shrink-0">User Directory</h2>
            <div className="flex-1 overflow-y-auto space-y-3 pr-1">
              {users.map((u) => (
                <div key={u.id} className="flex items-center justify-between p-3 bg-white/2 border border-white/5 rounded-xl">
                  <div className="overflow-hidden pr-2">
                    <div className="text-sm font-semibold text-white truncate">{u.full_name || 'Medical Staff'}</div>
                    <div className="text-xs text-gray-500 truncate mt-0.5">{u.email}</div>
                  </div>
                  
                  <div className="flex items-center gap-2 shrink-0">
                    <button
                      onClick={() => handleRoleChange(u.id, u.role)}
                      disabled={u.id === currentUser.id}
                      className={`px-2.5 py-1 rounded-lg text-xs font-bold transition-all flex items-center gap-1 cursor-pointer disabled:opacity-40 ${
                        u.role === 'admin'
                          ? 'bg-purple-600/15 text-purple-400 border border-purple-500/30'
                          : 'bg-white/5 text-gray-400 border border-white/5 hover:text-white'
                      }`}
                      title={u.id === currentUser.id ? 'Cannot edit own role' : 'Toggle User/Admin role'}
                    >
                      <ShieldCheck className="w-3.5 h-3.5" />
                      <span>{u.role.toUpperCase()}</span>
                    </button>
                    
                    <button
                      onClick={() => handleDeleteUser(u.id)}
                      disabled={u.id === currentUser.id}
                      className="p-1.5 bg-red-500/10 hover:bg-red-500/20 text-red-400 border border-red-500/10 hover:border-red-500/30 rounded-lg transition-all disabled:opacity-40 cursor-pointer"
                      title={u.id === currentUser.id ? 'Cannot delete own account' : 'Purge User Account'}
                    >
                      <UserMinus className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Audit logs list */}
          <div className="glass-card p-5 rounded-xl flex flex-col h-[400px]">
            <h2 className="text-xs font-bold text-gray-400 uppercase tracking-wider mb-3 shrink-0">System Audit Logs</h2>
            <div className="flex-1 overflow-y-auto space-y-3 pr-1">
              {analytics?.recent_activity.length === 0 ? (
                <div className="text-center text-xs text-gray-500 py-12">No recent queries audited.</div>
              ) : (
                analytics?.recent_activity.map((act) => (
                  <div key={act.id} className="p-3 bg-white/2 border border-white/5 rounded-xl space-y-2">
                    <div className="flex items-center justify-between text-[10px]">
                      <div className="font-semibold text-gray-400">{act.user_name}</div>
                      <div className="text-gray-500">{new Date(act.timestamp).toLocaleTimeString()}</div>
                    </div>
                    <div className="text-xs text-white line-clamp-1 italic">"{act.query_snippet}"</div>
                    <div className="flex items-center justify-between text-[10px]">
                      <span className="font-bold text-purple-400 uppercase">{act.domain}</span>
                      <span className="text-gray-500">Latency: {act.response_time_ms.toFixed(0)}ms</span>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
