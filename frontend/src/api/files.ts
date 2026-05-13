import api from './axios';

export const filesApi = {
  uploadImages: async (files: FileList | File[], purpose: string): Promise<{ images_urls: string[], images_pk: number[] }> => {
    const formData = new FormData();
    for (let i = 0; i < files.length; i++) {
      formData.append('files', files[i]);
    }
    formData.append('purpose', purpose);

    const response = await api.post('/filesmanage/images/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  }
};
