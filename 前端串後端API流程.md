# Smart Pomodoro AIoT — 前端串後端 API 整體流程

> 依據目前現有文件與程式碼整理：`前端架構.md`、`開發規範.md`、`frontend/*.html`、`frontend/scripts/*.js`、`backend/*/urls.py`、`backend/*/views.py`、`backend/*/serializers.py`。

---

## 一、目前頁面與後端端點對照

| 前端頁面 | 目前靜態檔 | 需求路由概念 | 主要後端模組 |
| --- | --- | --- | --- |
| 登入 | `frontend/index.html` | `/login` | `accounts` |
| 註冊 | `frontend/index.html#register` / `frontend/register.html` | `/register` | `accounts`、`filesmanage` |
| 儀表板 | `frontend/dashboard.html` | `/dashboard` | `accounts`、`devices`、`pomodoros` |
| 番茄鐘 | `frontend/console.html` | `/session` | `devices`、`pomodoros`、WebSocket |
| 裝置管理 | `frontend/devices.html` | `/devices` | `devices`、WebSocket |
| 歷史紀錄 | `frontend/history.html` | `/history` | `pomodoros` |
| AI 分析報告 | `frontend/report.html` | `/report` | `pomodoros`，未來 AI report endpoint |
| 個人設定 | `frontend/settings.html` | `/settings` | `accounts`、`filesmanage` |

後端目前 HTTP 路由掛載狀態：

| 後端入口 | 狀態 |
| --- | --- |
| `/accounts/` | 已掛載於 `backend/smart_pomodoro/urls.py` |
| `/filesmanage/` | 已掛載於 `backend/smart_pomodoro/urls.py` |
| `/devices/` | 已掛載於 `backend/smart_pomodoro/urls.py` |
| `/pomodoros/` | `backend/pomodoros/urls.py` 已存在，但目前尚未掛到 `backend/smart_pomodoro/urls.py` |
| `ws://<host>/devices/ws/pairing/` | 已掛到 `backend/smart_pomodoro/asgi.py` |
| `ws://<host>/pomodoros/ws/timer/` | `backend/pomodoros/routing.py` 已存在，但目前尚未掛到 ASGI |

---

## 二、全域 API 串接規範

### 1. API Base URL

目前後端不是 `/api/...` 前綴，而是直接使用：

```text
/accounts/
/filesmanage/
/devices/
/pomodoros/    # 後端入口需補掛
```

前端建議新增共用設定，例如 `frontend/scripts/api.js`：

```js
const API_BASE_URL = window.API_BASE_URL || "";
```

若前後端同 host，`API_BASE_URL` 留空即可。若前端獨立部署，再改成：

```js
const API_BASE_URL = "http://127.0.0.1:8000";
```

### 2. Token 存放

登入 / 註冊成功後後端會回傳 Knox token，前端統一存：

```text
localStorage.smartPomodoroToken
localStorage.smartPomodoroUser
localStorage.smartPomodoroTokenExpiry
```

需要登入的 API 統一加 Header：

```http
Authorization: Token <Knox token>
Content-Type: application/json
```

上傳圖片時使用 `FormData`，不要手動設定 `Content-Type`。

### 3. 通用請求流程

```text
頁面載入
  -> 檢查是否需要登入
  -> 從 localStorage 取 token / user
  -> fetch 後端 API
  -> 2xx：渲染畫面
  -> 401 / 403：清除 token，導回 index.html
  -> 400 / 404 / 500：顯示錯誤提示，不直接跳頁
```

### 4. 建議共用函式

```js
async function apiFetch(path, options = {}) {
    const token = localStorage.getItem("smartPomodoroToken");
    const headers = new Headers(options.headers || {});

    if (token) headers.set("Authorization", `Token ${token}`);
    if (!(options.body instanceof FormData)) headers.set("Content-Type", "application/json");

    const response = await fetch(`${API_BASE_URL}${path}`, { ...options, headers });
    const data = await response.json().catch(() => null);

    if (response.status === 401 || response.status === 403) {
        localStorage.removeItem("smartPomodoroToken");
        localStorage.removeItem("smartPomodoroUser");
        window.location.href = "index.html";
        return null;
    }

    if (!response.ok) {
        throw new Error(data?.detail || data?.error || data?.message || "API 請求失敗");
    }

    return data;
}
```

