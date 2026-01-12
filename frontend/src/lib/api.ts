import axios from 'axios';

const API_URL = 'https://covenantiq-production.up.railway.app';

// Create axios instance
const api = axios.create({
    baseURL: API_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Request interceptor to add JWT token
api.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('access_token');
        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
    },
    (error) => {
        return Promise.reject(error);
    }
);

// Response interceptor for error handling
let isRedirecting = false;
api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            // Unauthorized - clear token and redirect to login
            // Prevent redirect loop by checking if not already on login page
            const currentPath = window.location.pathname;
            if (!isRedirecting && currentPath !== '/login' && currentPath !== '/register') {
                isRedirecting = true;
                localStorage.removeItem('access_token');
                localStorage.removeItem('user');
                window.location.href = '/login';
                // Reset flag after redirect
                setTimeout(() => {
                    isRedirecting = false;
                }, 1000);
            }
        }
        return Promise.reject(error);
    }
);

export default api;
