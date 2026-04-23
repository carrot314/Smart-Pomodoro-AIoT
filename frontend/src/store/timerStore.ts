import { create } from 'zustand';

export interface TimerStatus {
  state: 'IDLE' | 'WORK' | 'PAUSE';
  sub_state: 'LEARNING' | 'REST' | null;
  rest_type: 'SHORT_REST' | 'LONG_REST' | null;
  countdown: number;
  current_count: number;
  target_count: number;
  ai_event?: string | null;
  pomodoro_id?: number | null;
}

interface TimerStore {
  status: TimerStatus;
  isConnected: boolean;
  setStatus: (status: Partial<TimerStatus>) => void;
  setConnected: (val: boolean) => void;
  reset: () => void;
}

const initialStatus: TimerStatus = {
  state: 'IDLE',
  sub_state: null,
  rest_type: null,
  countdown: 1500,
  current_count: 1,
  target_count: 4,
  ai_event: null,
};

export const useTimerStore = create<TimerStore>((set) => ({
  status: initialStatus,
  isConnected: false,
  setStatus: (newStatus) => set((state) => ({ status: { ...state.status, ...newStatus } })),
  setConnected: (val) => set({ isConnected: val }),
  reset: () => set({ status: initialStatus }),
}));