---

## 三、登入 / 註冊 / 忘記密碼流程

前端頁面：`frontend/index.html`

目前 UI 設計：

```text
登入卡片
  -> 點「註冊」：彈出註冊 modal
  -> 點「忘記密碼」：彈出忘記密碼 modal
```

### 登入

後端現有 endpoint：

```http
POST /accounts/login/
```

送出資料：

```json
{
  "username": "user_id 或 email",
  "password": "使用者密碼"
}
```

成功回傳：

```json
{
  "expiry": "2026-03-26T00:00:00Z",
  "token": "<Knox token>",
  "user": {
    "user_id": "john123",
    "username": "John",
    "email": "john@example.com",
    "profile_picture": "/media/uploads/avatar.png",
    "is_staff": false,
    "is_active": true,
    "permissions": []
  }
}
```

前端處理：

```text
儲存 token / user / expiry
-> window.location.href = "dashboard.html"
```

注意：目前 `frontend/scripts/auth.js` 使用的是 `/api/auth/login`，需改成 `/accounts/login/`。

### 註冊

後端現有 endpoint：

```http
POST /accounts/register/
```

送出資料：

```json
{
  "user_id": "john123",
  "username": "John",
  "email": "john@example.com",
  "password": "securepassword123",
  "profile_picture_id": 12
}
```

其中 `email`、`profile_picture_id` 可選；若有頭像，先走圖片上傳流程。

成功回傳：

```json
{
  "user": {
    "user_id": "john123",
    "username": "John",
    "email": "john@example.com",
    "profile_picture": "/media/uploads/avatar.png",
    "is_staff": false,
    "is_active": true,
    "permissions": []
  },
  "token": "<Knox token>"
}
```

前端處理：

```text
儲存 token / user
-> window.location.href = "dashboard.html"
```

注意：目前 `frontend/scripts/auth.js` 使用的是 `/api/auth/register`，需改成 `/accounts/register/`。

### 頭像上傳

後端現有 endpoint：

```http
POST /filesmanage/images/
```

送出 `FormData`：

```text
files: <File>
purpose: USER_PROFILE
```

成功回傳：

```json
{
  "images_urls": ["/media/uploads/avatar.png"],
  "images_pk": [12]
}
```

前端處理：

```text
取 images_pk[0]
-> 填入註冊 / 個人設定資料的 profile_picture_id
-> 再送 /accounts/register/ 或 /accounts/users/<user_id>/
```

### 忘記密碼

目前後端未看到忘記密碼 endpoint。前端 modal 可保留，但正式串接前需後端新增：

```http
POST /accounts/password/forgot/
```

建議送出資料：

```json
{
  "email": "john@example.com"
}
```

建議成功回傳：

```json
{
  "message": "重設密碼連結已寄出"
}
```

---

## 四、儀表板流程

前端頁面：`frontend/dashboard.html`  
目前腳本：`frontend/scripts/app.js`、`frontend/scripts/global.js`

目前狀態：多數統計資料由 `localStorage` 計算，後續需改為後端資料來源。

### 4. 頁面載入流程

```text
dashboard.html 載入
  -> 檢查 token
  -> GET /accounts/users/<user_id>/
  -> GET /devices/
  -> GET /pomodoros/?user=<user_id>&ordering=-start_time
  -> 用 pomodoros 統計今日專注時間、今日完成數、近 7 天趨勢
  -> 用 devices 統計連線裝置數
```

### API

| 動作 | 方法 | Endpoint | 備註 |
| --- | --- | --- | --- |
| 取得使用者資訊 | `GET` | `/accounts/users/<user_id>/` | 已存在 |
| 取得裝置列表 | `GET` | `/devices/` | 已存在，需 Token |
| 取得番茄鐘紀錄 | `GET` | `/pomodoros/` | `pomodoros` 尚未掛到根路由 |

