# Smart Pomodoro AIoT — 前端 API 技術節點設計草案

> 目的：前端所有 API / WebSocket 串接都以後端現有啟動檔為主，目前後端 port 為 `8080`。未來如果後端 host、port、路由前綴或 API 規格變動，前端只需要改「技術節點」的集中設定，不需要每個頁面到處改。

---

## 一、後端基準來源

目前後端 port 以後端檔案為準：

```text
backend/run.sh
uv run python manage.py runserver 8080
```

```text
backend/dev.sh
uv run python manage.py runserver 0.0.0.0:8080
```

因此前端預設 HTTP API base URL 必須是：

```text
http://localhost:8080
```

WebSocket base URL 必須是：

```text
ws://localhost:8080
```

前端不得自行改成 `8000` 或跟著前端 Vite port `5500` 走。

---

## 二、技術節點定義

這裡的「技術節點」指的是前端和後端之間的集中介面層，建議放在：

```text
frontend/src/config/apiConfig.js
frontend/src/services/api.js
frontend/src/services/authApi.js
frontend/src/services/deviceApi.js
frontend/src/services/userApi.js
frontend/src/services/pomodoroApi.js
frontend/src/services/fileApi.js
```

各頁面元件不直接寫：

```js
fetch("http://localhost:8080/devices/")
```

而是統一呼叫：

```js
deviceApi.list()
deviceApi.create(payload)
authApi.login(payload)
userApi.update(userId, payload)
```

這樣之後後端端口、路由、Header、回傳格式變動時，只改 `config` 或 `services`，不用進每個 React page 改。

---

## 三、API Base URL 集中設定

建議新增：

```text
frontend/src/config/apiConfig.js
```

內容概念：

```js
export const API_CONFIG = {
  httpBaseUrl: import.meta.env.VITE_API_BASE_URL || "http://localhost:8080",
  wsBaseUrl: import.meta.env.VITE_WS_BASE_URL || "ws://localhost:8080",
};
```

可選擇建立：

```text
frontend/.env.example
```

內容：

```env
VITE_API_BASE_URL=http://localhost:8080
VITE_WS_BASE_URL=ws://localhost:8080
```

注意：即使使用 `.env`，預設值仍然要是後端檔案目前定義的 `8080`。

---

## 四、目前後端已存在的 API 節點

依目前後端路由，前端可集中整理如下。

### 1. Auth API

檔案建議：

```text
frontend/src/services/authApi.js
```

方法：

```text
authApi.login(payload)
authApi.register(payload)
authApi.logout()
```

對應後端：

```text
POST /accounts/login/
POST /accounts/register/
POST /accounts/logout/
```

### 2. User API

檔案建議：

```text
frontend/src/services/userApi.js
```

方法：

```text
userApi.get(userId)
userApi.update(userId, payload)
userApi.delete(userId)
userApi.check(userIdOrEmail)
```

對應後端：

```text
GET /accounts/users/<user_id>/
PUT /accounts/users/<user_id>/
DELETE /accounts/users/<user_id>/
GET /accounts/users/check/<user_id_or_email>/
```

### 3. Device API

檔案建議：

```text
frontend/src/services/deviceApi.js
```

方法：

```text
deviceApi.list(params)
deviceApi.create(payload)
deviceApi.update(deviceId, payload)
deviceApi.delete(deviceId)
deviceApi.getBroadcastStatus()
deviceApi.setBroadcast(action)
deviceApi.createPairingSocket()
```

對應後端：

```text
GET /devices/
POST /devices/
PATCH /devices/<device_id>/
DELETE /devices/<device_id>/
GET /devices/broadcast/
POST /devices/broadcast/
ws://localhost:8080/devices/ws/pairing/
```

### 4. File API

檔案建議：

```text
frontend/src/services/fileApi.js
```

方法：

```text
fileApi.uploadImages(files, purpose)
fileApi.deleteImages(ids)
```

對應後端：

```text
POST /filesmanage/images/
DELETE /filesmanage/images/?ids=1,2,3
```

上傳欄位：

```text
files: File[]
purpose: USER_PROFILE
```

### 5. Pomodoro API

檔案建議：

```text
frontend/src/services/pomodoroApi.js
```

目前狀態：

