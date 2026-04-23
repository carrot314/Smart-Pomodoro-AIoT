import api from './axios';

export interface User {
  user_id: string;
  username: string;
  email: string;
  profile_picture: string | null;
  is_staff: boolean;
  permissions: string[];
}

export interface UserRequest {
  username?: string;
  email?: string;
  user_id?: string;
  password?: string;
  profile_picture_id?: number | null;
}

export const usersApi = {
  // Create / Register
  register: async (data: UserRequest): Promise<User> => {
    const response = await api.post('/accounts/register/', data);
    return response.data;
  },

  // Read
  getUser: async (userId: string): Promise<User> => {
    const response = await api.get(`/accounts/users/${userId}/`);
    return response.data;
  },

  // Update
  updateUser: async (userId: string, data: UserRequest): Promise<User> => {
    const response = await api.put(`/accounts/users/${userId}/`, data);
    return response.data;
  },

  // Partial Update (if needed, but API spec says PUT)
  patchUser: async (userId: string, data: Partial<UserRequest>): Promise<User> => {
    // Note: The API spec only defined PUT, but typically DRF supports PATCH.
    // If not, we will use PUT. The spec says PUT for update.
    const response = await api.put(`/accounts/users/${userId}/`, data);
    return response.data;
  },

  // Delete
  deleteUser: async (userId: string): Promise<void> => {
    await api.delete(`/accounts/users/${userId}/`);
  },

  // Check User
  checkUser: async (idOrEmail: string): Promise<void> => {
    await api.get(`/accounts/users/check/${idOrEmail}/`);
  }
};