注意：目前 `DeviceSerializer` 欄位只有 `id`、`device_name`、`device_type`、`owner`、`is_active`，若儀表板要顯示線上數量，後端需補出 `is_online`。

---

## 五、番茄鐘頁流程

前端頁面：`frontend/console.html`  
目前腳本：`frontend/scripts/timer.js`、`frontend/scripts/global.js`

目前 UI 已有兩個裝置連線模塊：

```text
Camera 連線狀態
Pomodoros 連線狀態
```

### 5. 頁面載入流程

```text
console.html 載入
  -> 檢查 token
  -> GET /devices/?device_type=camera
  -> GET /devices/?device_type=pomodoro
  -> 渲染 Camera / Pomodoros 連線狀態
  -> 建立 ws://<host>/pomodoros/ws/timer/ 連線
  -> 接收目前 Session 狀態
  -> 使用者按開始 / 暫停 / 重置
  -> 透過 WebSocket 送出控制命令
  -> Session 結束後 POST /pomodoros/ 建立紀錄，或由後端 WS consumer 自動保存
```

### 裝置狀態 API

目前可先使用：

```http
GET /devices/?device_type=camera
GET /devices/?device_type=pomodoro
```

但要支援 `is_online`，後端需確認：

```text
Device model 是否包含 is_online
DeviceSerializer 是否輸出 is_online
前端使用 is_online 更新 badge：已連線 / 未連線
```

### 番茄鐘 WebSocket

後端已存在：

```text
backend/pomodoros/routing.py
ws://<host>/pomodoros/ws/timer/
```

但目前 `backend/smart_pomodoro/asgi.py` 尚未把 `pomodoros.routing.websocket_urlpatterns` 串進去，需補：

```python
import pomodoros.routing

devices.routing.websocket_urlpatterns
+ pomodoros.routing.websocket_urlpatterns
```

### 番茄鐘紀錄 API

`backend/pomodoros/urls.py` 已定義 ViewSet：

```http
GET /pomodoros/
POST /pomodoros/
GET /pomodoros/<id>/
PUT /pomodoros/<id>/
PATCH /pomodoros/<id>/
DELETE /pomodoros/<id>/
GET /pomodoros/tags/
POST /pomodoros/tags/
```

但目前 `backend/smart_pomodoro/urls.py` 尚未掛：

```python
path("pomodoros/", include("pomodoros.urls"))
```

建立紀錄建議 payload：

```json
{
  "device": "esp32abc123",
  "camera": "cameraabc123",
  "end_time": "2026-04-14T10:30:00+08:00",
  "history": [
    { "time": 1773886625.6098866, "change": [0, 1], "msg": "開始專注", "note": null }
  ],
  "tags": ["工作", "AIoT"],
  "summary": "完成一輪專注",
  "is_completed": true
}
```

---

## 六、裝置管理流程

前端頁面：`frontend/devices.html`  
目前腳本：`frontend/scripts/devices.js`

目前狀態：前端使用 `localStorage` 模擬裝置列表，且 `fetch('/api/connect/')` 不是目前後端既有端點。

### 6. 頁面載入流程

```text
devices.html 載入
  -> 檢查 token
  -> GET /devices/
  -> 渲染已配對裝置列表
  -> 點新增 / 配對
  -> 開啟配對 modal
  -> GET /devices/broadcast/ 查詢廣播狀態
  -> POST /devices/broadcast/ { action: "start" }
  -> 連 ws://<host>/devices/ws/pairing/
  -> 收到裝置資料後顯示「新增」
  -> POST /devices/ 建立裝置
  -> 成功後重新 GET /devices/
```

### 裝置 CRUD API

