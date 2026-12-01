import axios, { AxiosError } from 'axios';

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000';

export const client = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
});

const TOKEN_KEY = 'foodrescue.token';

client.interceptors.request.use((config) => {
  const token = localStorage.getItem(TOKEN_KEY);
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

client.interceptors.response.use(
  (res) => res,
  (err) => {
    if (axios.isAxiosError(err) && err.response?.status === 401) {
      localStorage.removeItem(TOKEN_KEY);
      localStorage.removeItem('foodrescue.currentUser');
      if (window.location.pathname !== '/login') {
        window.location.href = '/login';
      }
    }
    return Promise.reject(err);
  },
);

/**
 * Extract a human-readable message from any error thrown by the API client.
 * FastAPI errors look like { "detail": "Insufficient available quantity" }.
 */
export function getErrorMessage(err: unknown): string {
  if (axios.isAxiosError(err)) {
    const axiosErr = err as AxiosError<{
      detail?: string | Array<{ loc?: Array<string | number>; msg?: string }>;
    }>;
    const detail = axiosErr.response?.data?.detail;
    if (typeof detail === 'string') {
      return detail;
    }
    if (Array.isArray(detail)) {
      return detail.map((item) => {
        const field = item.loc?.filter((part) => part !== 'body').join('.');
        return `${field ? `${field}: ` : ''}${item.msg ?? 'Invalid input'}`;
      }).join('; ') || 'Invalid input';
    }
    if (axiosErr.code === 'ECONNABORTED') {
      return 'Request timed out. Is the backend running?';
    }
    if (!axiosErr.response) {
      return `Cannot reach backend at ${API_BASE_URL}. Is it running?`;
    }
    return `HTTP ${axiosErr.response.status}: ${axiosErr.message}`;
  }
  if (err instanceof Error) {
    return err.message;
  }
  return 'Unknown error';
}
