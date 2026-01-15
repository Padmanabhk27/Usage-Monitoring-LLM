import axios from 'axios';

const API_URL = '/api';

const api = axios.create({
    baseURL: API_URL,
});

api.interceptors.request.use((config) => {
    const token = localStorage.getItem('token');
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

export const login = async (username, password) => {
    const formData = new URLSearchParams();
    formData.append('username', username);
    formData.append('password', password);
    return api.post('/auth/token', formData, {
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' }
    });
};

export const register = async (email, password, role = 'user') => {
    return api.post('/auth/register', { email, password, role });
};

export const sendMessage = async (message, history) => {
    return api.post('/chat/send', { message, history });
};

export const getStats = async () => {
    return api.get('/admin/stats');
};

export const getUserUsage = async () => {
    return api.get('/admin/users-usage');
};

export const getAllUsers = async () => {
    return api.get('/admin/users');
};

export const createUserAdmin = async (userData) => {
    return api.post('/admin/users', userData);
};

export const updateUserAdmin = async (userId, userData) => {
    return api.put(`/admin/users/${userId}`, userData);
};

export const deleteUserAdmin = async (userId) => {
    return api.delete(`/admin/users/${userId}`);
};

export default api;