| 動作 | 方法 | Endpoint |
| --- | --- | --- |
| 列表 | `GET` | `/devices/` |
| 新增 | `POST` | `/devices/` |
| 單筆 | `GET` | `/devices/<device_id>/` |
| 更新 | `PATCH` 或 `PUT` | `/devices/<device_id>/` |
| 刪除 | `DELETE` | `/devices/<device_id>/` |
| 廣播狀態 | `GET` | `/devices/broadcast/` |
| 啟動廣播 | `POST` | `/devices/broadcast/` body: `{ "action": "start" }` |
| 停止廣播 | `POST` | `/devices/broadcast/` body: `{ "action": "stop" }` |

### 配對 WebSocket

```text
ws://<host>/devices/ws/pairing/
```

接收資料：

```json
{
  "ip": "192.168.1.105",
  "chip_id": "abc123ef",
  "device_type": "pomodoro",
  "device_name": "My ESP32"
}
```

新增裝置 payload：

```json
{
  "id": "abc123ef",
  "device_name": "My ESP32",
  "device_type": "pomodoro",
  "is_active": true
}
```

新增成功回傳會包含 `key`，此 key 只在新增時回傳一次，前端應在配對成功視窗顯示給使用者確認。

---

## 七、歷史紀錄流程

前端頁面：`frontend/history.html`  
目前腳本：`frontend/scripts/history.js`

目前狀態：統計資料由 `localStorage` 產生，後續應改為 `pomodoros` API。

### 7. 頁面載入流程

```text
history.html 載入
  -> 檢查 token
  -> 讀取目前篩選 range：週 / 月 / 年
  -> GET /pomodoros/?start_time_after=...&start_time_before=...
  -> 渲染統計卡片
  -> 渲染時間分布圖、效率雷達圖、Session 列表
  -> 使用者修改標籤 / 摘要 / note
  -> PATCH /pomodoros/<id>/
  -> 使用者刪除紀錄
  -> DELETE /pomodoros/<id>/
```

### 7. API

| 動作 | 方法 | Endpoint |
| --- | --- | --- |
| 查詢歷史 | `GET` | `/pomodoros/` |
| 查詢單筆 | `GET` | `/pomodoros/<id>/` |
| 更新標籤 / 摘要 / history note | `PATCH` | `/pomodoros/<id>/` |
| 刪除紀錄 | `DELETE` | `/pomodoros/<id>/` |
| 取得標籤列表 | `GET` | `/pomodoros/tags/` |

注意：目前 `PomodoroFilter` 需確認支援哪些 query 參數；若要做完整週/月/年篩選，後端需要支援時間範圍查詢。

---

## 八、AI 分析報告流程

前端頁面：`frontend/report.html`  
目前腳本：`frontend/scripts/report.js`

目前狀態：圖表與文案為前端靜態展示，尚未看到後端 AI report endpoint。

### 建議頁面流程

```text
report.html 載入
  -> 檢查 token
  -> 從 URL query 讀取 pomodoro_id，例如 report.html?pomodoro_id=1
  -> GET /pomodoros/<id>/
  -> 若後端有分析結果：GET /pomodoros/<id>/report/
  -> 渲染疲勞事件、姿勢分數、AI 建議
  -> 若尚未生成：顯示「分析中」或「尚無報告」
```

### 目前可用 API

```http
GET /pomodoros/<id>/
```

### 建議後端補充

```http
GET /pomodoros/<id>/report/
POST /pomodoros/<id>/report/generate/
```

建議回傳：

```json
{
  "pomodoro_id": 1,
  "fatigue_events": [],
  "posture_score": 86,
  "focus_score": 78,
  "summary": "本輪專注穩定，建議下一輪休息 5 分鐘。",
  "created_at": "2026-04-14T10:40:00+08:00"
}
```

---

## 九、個人設定流程

前端頁面：`frontend/settings.html`  
目前腳本：`frontend/scripts/settings.js`、`frontend/scripts/global.js`

目前狀態：個人資料、番茄鐘設定、主題設定多數存在 `localStorage`。

### 9. 頁面載入流程

```text
settings.html 載入
  -> 檢查 token
  -> 從 smartPomodoroUser 取 user_id
  -> GET /accounts/users/<user_id>/
  -> 渲染 username / email / profile_picture
  -> 點更換頭像
  -> POST /filesmanage/images/
  -> 點儲存個人資料
  -> PUT /accounts/users/<user_id>/
  -> 點刪除帳號
  -> DELETE /accounts/users/<user_id>/
  -> 成功後清 token，導回 index.html
```

