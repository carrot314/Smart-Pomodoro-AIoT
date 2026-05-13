import api from './axios';

export interface Device {
  id: string;
  device_name: string;
  device_type: 'pomodoro' | 'camera' | 'other';
  owner: string;
  is_active: boolean;
  is_online: boolean;
  last_seen: string;
  key?: string;
}

export interface DeviceRegisterRequest {
  id: string;
  device_name: string;
  device_type: string;
}

export const devicesApi = {
  list: async (params?: any) => {
    const response = await api.get('/devices/', { params });
    return response.data;
  },
  get: async (id: string) => {
    const response = await api.get(`/devices/${id}/`);
    return response.data;
  },
  create: async (data: DeviceRegisterRequest) => {
    const response = await api.post('/devices/', data);
    return response.data;
  },
  update: async (id: string, data: Partial<Device>) => {
    const response = await api.patch(`/devices/${id}/`, data);
    return response.data;
  },
  delete: async (id: string) => {
    await api.delete(`/devices/${id}/`);
  },
  getBroadcastStatus: async () => {
    const response = await api.get('/devices/broadcast/');
    return response.data;
  },
  controlBroadcast: async (action: 'start' | 'stop') => {
    const response = await api.post('/devices/broadcast/', { action });
    return response.data;
  }
};
