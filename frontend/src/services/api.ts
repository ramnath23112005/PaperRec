import axios from 'axios';
import type {
  Paper, PaperSearchResponse, Recommendation, SavedPaper,
  UserInteraction, AnalyticsOverview, TokenResponse,
  LoginRequest, RegisterRequest, User,
} from '../types';

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(err);
  }
);

export const auth = {
  login: (data: LoginRequest) =>
    api.post<TokenResponse>('/auth/login', data).then((r) => r.data),
  register: (data: RegisterRequest) =>
    api.post<TokenResponse>('/auth/register', data).then((r) => r.data),
  me: () => api.get<User>('/auth/me').then((r) => r.data),
};

export const papers = {
  list: (page = 1, size = 20, sort = 'date') =>
    api.get<{ total: number; results: Paper[] }>('/papers', { params: { page, size, sort_by: sort } })
      .then((r) => r.data),
  get: (id: string) =>
    api.get<Paper>(`/papers/${id}`).then((r) => r.data),
  similar: (id: string, topK = 10) =>
    api.get<Paper[]>(`/papers/${id}/similar`, { params: { top_k: topK } }).then((r) => r.data),
  trending: (limit = 20) =>
    api.get<Paper[]>('/papers/trending', { params: { limit } }).then((r) => r.data),
};

export const recommendations = {
  get: (topK = 20) =>
    api.get<Recommendation[]>('/recommendations', { params: { top_k: topK } }).then((r) => r.data),
  explain: (paperId: string) =>
    api.get<unknown[]>(`/recommendations/explain/${paperId}`).then((r) => r.data),
  feedback: (recId: string, clicked: boolean) =>
    api.post('/recommendations/feedback', { recommendation_id: recId, clicked }),
};

export const search = {
  all: (params: Record<string, unknown>) =>
    api.get<PaperSearchResponse>('/search', { params }).then((r) => r.data),
  byAuthor: (author: string, page = 1, size = 20) =>
    api.get<PaperSearchResponse>('/search/by-author', { params: { author, page, size } }).then((r) => r.data),
  byCategory: (category: string, page = 1, size = 20) =>
    api.get<PaperSearchResponse>('/search/by-category', { params: { category, page, size } }).then((r) => r.data),
};

export const users = {
  updateProfile: (data: Partial<User>) =>
    api.put<User>('/users/me', data).then((r) => r.data),
  logInteraction: (paperId: string, type = 'view', duration?: number) =>
    api.post<UserInteraction>('/users/interactions', {
      paper_id: paperId, interaction_type: type, duration_seconds: duration,
    }).then((r) => r.data),
  getInteractions: (limit = 100) =>
    api.get<UserInteraction[]>('/users/interactions', { params: { limit } }).then((r) => r.data),
  savePaper: (paperId: string, folder = 'default') =>
    api.post<SavedPaper>('/users/saved', { paper_id: paperId, folder }).then((r) => r.data),
  unsavePaper: (paperId: string) =>
    api.delete(`/users/saved/${paperId}`),
  getSaved: (folder?: string) =>
    api.get<SavedPaper[]>('/users/saved', { params: { folder } }).then((r) => r.data),
};

export const analytics = {
  overview: () =>
    api.get<AnalyticsOverview>('/analytics/overview').then((r) => r.data),
  topics: (limit = 10) =>
    api.get('/analytics/topics', { params: { limit } }).then((r) => r.data),
  trending: (limit = 10) =>
    api.get('/analytics/trending-papers', { params: { limit } }).then((r) => r.data),
  metrics: () =>
    api.get('/analytics/metrics').then((r) => r.data),
  engagement: () =>
    api.get('/analytics/engagement').then((r) => r.data),
};

export const imports = {
  arxivRecent: (category = 'cs.*', maxResults = 100) =>
    api.post('/import/arxiv/recent', null, { params: { category, max_results: maxResults } }).then((r) => r.data),
  arxivSearch: (query: string, maxResults = 100) =>
    api.post('/import/arxiv/search', null, { params: { query, max_results: maxResults } }).then((r) => r.data),
};

export default api;