### 個人資料 API

| 動作 | 方法 | Endpoint |
| --- | --- | --- |
| 取得個人資料 | `GET` | `/accounts/users/<user_id>/` |
| 更新個人資料 / 密碼 / 頭像 | `PUT` | `/accounts/users/<user_id>/` |
| 刪除帳號 | `DELETE` | `/accounts/users/<user_id>/` |
| 上傳頭像 | `POST` | `/filesmanage/images/` |

更新 payload 範例：

```json
{
  "user_id": "john123",
  "username": "John",
  "email": "john@example.com",
  "password": "newSecurePassword123",
  "profile_picture_id": 12
}
```

番茄鐘偏好設定目前後端未看到專用 endpoint，可暫留 `localStorage`：

```text
pomodoroWorkMinutes
pomodoroShortBreakMinutes
pomodoroLongBreakMinutes
pomodoroDailyTarget
appTheme
```

若要後端同步，建議未來新增：

```http
GET /accounts/users/<user_id>/preferences/
PUT /accounts/users/<user_id>/preferences/
```

---

## 十、登出流程

所有登入後頁面的側欄或設定頁應提供登出動作：

```http
POST /accounts/logout/
Authorization: Token <Knox token>
```

成功後：

```text
移除 smartPomodoroToken
移除 smartPomodoroUser
移除 smartPomodoroTokenExpiry
導回 index.html
```

---

## 十一、目前前後端需校正的地方

1. `frontend/scripts/auth.js` 目前使用 `/api/auth/login`、`/api/auth/register`、`/api/auth/forgot-password`，但現有後端是 `/accounts/login/`、`/accounts/register/`；忘記密碼 endpoint 尚未存在。
2. `frontend/scripts/devices.js` 目前使用 localStorage 和 `/api/connect/`，需改成 `/devices/`、`/devices/broadcast/`、`ws://<host>/devices/ws/pairing/`。
3. `frontend/dashboard.html`、`frontend/history.html`、`frontend/report.html` 目前大多由 localStorage 或靜態資料渲染，需改接 `/pomodoros/`。
4. 後端 `backend/smart_pomodoro/urls.py` 尚未 include `pomodoros.urls`，前端目前無法呼叫 `/pomodoros/`。
5. 後端 `backend/smart_pomodoro/asgi.py` 尚未 include `pomodoros.routing.websocket_urlpatterns`，前端目前無法連 `ws://<host>/pomodoros/ws/timer/`。
6. 前端番茄鐘頁需要 Camera + Pomodoros 的 `is_online`，但目前 `DeviceSerializer` 未輸出 `is_online`；後端需確認 model 與 serializer 欄位。
7. `register.html` 可作為入口跳到 `index.html#register`；`index.html` 是實際登入 / 註冊 / 忘記密碼同頁流程。

---

## 十二、建議實作順序

1. 新增 `frontend/scripts/api.js`，集中處理 `apiFetch`、token、錯誤導頁。
2. 修正 `frontend/scripts/auth.js` endpoint，完成登入 / 註冊 token 儲存與跳轉。
3. 後端補掛 `pomodoros.urls` 與 `pomodoros.routing`。
4. 修正 `devices.js`，改接 `/devices/`、`/devices/broadcast/`、pairing WebSocket。
5. 修正 `console.html` / `timer.js`，接 Camera + Pomodoros 線上狀態與 timer WebSocket。
6. 修正 `dashboard.html` / `app.js`，統計資料改由 `/pomodoros/`、`/devices/` 生成。
7. 修正 `history.html` / `history.js`，歷史圖表改由 `/pomodoros/` 生成。
8. 修正 `settings.html` / `settings.js`，個人資料與頭像改由 `/accounts/users/<user_id>/`、`/filesmanage/images/` 同步。
9. `report.html` 等後端 AI report endpoint 後再串正式資料。
