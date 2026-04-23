import api from './axios';

export interface Tag {
  id: number;
  name: string;
}

export interface PaginatedTagList {
  count: number;
  next: string | null;
  previous: string | null;
  results: Tag[];
}

export const tagsApi = {
  // 獲取所有標籤，支援模糊搜尋
  list: async (name?: string): Promise<PaginatedTagList> => {
    const response = await api.get('/pomodoros/tags/', {
      params: { name, page_size: 100 } // 獲取較多數量以供選擇
    });
    return response.data;
  },
  
  // 手動建立標籤 (通常由後端自動處理，但保留此接口)
  create: async (name: string): Promise<Tag> => {
    const response = await api.post('/pomodoros/tags/', { name });
    return response.data;
  },
  
  // 刪除標籤 (僅管理員可用)
  delete: async (id: number): Promise<void> => {
    await api.delete(`/pomodoros/tags/${id}/`);
  }
};
