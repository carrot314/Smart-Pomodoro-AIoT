import { getWsBaseUrl, resolveWsBaseUrl, apiFetch } from "./api";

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

  async createTimerSocket() {
    const wsBaseUrl = await resolveWsBaseUrl();
    const token = localStorage.getItem("smartPomodoroToken");
    return new WebSocket(`${wsBaseUrl}/pomodoros/ws/timer/?token=${token}`);
  },

  async getSummary(params = {}) {
    const query = new URLSearchParams(params).toString();
    return await apiFetch(`/pomodoros/summary/${query ? `?${query}` : ""}`);
  },

  async getStreak() {
    return await apiFetch("/pomodoros/streak/");
  },

  async getHeatmap(params = {}) {
    const query = new URLSearchParams(params).toString();
    return await apiFetch(`/pomodoros/heatmap/${query ? `?${query}` : ""}`);
  },

  async rebuildStats() {
    return await apiFetch("/pomodoros/rebuild-stats/", {
      method: "POST",
    });
  },
  
  async getSettings() {
    return await apiFetch("/pomodoros/settings/");
  },

  async updateSettings(payload) {
    return await apiFetch("/pomodoros/settings/", {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  },
};
