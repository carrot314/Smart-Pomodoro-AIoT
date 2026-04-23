export const MOCK_USER = { user_id: 'admin2', username: '超級管理員', email: 'admin@example.com' };
export const MOCK_DEVICES = [
  { id: 'esp32-001', device_name: '桌面番茄鐘', device_type: 'pomodoro', is_online: true },
  { id: 'cam-001', device_name: '桌面攝影機', device_type: 'camera', is_online: true },
  { id: 'esp32-002', device_name: '客廳備用鐘', device_type: 'pomodoro', is_online: false },
];
export const MOCK_STATS = { total_focus_minutes: 1420, current_streak: 5, longest_streak: 12 };

export const MOCK_RECORDS = [
  { id: 1, title: '完成 4 輪專注', date: '今天 14:00 - 15:50', tags: ['Python', '學習'], note: '看完第三章並完成練習題', duration: 100 },
  { id: 2, title: '完成 2 輪專注', date: '昨天 09:30 - 10:25', tags: ['設計', 'UI/UX'], note: '規劃新版介面原型', duration: 50 },
  { id: 3, title: '完成 1 輪專注', date: '昨天 15:00 - 15:25', tags: ['回信'], note: '', duration: 25 },
];
