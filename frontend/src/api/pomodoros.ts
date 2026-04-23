import api from './axios';

export interface PomodoroRecord {
  id: number;
  start_time: string;
  end_time: string | null;
  summary: string;
  is_completed: boolean;
  tags: { id: number; name: string }[] | string[];
  duration: number; // 改為與後端一致的 duration
  history: any[];
}

export interface StreakStats {
  total_focus_minutes: number;
  current_streak: number;
  longest_streak: number;
  last_completed_date: string | null;
}

export interface SummaryStats {
  total_focus_minutes: number;
  completed_count: number;
}

export const pomodorosApi = {
  getHistory: async (params?: any) => {
    const response = await api.get('/pomodoros/', { params });
    return response.data;
  },
  getDetail: async (id: number) => {
    const response = await api.get(`/pomodoros/${id}/`);
    return response.data;
  },
  getStreak: async (): Promise<StreakStats> => {
    const response = await api.get('/pomodoros/streak/');
    return response.data;
  },
  getSummary: async (start_date?: string, end_date?: string): Promise<SummaryStats> => {
    const response = await api.get('/pomodoros/summary/', {
      params: { start_date, end_date }
    });
    return response.data;
  },
  getHeatmap: async (year: number, month: number): Promise<number[]> => {
    const response = await api.get('/pomodoros/heatmap/', {
      params: { year, month }
    });
    return response.data;
  }
};
