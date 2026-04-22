import { apiFetch } from "./api";

export const fileApi = {
  async list() {
    return await apiFetch("/filesmanage/images/");
  },

  async uploadImages(files, purpose = "USER_PROFILE") {
    const formData = new FormData();
    const fileList = files instanceof FileList || Array.isArray(files) ? files : [files];

    Array.from(fileList).forEach((file) => {
      formData.append("files", file);
    });
    formData.append("purpose", purpose);

    return await apiFetch("/filesmanage/images/", {
      method: "POST",
      body: formData,
    });
  },

  async delete(ids) {
    const query = Array.isArray(ids) ? ids.join(",") : ids;
    return await apiFetch(`/filesmanage/images/?ids=${encodeURIComponent(query)}`, {
      method: "DELETE",
    });
  },
};
