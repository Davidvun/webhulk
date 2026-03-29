import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Projects API
export const projectsAPI = {
  list: () => api.get('/api/projects'),
  get: (id) => api.get(`/api/projects/${id}`),
  create: (data) => api.post('/api/projects/', data),
  update: (id, data) => api.put(`/api/projects/${id}`, data),
  delete: (id) => api.delete(`/api/projects/${id}`),
};

// Scans API
export const scansAPI = {
  list: (projectId) => api.get('/api/scans', { params: { project_id: projectId } }),
  get: (id) => api.get(`/api/scans/${id}`),
  create: (projectId, data) => api.post(`/api/scans/?project_id=${projectId}`, data),
  pause: (id) => api.post(`/api/scans/${id}/pause`),
  resume: (id) => api.post(`/api/scans/${id}/resume`),
  delete: (id) => api.delete(`/api/scans/${id}`),
  getLogs: (id, limit = 100) => api.get(`/api/scans/${id}/logs`, { params: { limit } }),
};

// Findings API
export const findingsAPI = {
  list: (params) => api.get('/api/findings', { params }),
  get: (id) => api.get(`/api/findings/${id}`),
  update: (id, data) => api.put(`/api/findings/${id}`, data),
  delete: (id) => api.delete(`/api/findings/${id}`),
  stats: (projectId) => api.get('/api/findings/stats/summary', { params: { project_id: projectId } }),
};

// Export API
export const exportAPI = {
  export: (data) => api.post('/api/exports/', data, {
    responseType: 'blob'
  }),
};

// Stats API
export const statsAPI = {
  dashboard: () => api.get('/api/stats'),
};

export default api;
