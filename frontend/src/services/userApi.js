import { apiFetch } from "./api";

export const userApi = {
  async list(params = {}) {
    const query = new URLSearchParams(params).toString();
    return await apiFetch(`/accounts/users/${query ? `?${query}` : ""}`);
  },

  async get(userId) {
    return await apiFetch(`/accounts/users/${userId}/`);
  },

  async update(userId, payload) {
    return await apiFetch(`/accounts/users/${userId}/`, {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  },

  async delete(userId) {
    return await apiFetch(`/accounts/users/${userId}/`, {
      method: "DELETE",
    });
  },

  async check(userIdOrEmail) {
    return await apiFetch(`/accounts/users/check/${encodeURIComponent(userIdOrEmail)}/`);
  },
};
