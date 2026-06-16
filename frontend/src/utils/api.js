const API_URL = import.meta.env.VITE_API_URL || (typeof window !== 'undefined' && window.location.port === '5173' ? 'http://127.0.0.1:8000/api' : `${window.location.origin}/api`);

async function request(path, options = {}) {
  const token = localStorage.getItem('token');
  const headers = {
    ...options.headers,
  };

  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  // Automatically stringify body if it is a plain object and not a FormData instance
  if (options.body && !(options.body instanceof FormData) && typeof options.body === 'object') {
    headers['Content-Type'] = 'application/json';
    options.body = JSON.stringify(options.body);
  }

  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({ detail: 'An unexpected error occurred' }));
    throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
  }

  return response.json();
}

export const api = {
  // Auth
  register: (email, password, fullName) => request('/auth/register', {
    method: 'POST',
    body: { email, password, full_name: fullName }
  }),
  
  login: (email, password) => request('/auth/login', {
    method: 'POST',
    body: { email, password }
  }),
  
  getProfile: () => request('/auth/me'),

  checkStatus: () => fetch(API_URL.replace('/api', '')).then(r => r.json()).catch(() => ({ status: 'offline', llm_connected: false })),
  
  updateProfile: (fullName, password, licenseNumber = null, clinicName = null, signatureText = null) => request('/auth/me', {
    method: 'PUT',
    body: {
      full_name: fullName,
      password: password || undefined,
      license_number: licenseNumber,
      clinic_name: clinicName,
      signature_text: signatureText
    }
  }),

  // Chat Sessions
  createSession: (title = 'New Conversation') => request('/chat/sessions', {
    method: 'POST',
    body: { title }
  }),
  
  getSessions: () => request('/chat/sessions'),
  
  getSessionDetails: (sessionId) => request(`/chat/sessions/${sessionId}`),
  
  sendMessage: (sessionId, content, docName = null) => request(`/chat/sessions/${sessionId}/messages`, {
    method: 'POST',
    body: { content, doc_name: docName }
  }),
  
  deleteSession: (sessionId) => request(`/chat/sessions/${sessionId}`, {
    method: 'DELETE'
  }),

  // Prescriptions
  createPrescription: (rxData) => request('/prescriptions', {
    method: 'POST',
    body: rxData
  }),

  getPrescriptions: () => request('/prescriptions'),

  deletePrescription: (rxId) => request(`/prescriptions/${rxId}`, {
    method: 'DELETE'
  }),

  // Document ingestion
  uploadDoc: (sessionId, file) => {
    const formData = new FormData();
    formData.append('session_id', sessionId);
    formData.append('file', file);
    return request('/doc/upload', {
      method: 'POST',
      body: formData
    });
  },

  // Admin Dashboard
  getAnalytics: () => request('/admin/analytics'),
  
  getUsers: () => request('/admin/users'),
  
  updateUserRole: (userId, role) => request(`/admin/users/${userId}/role?role=${role}`, {
    method: 'PUT'
  }),
  
  deleteUser: (userId) => request(`/admin/users/${userId}`, {
    method: 'DELETE'
  })
};
