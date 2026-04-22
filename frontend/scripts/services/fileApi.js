/**
 * fileApi.js - 處理圖片上傳
 */

const fileApi = {
    /**
     * 上傳圖片
     */
    async uploadImages(files, purpose = "USER_PROFILE") {
        const formData = new FormData();
        if (files instanceof FileList || Array.isArray(files)) {
            for (let i = 0; i < files.length; i++) {
                formData.append('image', files[i]);
            }
        } else {
            formData.append('image', files);
        }
        formData.append('purpose', purpose);

        return await window.apiFetch('/filesmanage/images/', {
            method: 'POST',
            body: formData
        });
    }
};

window.fileApi = fileApi;
