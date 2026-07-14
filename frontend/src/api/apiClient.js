import axios from 'axios';

const API_BASE = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
});

// HCP APIs
export const hcpApi = {
  getAll: (search = '') => api.get(`/hcps?search=${search}`),
  getById: (id) => api.get(`/hcps/${id}`),
  create: (data) => api.post('/hcps', data),
  delete: (id) => api.delete(`/hcps/${id}`),
};

// Interaction APIs
export const interactionApi = {
  getAll: (hcpId = null) => api.get(`/interactions${hcpId ? `?hcp_id=${hcpId}` : ''}`),
  getById: (id) => api.get(`/interactions/${id}`),
  create: (data) => api.post('/interactions', data),
  update: (id, data) => api.put(`/interactions/${id}`, data),
  delete: (id) => api.delete(`/interactions/${id}`),
};

// Product APIs
export const productApi = {
  getAll: () => api.get('/products'),
};

// Chat APIs
export const chatApi = {
  sendMessage: (message, sessionId, hcpId) =>
    api.post('/chat', { message, session_id: sessionId, hcp_id: hcpId }),
  clearSession: (sessionId) => api.delete(`/chat/${sessionId}`),
  getHistory: (sessionId) => api.get(`/chat/${sessionId}/history`),
};

export default api;
