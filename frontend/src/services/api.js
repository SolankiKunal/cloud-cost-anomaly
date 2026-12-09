import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

const client = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Interceptor for uniform error parsing
client.interceptors.response.use(
  (response) => response,
  (error) => {
    let message = 'Network error or server unavailable';
    if (error.response) {
      message = error.response.data?.detail || `Server error: ${error.response.status}`;
    } else if (error.request) {
      message = `Cannot reach backend API at ${API_BASE_URL}. Ensure FastAPI is running.`;
    } else {
      message = error.message;
    }
    return Promise.reject(new Error(message));
  }
);

export const api = {
  // Health
  getHealth: () => client.get('/health').then((r) => r.data),

  // Dashboard & Cost APIs
  getDashboardSummary: () => client.get('/dashboard/summary').then((r) => r.data),
  getCostSummary: () => client.get('/costs/summary').then((r) => r.data),
  getCosts: (params = {}) => client.get('/costs', { params }).then((r) => r.data),
  getCostsByService: () => client.get('/costs/by-service').then((r) => r.data),
  getDailyTrend: (days = 60) => client.get('/costs/daily-trend', { params: { days } }).then((r) => r.data),

  // Forecast
  getForecast: (horizon = 14) => client.get('/forecast', { params: { horizon } }).then((r) => r.data),
  predictCost: (payload) => client.post('/predict', payload).then((r) => r.data),

  // Anomalies
  getAnomalies: (params = {}) => client.get('/anomalies', { params }).then((r) => r.data),
  getAnomaly: (id) => client.get(`/anomalies/${id}`).then((r) => r.data),
  detectAnomaly: (payload) => client.post('/detect-anomaly', payload).then((r) => r.data),

  // Root Cause Analysis
  getRootCauseSummary: () => client.get('/root-cause/summary').then((r) => r.data),
  getRootCauseFactors: () => client.get('/root-cause/factors').then((r) => r.data),
  getRootCauseDetails: () => client.get('/root-cause/details').then((r) => r.data),

  // Model Performance
  getForecastingPerformance: () => client.get('/model-performance/forecasting').then((r) => r.data),
  getAnomalyPerformance: () => client.get('/model-performance/anomalies').then((r) => r.data),
  getModelMetadata: () => client.get('/model-performance/metadata').then((r) => r.data),
};

export default api;
