import { getWsBaseUrl, apiFetch } from "./api";

export const pomodoroApi = {
  async list(params = {}) {
    const query = new URLSearchParams(params).toString();
    return await apiFetch(`/pomodoros/${query ? `?${query}` : ""}`);
  },

  async create(payload) {
    return await apiFetch("/pomodoros/", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  async get(id) {
    return await apiFetch(`/pomodoros/${id}/`);
  },

  async update(id, payload) {
    return await apiFetch(`/pomodoros/${id}/`, {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  },

  async patch(id, payload) {
    return await apiFetch(`/pomodoros/${id}/`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },

  async delete(id) {
    return await apiFetch(`/pomodoros/${id}/`, {
      method: "DELETE",
    });
  },

  async getAiReport(id) {
    return await apiFetch(`/pomodoros/${id}/ai-report/`);
  },

  async listTags(params = {}) {
    const query = new URLSearchParams(params).toString();
    return await apiFetch(`/pomodoros/tags/${query ? `?${query}` : ""}`);
  },

  async createTag(payload) {
    return await apiFetch("/pomodoros/tags/", {
      method: "POST",
      body: JSON.stringify(payload),
    });
  },

  async getTag(id) {
    return await apiFetch(`/pomodoros/tags/${id}/`);
  },

  async updateTag(id, payload) {
    return await apiFetch(`/pomodoros/tags/${id}/`, {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  },

  async patchTag(id, payload) {
    return await apiFetch(`/pomodoros/tags/${id}/`, {
      method: "PATCH",
      body: JSON.stringify(payload),
    });
  },

  async deleteTag(id) {
    return await apiFetch(`/pomodoros/tags/${id}/`, {
      method: "DELETE",
    });
  },

  createTimerSocket() {
    return new WebSocket(`${getWsBaseUrl()}/pomodoros/ws/timer/`);
  },
};
