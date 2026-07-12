import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
});

export const analyzeQuery = async (query) => {
  const response = await api.post('/analyze', { query });
  return response.data;
};

export default api;
