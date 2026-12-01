import axios from 'axios';

// In dev, Vite proxies /api to http://localhost:8000
// In production, configure VITE_API_URL or use same-origin / relative
const API_BASE_URL = (import.meta.env.VITE_API_URL || '').replace(/\/+$/, '');

const client = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json'
  }
});

export const api = {
  // Health
  getHealth: () => client.get('/api/health'),

  // Dashboard Stats
  getDashboardStats: () => client.get('/api/dashboard/stats'),

  // Submissions
  uploadSubmissionFile: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return client.post('/api/submissions/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
  },

  validateCode: (codeStr) => {
    const formData = new FormData();
    formData.append('code_str', codeStr);
    return client.post('/api/submissions/validate-code', formData);
  },

  getSamples: () => client.get('/api/submissions/samples'),

  // Evaluations
  createEvaluation: (payload) => client.post('/api/evaluations/create', payload),
  getEvaluations: (params) => client.get('/api/evaluations', { params }),
  getEvaluation: (id) => client.get(`/api/evaluations/${id}`),
  deleteEvaluation: (id) => client.delete(`/api/evaluations/${id}`),

  // Teacher Review
  updateReview: (id, payload) => client.put(`/api/review/${id}`, payload),

  // Reports
  getPdfDownloadUrl: (id) => `${API_BASE_URL}/api/reports/${id}/pdf`
};

export default api;