```text
backend/pomodoros/urls.py 已存在
但 backend/smart_pomodoro/urls.py 目前尚未 include pomodoros.urls
```

因此前端可以先保留技術節點，但必須標記為「後端未掛主路由，暫不可正式呼叫」。

未來對應：

```text
GET /pomodoros/
POST /pomodoros/
GET /pomodoros/<id>/
PATCH /pomodoros/<id>/
DELETE /pomodoros/<id>/
GET /pomodoros/tags/
```

---

## 五、統一請求函式規範

建議 `apiFetch` 負責：

```text
1. 自動拼接 httpBaseUrl
2. 自動加入 Authorization: Token <Knox token>
3. 自動處理 JSON / FormData
4. 統一處理 401 / 403，清除 token 並導回 /login
5. 統一整理錯誤訊息
```

概念：

```js
export async function apiFetch(path, options = {}) {
  const token = localStorage.getItem("smartPomodoroToken");
  const headers = new Headers(options.headers || {});

  if (token) headers.set("Authorization", `Token ${token}`);
  if (!(options.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(`${API_CONFIG.httpBaseUrl}${path}`, {
    ...options,
    headers,
  });

  // 統一處理 response...
}
```

---

## 六、WebSocket 統一規範

WebSocket 不使用前端網址的 `window.location.host` 當後端 host。

錯誤示範：

```js
const wsUrl = `ws://${window.location.host}/devices/ws/pairing/`;
```

如果前端跑在 `localhost:5500`，這會錯連到：

```text
ws://localhost:5500/devices/ws/pairing/
```

正確方式：

```js
const wsUrl = `${API_CONFIG.wsBaseUrl}/devices/ws/pairing/`;
```

目前固定為：

```text
ws://localhost:8080/devices/ws/pairing/
```

---

## 七、頁面如何使用技術節點

### 登入 / 註冊頁

React page 不直接 fetch：

```js
await authApi.login({ username, password });
await authApi.register({ user_id, username, email, password });
```

### 儀表板

```js
const devices = await deviceApi.list();
const user = await userApi.get(userId);
```

`pomodoros` 資料暫時保留 fallback，等後端掛上主路由。

### 番茄鐘

```js
const devices = await deviceApi.list();
```

Camera / Pomodoros 狀態從 `devices` 裡依 `device_type` 篩選。

### 裝置管理 / 配對

```js
await deviceApi.getBroadcastStatus();
await deviceApi.setBroadcast("start");
const socket = deviceApi.createPairingSocket();
await deviceApi.create(payload);
```

### 個人設定

```js
const user = await userApi.get(userId);
const uploadResult = await fileApi.uploadImages(files, "USER_PROFILE");
await userApi.update(userId, payload);
```

### 歷史 / AI 報告

先使用：

```js
pomodoroApi.isAvailable === false
```

畫面提示：

```text
後端 /pomodoros/ 尚未掛到主路由，暫時顯示本機暫存資料。
```

等後端掛上後再切換：

```js
await pomodoroApi.list();
await pomodoroApi.getReport(id);
```

---

## 八、未來後端變動時的修改範圍

### 情境 1：後端 port 從 8080 改成 8000

只改：

```text
frontend/.env
VITE_API_BASE_URL=http://localhost:8000
VITE_WS_BASE_URL=ws://localhost:8000
```

或改：

```text
frontend/src/config/apiConfig.js
```

不需要改各頁面。

### 情境 2：後端新增 `/api/` 前綴

只改 service 層 endpoint 或 endpoint map：

```js
AUTH_ENDPOINTS.login = "/api/accounts/login/";
```

不需要改 page component。

### 情境 3：後端把 `is_active` 改成 `is_online`

只改：

```text
frontend/src/services/deviceApi.js
```

在 service 層 normalize：

```js
isOnline: device.is_online ?? device.is_active
```

頁面永遠讀：

```js
device.isOnline
```

---

## 九、建議下一步

如果這份設計確認 OK，下一步再正式調整 React 前端結構：

```text
frontend/src/config/apiConfig.js
frontend/src/services/authApi.js
frontend/src/services/userApi.js
frontend/src/services/deviceApi.js
frontend/src/services/fileApi.js
frontend/src/services/pomodoroApi.js
```

並把目前各 React page 裡直接呼叫 `apiFetch("/devices/")` 的地方，改成呼叫對應 service。
