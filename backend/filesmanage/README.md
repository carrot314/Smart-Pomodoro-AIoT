# Filesmanage 應用 (圖片上傳與管理系統)

`filesmanage` 是一個為 Django REST Framework 專案量身打造的、開箱即用的圖片管理解決方案。

它不僅僅是一個簡單的文件上傳器，更內置了**智能去重**、**格式校驗**、**自動縮放**以及**安全存儲**等高級特性。它特別適合處理用戶頭像、背景圖等對存儲效率和圖片質量有要求的場景。

---

## 1. 核心機制與架構

### 1.1 哈希去重存儲 (`handlers.py` & `models.py`)
為了最大限度節省服務器存儲空間，本應用採用了「內容尋址存儲」的理念。
*   **SHA-256 指紋**: 每次上傳文件時，系統會計算其 SHA-256 哈希值 (`file_hash`)。
*   **原子性檢查**: 使用 `get_or_create` 方法檢查數據庫中是否已存在相同哈希的圖片。
*   **復用 ID**: 由於 `file_hash` 具有唯一性索引，如果上傳的圖片內容完全相同，系統會直接返回已存在的圖片對象 ID，而不會產生重複記錄。
*   **短哈希路徑**: 實際儲存的檔名會根據哈希值的前 12 碼與原副檔名組合 (例如 `images/abcdef123456.jpg`)，避免檔名衝突並提升安全性。
*   **結果**: 物理磁碟上始終只會為相同的內容存儲一份文件。

### 1.2 嚴格的安全與格式校驗
使用 `Pillow (PIL)` 庫對上傳文件進行深度檢查，防止惡意文件偽裝。
*   **格式白名單**: 默認支援 `['PNG', 'APNG', 'GIF', 'JPEG', 'WEBP']`。
*   **尺寸限制**: 支援針對不同用途（如 `USER_PROFILE`, `BLOG_HERO`）設定不同的最大解析度。
*   **損壞文件攔截**: 無法被 PIL 正確識別的文件將直接被拒絕。

### 1.3 自動縮放機制
當上傳的圖片超過預設尺寸限制時，系統會自動進行**縮放 (Thumbnail)** 處理。
*   **邏輯**: 在保持原始長寬比的前提下，將圖片縮小到允許的最大尺寸範圍內，然後保存為新文件並重新計算哈希。
*   **優勢**: 提供無縫的用戶體驗，並有效控制伺服器儲存成本。

---

## 2. 數據模型 (`models.py`)

### `ImageFile`
*   **`file`**: `ImageField`，實際的文件對象，上傳至 `MEDIA_ROOT/images/` 目錄。
*   **`file_hash`**: `CharField(64)`，文件的 SHA-256 哈希值，設為唯一索引 (`unique=True`)。
*   **`id`**: 自動生成的整型主鍵，是外部模型引用圖片的推薦方式（如透過 ForeignKey）。

---

## 3. API 接口使用指南

### 3.1 上傳圖片 (POST)
**Endpoint**: `/api/files/images/`

*   **Content-Type**: `multipart/form-data`
*   **Body 參數**:
    *   `files`: 文件列表（支持單次上傳多張圖片）。
    *   `purpose`: (可選) 用途標識，用於觸發對應的尺寸限制規則。
        *   `USER_PROFILE`: 預設值，限制為 400x400。
        *   `BLOG_HERO`: 限制為 1920x1920。
*   **響應 (201 Created)**:
    ```json
    {
        "images_urls": ["/media/images/xxx.jpg"],
        "images_pk": [15],
        "errors": []
    }
    ```

### 3.2 獲取圖片列表 (GET)
**Endpoint**: `/api/files/images/`
*   返回系統中所有圖片的列表，包含 ID 與完整的 URL 路徑。

### 3.3 批量刪除圖片 (DELETE)
**Endpoint**: `/api/files/images/`
*   **Query 參數**:
    *   `ids`: 例如 `1,2,3`。要刪除的圖片 ID，以逗號分隔。
*   **邏輯**: 移除數據庫中的 `ImageFile` 記錄。
*   **注意**: 為了系統效能與引用完整性，目前的實作僅移除數據庫記錄，不會自動物理刪除磁碟文件。
*   **響應**: 
    *   `204 No Content`: 刪除成功（或 ID 列表為空）。
    *   `400 Bad Request`: 未提供 `ids` 參數或格式錯誤。
    *   `404 Not Found`: 請求的部分 ID 在系統中不存在。

---

## 4. 整合指南

... (其餘部分保持不變)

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