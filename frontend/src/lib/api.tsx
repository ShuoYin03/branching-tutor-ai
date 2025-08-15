import axios from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

// Create axios instance
export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
apiClient.interceptors.request.use((config) => {
  const token = typeof window !== 'undefined' ? localStorage.getItem('authToken') : null;
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle auth errors
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Remove invalid token
      if (typeof window !== 'undefined') {
        localStorage.removeItem('authToken');
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

// API functions
export const api = {
  // Auth
  auth: {
    login: (email: string, password: string) =>
      apiClient.post('/auth/login', { username: email, password }),
    register: (email: string, name: string, password: string) =>
      apiClient.post('/auth/register', { email, name, password }),
    me: () => apiClient.get('/auth/me'),
  },

  // Tasks
  tasks: {
    list: () => apiClient.get('/tasks'),
    get: (id: string) => apiClient.get(`/tasks/${id}`),
    create: (data: any) => apiClient.post('/tasks', data),
    update: (id: string, data: any) => apiClient.put(`/tasks/${id}`, data),
    delete: (id: string) => apiClient.delete(`/tasks/${id}`),
    getNodes: (id: string) => apiClient.get(`/tasks/${id}/nodes`),
  },

  // Nodes
  nodes: {
    get: (id: string) => apiClient.get(`/nodes/${id}`),
    update: (id: string, data: any) => apiClient.put(`/nodes/${id}`, data),
    getContext: (id: string) => apiClient.get(`/nodes/${id}/context`),
  },

  // Chat
  chat: {
    send: (nodeId: string, message: string, contextFlags: string[] = []) =>
      apiClient.post(`/chat/${nodeId}`, {
        message,
        context_flags: contextFlags,
        include_history: true,
      }),
  },

  // Search
  search: {
    query: (query: string, options: any = {}) =>
      apiClient.post('/search', { query, ...options }),
  },

  // Bookmarks
  bookmarks: {
    list: () => apiClient.get('/bookmarks'),
    create: (data: any) => apiClient.post('/bookmarks', data),
    delete: (id: string) => apiClient.delete(`/bookmarks/${id}`),
  },
};
