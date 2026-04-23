import api from './axios';

export interface PomodoroRecord {
  id: number;
  start_time: string;
  end_time: string | null;
  summary: string;
  is_completed: boolean;
  tags: { id: number; name: string }[] | string[];
  duration: number;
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
  // 取得歷史紀錄列表
  getHistory: async (params?: any) => {
    const response = await api.get('/pomodoros/', { params });
    return response.data;
  },
  
  // 取得特定紀錄詳情
  getDetail: async (id: number) => {
    const response = await api.get(`/pomodoros/${id}/`);
    return response.data;
  },
  
  // 取得生涯統計
  getStreak: async (): Promise<StreakStats> => {
    const response = await api.get('/pomodoros/streak/');
    return response.data;
  },
  
  // 取得區間摘要
  getSummary: async (start_date?: string, end_date?: string): Promise<SummaryStats> => {
    const response = await api.get('/pomodoros/summary/', {
      params: { start_date, end_date }
    });
    return response.data;
  },
  
  // 取得熱力圖數據
  getHeatmap: async (year: number, month: number): Promise<number[]> => {
    const response = await api.get('/pomodoros/heatmap/', {
      params: { year, month }
    });
    return response.data;
  },
  
  // 手動重算生涯統計
  rebuildStats: async () => {
    const response = await api.post('/pomodoros/rebuild-stats/');
    return response.data;
  }
};
