# Accounts 應用 (用戶與授權管理系統)

`accounts` 模組是基於 Django REST Framework 開發的定制化用戶與認證管理系統。它擴展了 Django 預設的使用者模型，並結合了 Django REST Knox 提供更安全、更靈活的 Token 身份驗證機制。

本模組支援使用自定義的 `user_id` 作為唯一標識，並且提供開箱即用的多欄位登入支援 (User ID 或 Email 登入)。

---

## 1. 核心機制與架構

### 1.1 自定義用戶模型 (`models.py`)
使用繼承自 `AbstractUser` 的 `User` 模型，以滿足更多元的需求：
*   **字串主鍵**: 強制使用字串欄位 `user_id` 作為主鍵，並加上字元規範檢查 (`^[a-zA-Z0-9]+\Z`，僅限字母與數字)。
*   **多語言名稱**: `username` 欄位支援多語言（如中文），長度可達 150 字，預設與 `user_id` 同步。
*   **外鍵關聯圖片**: `profile_picture` 直接與 `filesmanage` 的 `ImageFile` 關聯，用於管理用戶大頭貼。
*   **生涯統計欄位**: 系統會自動記錄使用者的專注數據：
    *   `total_focus_minutes`: 總累計專注分鐘數。
    *   `current_streak`: 當前連續專注天數。
    *   `longest_streak`: 歷史最高連續天數紀錄。
    *   `last_completed_date`: 最後一次完成番茄鐘的日期。

### 1.2 混合登入驗證 (`backends.py`)
系統提供自定義的 `UseridOrEmailBackend` 認證後端：
*   **登入自由度**: 用戶在登入時可以靈活使用 `user_id` 或 `email` 作為 `username` 參數傳入，系統都能自動識別並驗證密碼。

### 1.3 Knox Token 認證 (`views.py`)
採用 `django-rest-knox` 來取代預設的 DRF Token：
*   支援每位使用者持有多個 Tokens（例如在不同裝置登入）。
*   **安全重試機制**: 針對「達到最大 Token 數量限制」的錯誤，內置自動清理最舊 Token 並重試登入的邏輯。

---

## 2. API 接口使用指南

### 2.1 註冊 (POST)
**Endpoint**: `/api/accounts/register/`
*   **描述**: 新使用者註冊。
*   **Body 參數**:
    *   `user_id` (字串, 必填): 該用戶唯一識別碼（限字母與數字，最大長度20字符）。
    *   `email` (字串, 必填): 電子郵件信箱。
    *   `password` (字串, 必填): 使用者密碼。
    *   `username` (字串, 選填): 顯示名稱，若未填則預設同步自 `user_id`。
    *   `profile_picture_id` (整數, 選填): 透過 `filesmanage` 上傳後取得的大頭貼 ID。
*   **響應 (201 Created)**: 返回 `user` 物件（包含詳細資料與圖片 URL）及 `token`。

### 2.2 登入 (POST)
**Endpoint**: `/api/accounts/login/`
*   **描述**: 使用帳號與密碼取得認證 Token。
*   **Body 參數**:
    *   `username` 或 `id_or_email` (字串, 必填): 可輸入 `user_id` 或 `email`。
    *   `password` (字串, 必填): 密碼。
*   **響應 (200 OK)**: 返回 `expiry` (過期時間)、`token` 以及用戶詳細資料 `user`。

### 2.3 登出 (POST)
**Endpoint**: `/api/accounts/logout/`
*   **描述**: 註銷當前用戶，並將發出請求的 Token 標記失效。需在 Header 帶上授權 Token。

### 2.4 查看/更新/刪除特定用戶
**Endpoints**:
*   `GET /api/accounts/users/{user_id}/`: 查詢指定使用者的詳情，允許任何人訪問。
*   `PUT /api/accounts/users/{user_id}/`: 修改資料（如密碼或大頭貼），僅限本人或系統管理員操作。
*   `DELETE /api/accounts/users/{user_id}/`: 將指定的帳號「軟刪除」（標記 `is_active=False`），僅限本人或系統管理員操作。

### 2.5 使用者列表與檢索 (GET)
**Endpoint**: `/api/accounts/users/`
*   **描述**: 取得所有註冊的使用者清單，並預設帶有分頁機制。
*   **Query 參數** (可選): 可透過 `username`, `user_id`, `email` 進行模糊搜尋 (`icontains`)，並可指定 `page_size`。

### 2.6 帳號有效性檢查 (GET)
**Endpoint**: `/api/accounts/users/check/{user_id_or_email}/`
*   **描述**: 快速檢驗特定的 `user_id` 或 `email` 是否在系統中註冊且處於活躍狀態 (`is_active=True`)。
*   **響應**:
    *   `200 OK`: 帳號存在且活躍。
    *   `403 Forbidden`: 帳號存在但已被停用。
    *   `404 Not Found`: 帳號不存在。

---

## 3. 專案整合與依賴

### 安裝依賴庫
此應用模組依賴 Knox 及相關套件來達成安全認證，可用以下命令確保相關套件安裝完成（本專案統一使用 uv 來管理依賴）：
```bash
uv add django-rest-knox
```

### Django 設定配置 (`settings.py`)
1.  **新增應用**: 確保 `accounts` 與 `knox` 皆被註冊
    ```python
    INSTALLED_APPS = [
        # ...
        'knox',
        'accounts.apps.AccountsConfig',
    ]
    ```
2.  **替換預設的 User 模型**:
    ```python
    AUTH_USER_MODEL = 'accounts.User'
    ```
3.  **掛載自定義後端驗證**:
    ```python
    AUTHENTICATION_BACKENDS = [
        'accounts.backends.UseridOrEmailBackend',
        'django.contrib.auth.backends.ModelBackend',
    ]
    ```
4.  **REST Framework 預設驗證宣告**:
    ```python
    REST_FRAMEWORK = {
        'DEFAULT_AUTHENTICATION_CLASSES': (
            'knox.auth.TokenAuthentication',
        ),
        # ...
    }
    ```
