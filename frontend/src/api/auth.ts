import api from './axios';

export const authApi = {
  login: async (id_or_email: string, password: string) => {
    const response = await api.post('/accounts/login/', { id_or_email, password });
    return response.data;
  },
  logout: async () => {
    await api.post('/accounts/logout/');
  }
};
