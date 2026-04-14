# Filesmanage 應用 (圖片上傳與管理系統)

`filesmanage` 是一個為 Django REST Framework 專案量身打造的、開箱即用的圖片管理解決方案。

它不僅僅是一個簡單的文件上傳器，更內置了**智能去重**、**格式校驗**、**自動縮放**以及**安全存儲**等高級特性。它特別適合處理用戶頭像、博客封面等對存儲效率和圖片質量有要求的場景。

---

## 1. 核心機制與架構

### 1.1 哈希去重存儲 (`handlers.py` & `models.py`)
為了最大限度節省服務器存儲空間，本應用採用了「內容尋址存儲」的理念。
*   **SHA-256 指紋**: 每次上傳文件時，系統會計算其 SHA-256 哈希值 (`file_hash`)。
*   **原子性檢查**: 使用 `get_or_create` 方法檢查數據庫中是否已存在相同哈希的圖片。
*   **短哈希路徑**: 實際儲存的檔名會根據哈希值的前 12 碼與原副檔名組合 (例如 `images/abcdef123456.jpg`)，避免檔名衝突且增加安全性。
*   **結果**: 如果兩個用戶上傳了完全相同的圖片（例如同一張默認頭像），服務器物理磁碟上只會存儲一份文件，但數據庫中會有兩條引用記錄（或復用同一 ID）。

### 1.2 嚴格的安全與格式校驗
使用 `Pillow (PIL)` 庫對上傳文件進行深度檢查，防止惡意文件偽裝成圖片進行攻擊。
*   **格式白名單**: 默認僅支持 `['PNG', 'APNG', 'GIF', 'JPEG', 'WEBP']`。
*   **尺寸限制**: 支援針對不同用途（如 `USER_PROFILE`, `BLOG_HERO`）設定不同的最大解析度。
*   **損壞文件攔截**: 無法被 PIL 打開的文件將直接被拒絕。

### 1.3 自動縮放機制
當上傳的圖片超過預設尺寸限制時，系統不會直接報錯，而是嘗試**自動縮放 (Thumbnail)**。
*   **邏輯**: 保持長寬比，將圖片縮小到允許的最大尺寸範圍內，然後重新保存為 ContentFile 並計算新的哈希。
*   **優勢**: 提升用戶體驗，無需用戶手動裁剪圖片，且有效控制伺服器儲存成本。

---

## 2. 數據模型 (`models.py`)

### `ImageFile`
*   **`file`**: `ImageField`，實際的文件對象，上傳至 `MEDIA_ROOT/images/` 目錄下（檔名為短哈希值）。
*   **`file_hash`**: `CharField(64)`，文件的 SHA-256 哈希值，設為唯一索引 (`unique=True`)。
*   **`id`**: 自動生成的整型主鍵，是外部引用圖片的唯一標識。

---

## 3. API 接口使用指南

### 3.1 上傳圖片 (POST)
**Endpoint**: `/api/files/images/`

*   **Content-Type**: `multipart/form-data`
*   **Body 參數**:
    *   `files`: 文件列表（支持多文件同時上傳）。
    *   `purpose`: (可選) 用途標識，用於觸發不同的尺寸限制規則。
        *   `USER_PROFILE`: 限制為 400x400。
        *   `BLOG_HERO`: 限制為 1920x1920。
*   **響應 (201 Created)**:
    ```json
    {
        "images_urls": ["/media/images/xxx.jpg", "/media/images/yyy.png"],
        "images_pk": [15, 16],
        "errors": []
    }
    ```

### 3.2 獲取圖片列表 (GET)
**Endpoint**: `/api/files/images/`
*   返回系統中所有公開圖片的列表（含 ID 和 URL）。

### 3.3 批量刪除圖片 (DELETE)
**Endpoint**: `/api/files/images/`
*   **Query 參數**:
    *   `ids`: `1,2,3` 要刪除的圖片 ID，以逗號分隔。
*   **邏輯**: 物理刪除磁碟文件並移除數據庫記錄。
*   **響應**: 
    *   `204 No Content`: 刪除成功。
    *   `400 Bad Request`: 參數格式錯誤或未提供 `ids`。
    *   `404 Not Found`: 部分或全部圖片找不到。

---

## 4. 整合指南

### 第一步：安裝依賴
確保已安裝圖像處理庫：
```bash
uv add Pillow
```

### 第二步：配置應用與遷移
1.  在 `settings.py` 中註冊：
    ```python
    INSTALLED_APPS = [
        # ...
        'filesmanage.apps.FilesmanageConfig',
    ]
    ```
2.  執行數據庫遷移：
    ```bash
    python manage.py makemigrations filesmanage
    python manage.py migrate
    ```

### 第三步：配置媒體存儲 (Media)
這是最關鍵的一步。在 `settings.py` 中：
```python
import os
# 定義文件存儲的物理路徑
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
# 定義瀏覽器訪問的 URL 前綴
MEDIA_URL = '/media/'
```

在 `urls.py` (主路由) 中配置開發環境下的文件服務：
```python
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # ... 您的路由
    path('api/files/', include('filesmanage.urls')),
]

# 僅在 DEBUG 模式下由 Django 處理靜態文件
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

### 第四步：權限調整 (可選)
默認情況下，`ImageFileView` 的 GET 方法允許匿名訪問 (`AllowAny`)，但 POST 和 DELETE 需要認證。您可以根據需求在 `views.py` 中調整 `permission_classes`。