# 開發進度與分支同步追蹤紀錄 (Local Only)

> [!NOTE]
> 本文件僅存在於本地環境。為了保持文件整潔，所有的代碼變動細節皆已「摺疊」。
> 請點擊日期下方的 **「🔍 點擊展開代碼變動詳情」** 來查看具體修改內容。

## 📅 2026-04-22 22:28:20 +0800
- **訊息**: 更新demo、系統啟動手冊、API開發清單、自動追蹤機制
- **Commit ID**: `adfe928`
<details>
<summary>🔍 點擊展開代碼變動詳情 (Diff)</summary>

```diff
[已省略超長初始紀錄以節省空間]
- 移除全系統 AI 分析入口
- 新增分支同步強制規範
- 建立 API 串接開發任務清單
- 啟用 Commit 自動日誌腳本
```
</details>

---

## 📅 歷史追蹤
*(後續每次 Commit 將會由腳本自動在此處生成摺疊式紀錄)*

## 📅 2026-04-22 22:51:08 +0800
- **訊息**: 分類 後端已串接資料夾 優化自動開發紀錄內容 番茄鐘demo 增加cam板塊
- **Commit ID**: `cadc7a2`
<details>
<summary>📁 查看修改的檔案清單 (點擊展開內容)</summary>

    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/demo/console.html</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/demo/console.html frontend/demo/console.html
index ac0e107..7e870ea 100644
--- frontend/demo/console.html
+++ frontend/demo/console.html
@@ -90,9 +90,7 @@
             </div>
 
             <div class="timer-controls">
-                <button class="btn-icon bg-white outline-muted" id="playBtn" title="播放"><i class="fa-solid fa-play"></i></button>
                 <button class="btn-primary btn-large" id="mainActionBtn">開始專注</button>
-                <button class="btn-icon bg-blue text-white" id="resetBtn" title="重置"><i class="fa-solid fa-rotate-right"></i></button>
             </div>
 
             <div class="settings-cards">
@@ -106,10 +104,24 @@
                             <div class="setting-content">
                                 <p class="setting-label">Pomodoros 連線狀態</p>
                                 <h3 class="device-status-name">ESP32 Pomodoros</h3>
-                                <p class="device-status-meta" id="pomodoros-online-detail">等待 is_online API 回應</p>
+                                <p class="device-status-meta" id="pomodoros-online-detail">已連線至智慧盒</p>
                             </div>
                             <div class="setting-status">
-                                <span class="badge badge-gray" id="pomodoros-online-status">未連線</span>
+                                <span class="badge badge-green" id="pomodoros-online-status">已連線</span>
+                            </div>
+                        </div>
+                    </div>
+
+                    <div class="card setting-card device-status-card" id="cam-device-card">
+                        <div class="setting-layout">
+                            <div class="setting-icon text-gray"><i class="fa-solid fa-camera"></i></div>
+                            <div class="setting-content">
+                                <p class="setting-label">CAM 連線狀態</p>
+                                <h3 class="device-status-name">AI Vision Cam</h3>
+                                <p class="device-status-meta" id="cam-online-detail">攝影機運行正常</p>
+                            </div>
+                            <div class="setting-status">
+                                <span class="badge badge-green" id="cam-online-status">已連線</span>
                             </div>
                         </div>
                     </div>
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/demo/scripts/timer.js</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/demo/scripts/timer.js frontend/demo/scripts/timer.js
index 5910b9c..07fa793 100644
--- frontend/demo/scripts/timer.js
+++ frontend/demo/scripts/timer.js
@@ -30,6 +30,14 @@ document.addEventListener('DOMContentLoaded', () => {
             pomodoroBadge.className = 'badge badge-green';
             pomodoroDetail.textContent = `工作桌 ESP32 番茄鐘 (ID: ESP32-9A4B)`;
         }
+
+        const camBadge = document.getElementById(`cam-online-status`);
+        const camDetail = document.getElementById(`cam-online-detail`);
+        if (camBadge && camDetail) {
+            camBadge.textContent = '已連線';
+            camBadge.className = 'badge badge-green';
+            camDetail.textContent = `AI Vision 攝影機 (ID: CAM-7F22)`;
+        }
     }
 
     function updateTimerUI() {
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/App.jsx</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/App.jsx frontend/src/App.jsx
index 38614ba..9aadd2d 100644
--- frontend/src/App.jsx
+++ frontend/src/App.jsx
@@ -1,13 +1,12 @@
 import { Navigate, Route, Routes } from "react-router-dom";
 import AppLayout from "./components/AppLayout.jsx";
 import ProtectedRoute from "./components/ProtectedRoute.jsx";
-import DashboardPage from "./pages/DashboardPage.jsx";
-import DevicesPage from "./pages/DevicesPage.jsx";
-import HistoryPage from "./pages/HistoryPage.jsx";
-import LoginPage from "./pages/LoginPage.jsx";
-
-import SessionPage from "./pages/SessionPage.jsx";
-import SettingsPage from "./pages/SettingsPage.jsx";
+import LoginPage from "./features/auth/LoginPage.jsx";
+import DashboardPage from "./features/devices/DashboardPage.jsx";
+import DevicesPage from "./features/devices/DevicesPage.jsx";
+import SessionPage from "./features/devices/SessionPage.jsx";
+import HistoryPage from "./features/pomodoro/HistoryPage.jsx";
+import SettingsPage from "./features/users/SettingsPage.jsx";
 
 export default function App() {
   return (
@@ -22,7 +21,6 @@ export default function App() {
           <Route path="/devices" element={<DevicesPage />} />
           <Route path="/pairing" element={<DevicesPage />} />
           <Route path="/history" element={<HistoryPage />} />
-
           <Route path="/settings" element={<SettingsPage />} />
         </Route>
       </Route>
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/features/auth/LoginPage.jsx</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/features/auth/LoginPage.jsx frontend/src/features/auth/LoginPage.jsx
new file mode 100644
index 0000000..8d9d0ad
--- /dev/null
+++ frontend/src/features/auth/LoginPage.jsx
@@ -0,0 +1,214 @@
+// 後端路由: POST /accounts/login/  POST /accounts/register/
+import { useEffect, useState } from "react";
+import { useNavigate } from "react-router-dom";
+import { useAuth } from "../../state/AuthContext.jsx";
+
+function stringifyErrorData(data) {
+  if (!data) return "";
+  if (typeof data === "string") return data;
+  if (Array.isArray(data)) return data.map(stringifyErrorData).join(" ");
+  if (typeof data === "object") return Object.values(data).map(stringifyErrorData).join(" ");
+  return String(data);
+}
+
+function getLoginErrorMessage(error) {
+  const source = `${error?.message || ""} ${stringifyErrorData(error?.data)}`.toLowerCase();
+
+  if (
+    source.includes("password") ||
+    source.includes("密碼") ||
+    source.includes("incorrect password") ||
+    source.includes("wrong password")
+  ) {
+    return "帳號密碼輸入錯誤，請確認密碼或使用忘記密碼。";
+  }
+
+  if (
+    source.includes("not found") ||
+    source.includes("does not exist") ||
+    source.includes("not registered") ||
+    source.includes("no active account") ||
+    source.includes("未註冊") ||
+    source.includes("不存在") ||
+    source.includes("找不到")
+  ) {
+    return "您尚未註冊，請先建立帳號。";
+  }
+
+  if (
+    error?.status === 400 ||
+    error?.status === 401 ||
+    source.includes("unable to log in") ||
+    source.includes("provided credentials") ||
+    source.includes("credentials")
+  ) {
+    return "您未註冊或是帳號密碼輸入錯誤。";
+  }
+
+  return error?.message || "登入失敗";
+}
+
+export default function LoginPage({ initialPanel = "login" }) {
+  const navigate = useNavigate();
+  const { isAuthenticated, login, register } = useAuth();
+  const [panel, setPanel] = useState(initialPanel);
+  const [message, setMessage] = useState("");
+  const [isError, setIsError] = useState(false);
+  const [loading, setLoading] = useState(false);
+
+  useEffect(() => {
+    setPanel(initialPanel);
+  }, [initialPanel]);
+
+  useEffect(() => {
+    setMessage("");
+    setIsError(false);
+    setLoading(false);
+  }, [panel]);
+
+  useEffect(() => {
+    if (isAuthenticated) navigate("/dashboard", { replace: true });
+  }, [isAuthenticated, navigate]);
+
+  function showMessage(text, error = false) {
+    setMessage(text);
+    setIsError(error);
+  }
+
+  function switchPanel(nextPanel) {
+    setPanel(nextPanel);
+    setMessage("");
+    setIsError(false);
+    setLoading(false);
+  }
+
+  async function handleLogin(event) {
+    event.preventDefault();
+    const form = new FormData(event.currentTarget);
+    setLoading(true);
+    setIsError(false);
+    showMessage("登入中...");
+    try {
+      await login({
+        id_or_email: form.get("id_or_email"),
+        password: form.get("password"),
+      });
+      showMessage("登入成功，正在前往儀表板。");
+      navigate("/dashboard");
+    } catch (error) {
+      showMessage(getLoginErrorMessage(error), true);
+    } finally {
+      setLoading(false);
+    }
+  }
+
+  async function handleRegister(event) {
+    event.preventDefault();
+    const form = new FormData(event.currentTarget);
+    setLoading(true);
+    setIsError(false);
+    showMessage("建立帳號中...");
+    try {
+      await register({
+        user_id: form.get("user_id"),
+        username: form.get("username"),
+        email: form.get("email"),
+        password: form.get("password"),
+      });
+      showMessage("註冊成功，正在前往儀表板。");
+      navigate("/dashboard");
+    } catch (error) {
+      showMessage(error.message || "註冊失敗", true);
+    } finally {
+      setLoading(false);
+    }
+  }
+
+  return (
+    <main className="auth-page">
+      <section className="auth-intro">
+        <div className="logo-icon auth-logo"><i className="fa-solid fa-stopwatch" /></div>
+        <p className="auth-kicker">Smart Pomodoro AIoT</p>
+        <h1>開始今天的專注節奏</h1>
+        <p>登入後同步番茄鐘、IoT 裝置與專注紀錄。</p>
+      </section>
+
+      <section className="auth-forms" aria-label="登入與註冊">
+        {panel === "login" && (
+          <form className="auth-form auth-login-card" onSubmit={handleLogin}>
+            <div className="auth-form-header">
+              <h2>登入</h2>
+              <p>使用既有帳號回到工作台。</p>
+            </div>
+            <label>
+              帳號 或 Email
+              <input type="text" name="id_or_email" placeholder="帳號 或 name@example.com" required />
+            </label>
+            <label>
+              密碼
+              <input type="password" name="password" placeholder="輸入密碼" autoComplete="current-password" required />
+            </label>
+            <div className="auth-secondary-actions">
+              <button className="auth-text-button" type="button" onClick={() => switchPanel("register")}>註冊</button>
+              <button className="auth-text-button" type="button" onClick={() => switchPanel("forgot")}>忘記密碼？</button>
+            </div>
+            {message && <p className={`auth-message${isError ? " is-error" : ""}`} role="status">{message}</p>}
+            <button className="btn-primary auth-submit" type="submit" disabled={loading}>登入</button>
+          </form>
+        )}
+
+        {panel === "register" && (
+          <form className="auth-form auth-login-card" onSubmit={handleRegister}>
+            <div className="auth-form-header">
+              <h2>註冊</h2>
+              <p>建立帳號後開始管理專注資料。</p>
+            </div>
+            <label>
+              帳號 (User ID)
+              <input type="text" name="user_id" placeholder="僅限英數，如 john123" pattern="[a-zA-Z0-9]+" maxLength="20" required />
+            </label>
+            <label>
+              顯示名稱
+              <input type="text" name="username" placeholder="請輸入顯示名稱" autoComplete="name" required />
+            </label>
+            <label>
+              Email
+              <input type="email" name="email" placeholder="name@example.com" autoComplete="email" required />
+            </label>
+            <label>
+              密碼
+              <input type="password" name="password" placeholder="至少 8 個字元" autoComplete="new-password" minLength="8" required />
+            </label>
+            <div className="auth-secondary-actions">
+              <button className="auth-text-button" type="button" onClick={() => switchPanel("login")}>回到登入</button>
+            </div>
+            {message && <p className={`auth-message${isError ? " is-error" : ""}`} role="status">{message}</p>}
+            <button className="btn-primary auth-submit" type="submit" disabled={loading}>建立帳號</button>
+          </form>
+        )}
+
+        {panel === "forgot" && (
+          <form className="auth-form auth-login-card" onSubmit={(event) => {
+            event.preventDefault();
+            setIsError(false);
+            showMessage("後端目前尚未提供忘記密碼 API，暫時無法送出。", true);
+          }}>
+            <div className="auth-form-header">
+              <h2>忘記密碼</h2>
+              <p>輸入註冊 Email，系統會寄送重設密碼連結。</p>
+            </div>
+            <label>
+              Email
+              <input type="email" name="email" placeholder="name@example.com" autoComplete="email" required />
+            </label>
+            <div className="auth-secondary-actions">
+              <button className="auth-text-button" type="button" onClick={() => switchPanel("login")}>回到登入</button>
+            </div>
+            {message && <p className={`auth-message${isError ? " is-error" : ""}`} role="status">{message}</p>}
+            <button className="btn-primary auth-submit" type="submit">寄送重設連結</button>
+          </form>
+        )}
+      </section>
+    </main>
+  );
+}
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/features/auth/authApi.js</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/features/auth/authApi.js frontend/src/features/auth/authApi.js
new file mode 100644
index 0000000..f518dac
--- /dev/null
+++ frontend/src/features/auth/authApi.js
@@ -0,0 +1,47 @@
+// 後端路由: /accounts/login/  /accounts/register/  /accounts/logout/
+import { apiFetch } from "../../services/api";
+
+function persistAuth(data) {
+  if (!data?.token || !data?.user) {
+    throw new Error("登入回應缺少認證 token 或用戶資訊");
+  }
+
+  localStorage.setItem("smartPomodoroToken", data.token);
+  localStorage.setItem("smartPomodoroUser", JSON.stringify(data.user));
+
+  if (data.expiry) {
+    localStorage.setItem("smartPomodoroTokenExpiry", data.expiry);
+  } else {
+    localStorage.removeItem("smartPomodoroTokenExpiry");
+  }
+}
+
+export const authApi = {
+  async login(payload) {
+    const data = await apiFetch("/accounts/login/", {
+      method: "POST",
+      body: JSON.stringify(payload),
+    });
+    persistAuth(data);
+    return data;
+  },
+
+  async register(payload) {
+    const data = await apiFetch("/accounts/register/", {
+      method: "POST",
+      body: JSON.stringify(payload),
+    });
+    persistAuth(data);
+    return data;
+  },
+
+  async logout() {
+    try {
+      await apiFetch("/accounts/logout/", { method: "POST" });
+    } finally {
+      localStorage.removeItem("smartPomodoroToken");
+      localStorage.removeItem("smartPomodoroUser");
+      localStorage.removeItem("smartPomodoroTokenExpiry");
+    }
+  },
+};
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/features/devices/DashboardPage.jsx</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/features/devices/DashboardPage.jsx frontend/src/features/devices/DashboardPage.jsx
new file mode 100644
index 0000000..1d96ea6
--- /dev/null
+++ frontend/src/features/devices/DashboardPage.jsx
@@ -0,0 +1,104 @@
+// 後端路由: GET /devices/
+import { useEffect, useState } from "react";
+import { useNavigate } from "react-router-dom";
+import PageHeader from "../../components/PageHeader.jsx";
+import { normalizeList } from "../../services/api.js";
+import { deviceApi } from "./deviceApi.js";
+
+function getTarget() {
+  const value = Number(localStorage.getItem("pomodoroDailyTarget") || 8);
+  return Number.isFinite(value) && value > 0 ? value : 8;
+}
+
+export default function DashboardPage() {
+  const navigate = useNavigate();
+  const [devices, setDevices] = useState([]);
+  const [focusMinutes, setFocusMinutes] = useState(0);
+  const completed = Number(localStorage.getItem("completedPomodoros") || 0);
+  const target = getTarget();
+  const progress = Math.min(100, Math.round((completed / target) * 100));
+
+  useEffect(() => {
+    async function load() {
+      try {
+        const data = await deviceApi.list();
+        setDevices(normalizeList(data));
+      } catch {
+        setDevices([]);
+      }
+
+      const todayKey = new Date().toDateString();
+      const seconds = Number(localStorage.getItem(`focus_history_${todayKey}`) || localStorage.getItem("totalFocusSeconds") || 0);
+      setFocusMinutes(Math.round(seconds / 60));
+    }
+
+    load();
+    const timerId = window.setInterval(load, 3000);
+    return () => window.clearInterval(timerId);
+  }, []);
+
+  return (
+    <>
+      <PageHeader title="儀表板" subtitle="歡迎回來，讓我們開始專注吧！" />
+
+      <section className="stat-cards">
+        <div className="card stat-card">
+          <div className="card-header">
+            <h3>今日專注時間</h3>
+            <i className="fa-regular fa-clock icon-green" />
+          </div>
+          <div className="card-value">{Math.floor(focusMinutes / 60)}h {focusMinutes % 60}m</div>
+          <div className="card-footer text-green">今天的節奏正在累積</div>
+        </div>
+
+        <div className="card stat-card">
+          <div className="card-header">
+            <h3>番茄鐘完成進度</h3>
+            <span className="dot-indicator green" />
+          </div>
+          <div className="card-value">{completed}/{target}</div>
+          <div className="progress-bar-container">
+            <div className="progress-bar" style={{ width: `${progress}%` }} />
+          </div>
+          <div className="card-footer text-gray">今日目標：{target} 顆番茄鐘</div>
+        </div>
+
+        <div className="card stat-card">
+          <div className="card-header">
+            <h3>連線裝置數</h3>
+            <i className="fa-solid fa-microchip icon-blue" />
+          </div>
+          <div className="card-value">{devices.length}</div>
+          <div className="card-footer text-muted">{devices.length ? "已載入裝置列表" : "目前尚無連線裝置"}</div>
+        </div>
+      </section>
+
+      <section className="chart-section card">
+        <div className="chart-header">
+          <h3>近 7 天專注趨勢</h3>
+          <p>每日專注時間統計</p>
+        </div>
+        <div className="react-chart-bars">
+          {Array.from({ length: 7 }).map((_, index) => {
+            const date = new Date();
+            date.setDate(date.getDate() - (6 - index));
+            const seconds = Number(localStorage.getItem(`focus_history_${date.toDateString()}`) || 0);
+            const minutes = Math.round(seconds / 60);
+            return (
+              <div className="react-chart-bar" key={date.toDateString()}>
+                <span style={{ height: `${Math.max(6, Math.min(100, minutes))}%` }} />
+                <small>{date.getMonth() + 1}/{date.getDate()}</small>
+              </div>
+            );
+          })}
+        </div>
+      </section>
+
+      <div className="action-container">
+        <button className="btn-primary" type="button" onClick={() => navigate("/session")}>
+          <i className="fa-solid fa-stopwatch" /> 快速開始番茄鐘
+        </button>
+      </div>
+    </>
+  );
+}
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/features/devices/DevicesPage.jsx</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/features/devices/DevicesPage.jsx frontend/src/features/devices/DevicesPage.jsx
new file mode 100644
index 0000000..f81e35d
--- /dev/null
+++ frontend/src/features/devices/DevicesPage.jsx
@@ -0,0 +1,318 @@
+// 後端路由: GET/POST/PATCH/DELETE /devices/  POST /devices/broadcast/
+//           WS /devices/ws/pairing/
+import { useEffect, useRef, useState } from "react";
+import PageHeader from "../../components/PageHeader.jsx";
+import { normalizeList } from "../../services/api.js";
+import { deviceApi } from "./deviceApi.js";
+
+function parsePairingPayload(rawPayload) {
+  try {
+    return JSON.parse(rawPayload);
+  } catch {
+    return JSON.parse(String(rawPayload).replace(/'/g, '"'));
+  }
+}
+
+function normalizeDiscoveredDevice(payload) {
+  const chipId = payload.chip_id || payload.chipId || payload.id;
+  const deviceType = payload.device_type || payload.type || "other";
+
+  if (!chipId) return null;
+
+  return {
+    ...payload,
+    chip_id: chipId,
+    device_type: deviceType,
+  };
+}
+
+function getDeviceTypeLabel(deviceType) {
+  if (deviceType === "camera") return "camera";
+  if (deviceType === "pomodoro") return "pomodoro";
+  return deviceType || "other";
+}
+
+function getDisplayDeviceName(device) {
+  const typeLabel = getDeviceTypeLabel(device.device_type);
+  const suffix = `-${device.id || device.chip_id}`;
+  const name = device.device_name || typeLabel;
+
+  if (name.endsWith(suffix)) return typeLabel;
+
+  return name;
+}
+
+export default function DevicesPage() {
+  const [pairedDevices, setPairedDevices] = useState([]);
+  const [pendingDevices, setPendingDevices] = useState([]);
+  const [isSearching, setIsSearching] = useState(true);
+  const [message, setMessage] = useState("");
+  const [pairingDeviceIds, setPairingDeviceIds] = useState(new Set());
+  const socketRef = useRef(null);
+  const pairingIdsRef = useRef(new Set());
+  const pairedDeviceIdsRef = useRef(new Set());
+  const reconnectTimerRef = useRef(null);
+
+  async function loadDevices() {
+    try {
+      const data = await deviceApi.list();
+      setPairedDevices(normalizeList(data));
+    } catch {
+      setMessage("");
+      setPairedDevices([]);
+    }
+  }
+
+  useEffect(() => {
+    loadDevices();
+
+    const timerId = window.setInterval(loadDevices, 3000);
+
+    return () => window.clearInterval(timerId);
+  }, []);
+
+  useEffect(() => {
+    const pairedIds = new Set(pairedDevices.map((device) => device.id));
+    pairedDeviceIdsRef.current = pairedIds;
+    setPendingDevices((current) => current.filter((device) => !pairedIds.has(device.chip_id)));
+  }, [pairedDevices]);
+
+  useEffect(() => {
+    if (!isSearching) return undefined;
+
+    async function startBackendSearch() {
+      try {
+        await deviceApi.setBroadcast("start");
+      } catch (error) {
+        console.warn("啟動廣播失敗 (可能已在執行中):", error);
+      }
+    }
+
+    startBackendSearch();
+
+    return () => {
+      deviceApi.setBroadcast("stop").catch(() => {});
+    };
+  }, [isSearching]);
+
+  useEffect(() => {
+    let shouldReconnect = true;
+
+    async function connectPairingSocket() {
+      if (!shouldReconnect || socketRef.current) return;
+
+      setMessage("");
+
+      let socket;
+
+      try {
+        socket = await deviceApi.createPairingSocket();
+      } catch {
+        if (shouldReconnect) {
+          reconnectTimerRef.current = window.setTimeout(connectPairingSocket, 1500);
+        }
+        return;
+      }
+
+      if (!shouldReconnect) {
+        socket.close();
+        return;
+      }
+
+      socketRef.current = socket;
+
+      socket.onmessage = (event) => {
+        try {
+          const device = normalizeDiscoveredDevice(parsePairingPayload(event.data));
+          if (!device) return;
+
+          setPendingDevices((current) => {
+            if (current.some((item) => item.chip_id === device.chip_id)) return current;
+            if (pairedDeviceIdsRef.current.has(device.chip_id)) return current;
+            return [...current, device];
+          });
+        } catch {
+          setMessage("配對訊息解析失敗");
+        }
+      };
+      socket.onerror = () => {
+        setMessage("裝置搜尋連線失敗");
+      };
+      socket.onclose = () => {
+        socketRef.current = null;
+
+        if (shouldReconnect) {
+          reconnectTimerRef.current = window.setTimeout(connectPairingSocket, 1500);
+        }
+      };
+    }
+
+    connectPairingSocket();
+
+    return () => {
+      shouldReconnect = false;
+      if (reconnectTimerRef.current) {
+        window.clearTimeout(reconnectTimerRef.current);
+        reconnectTimerRef.current = null;
+      }
+      socketRef.current?.close();
+      socketRef.current = null;
+    };
+  }, [isSearching]);
+
+  const [confirmingDevice, setConfirmingDevice] = useState(null);
+
+  async function registerDevice(device, requestedByUser = false) {
+    if (!requestedByUser) return;
+
+    if (!device?.chip_id || pairingIdsRef.current.has(device.chip_id) || pairedDeviceIdsRef.current.has(device.chip_id)) return;
+    pairingIdsRef.current.add(device.chip_id);
+    setPairingDeviceIds((current) => new Set(current).add(device.chip_id));
+
+    try {
+      const result = await deviceApi.create({
+        id: device.chip_id,
+        device_name: device.device_name || getDeviceTypeLabel(device.device_type),
+        device_type: device.device_type || "other",
+        is_active: true,
+      });
+      setMessage(result?.key ? `配對成功！` : "配對成功");
+      setPendingDevices((current) => current.filter((item) => item.chip_id !== device.chip_id));
+      loadDevices();
+    } catch (error) {
+      setMessage(error.message || "配對失敗");
+    } finally {
+      pairingIdsRef.current.delete(device.chip_id);
+      setPairingDeviceIds((current) => {
+        const next = new Set(current);
+        next.delete(device.chip_id);
+        return next;
+      });
+    }
+  }
+
+  async function renameDevice(device) {
+    const currentName = getDisplayDeviceName(device);
+    const deviceName = window.prompt("請輸入新的裝置名稱：", currentName);
+    if (!deviceName || deviceName === currentName) return;
+    try {
+      await deviceApi.update(device.id, { device_name: deviceName });
+      loadDevices();
+    } catch (error) {
+      setMessage(error.message || "更新名稱失敗");
+    }
+  }
+
+  async function deleteDevice(device) {
+    if (!window.confirm(`確定刪除 ${getDisplayDeviceName(device)}？`)) return;
+    try {
+      await deviceApi.delete(device.id);
+      loadDevices();
+    } catch (error) {
+      setMessage(error.message || "刪除失敗");
+    }
+  }
+
+  return (
+    <>
+      <PageHeader title="裝置管理" />
+
+      {confirmingDevice && (
+        <div className="modal-overlay">
+          <div className="custom-modal animate-pop">
+            <div className="modal-icon"><i className="fa-solid fa-circle-plus"></i></div>
+            <h3>發現新設備：{getDeviceTypeLabel(confirmingDevice.device_type)}</h3>
+            <p>是否要將此設備配對到您的帳號？</p>
+            <div className="modal-actions">
+              <button className="btn-cancel" onClick={() => setConfirmingDevice(null)}>取消</button>
+              <button className="btn-confirm" onClick={() => {
+                registerDevice(confirmingDevice, true);
+                setConfirmingDevice(null);
+              }}>確定配對</button>
+            </div>
+          </div>
+        </div>
+      )}
+
+      <section className="device-stats">
+        <div className="card device-stat-card"><div className="stat-info"><p>已配對裝置</p><h3>{pairedDevices.length}</h3></div><div className="stat-icon icon-green-bg"><i className="fa-solid fa-wifi" /></div></div>
+        <div className="card device-stat-card"><div className="stat-info"><p>待配對裝置</p><h3 className="text-blue">{pendingDevices.length}</h3></div><div className="stat-icon icon-blue-bg"><i className="fa-solid fa-wifi" /></div></div>
+        <div className="card device-stat-card"><div className="stat-info"><p>總裝置數</p><h3>{pairedDevices.length + pendingDevices.length}</h3></div><div className="stat-icon icon-gray-bg"><i className="fa-solid fa-wifi" /></div></div>
+      </section>
+
+      {message && <p className="react-inline-message">{message}</p>}
+
+      <div className="section-title">
+        <div className="flex-between w-full">
+          <h3>待配對裝置</h3>
+          <div className="flex-gap-2">
+            <span className={`badge search-status-badge ${isSearching ? "badge-green" : "badge-gray"}`}>
+              {isSearching ? "搜尋中" : "已停止"}
+            </span>
+            <button
+              className={`btn-icon-text ${isSearching ? "text-gray" : "text-blue"}`}
+              onClick={() => setIsSearching(!isSearching)}
+              title={isSearching ? "停止搜尋" : "開始搜尋"}
+            >
+              <i className={`fa-solid ${isSearching ? "fa-circle-stop" : "fa-magnifying-glass"}`}></i>
+              {isSearching ? "停止" : "重新搜尋"}
+            </button>
+          </div>
+        </div>
+        <p>偵測到附近裝置後，請按配對完成連接。</p>
+      </div>
+
+      <div className="devices-grid">
+        {pendingDevices.length === 0 && <p className="react-empty-state">正在搜尋附近的裝置...</p>}
+        {pendingDevices.map((device) => (
+          <PendingDeviceCard
+            device={device}
+            isPairing={pairingDeviceIds.has(device.chip_id)}
+            onPair={(deviceToPair) => setConfirmingDevice(deviceToPair)}
+            key={device.chip_id}
+          />
+        ))}
+      </div>
+
+      <div className="section-title mt-8"><h3>已配對裝置</h3></div>
+      <div className="devices-grid">
+        {pairedDevices.length === 0 && <p className="react-empty-state">暫無已配對裝置</p>}
+        {pairedDevices.map((device) => {
+          const online = Boolean(device.is_online);
+          return (
+            <div className="device-card card-green" key={device.id}>
+              <div className="device-header">
+                <h4 className="device-name">
+                  <span>{getDisplayDeviceName(device)}</span>
+                  <span className="react-row-actions">
+                    <button className="btn-edit" type="button" onClick={() => renameDevice(device)}><i className="fa-solid fa-pen" /></button>
+                    <button className="btn-edit" type="button" onClick={() => deleteDevice(device)}><i className="fa-solid fa-trash" /></button>
+                  </span>
+                </h4>
+              </div>
+              <div className="device-body">
+                <div className="device-row"><span className="label">狀態</span><span className={`badge ${online ? "bg-green" : "bg-gray"}`}>{online ? "裝置連線中" : "已斷開連線"}</span></div>
+              </div>
+            </div>
+          );
+        })}
+      </div>
+    </>
+  );
+}
+
+function PendingDeviceCard({ device, isPairing, onPair }) {
+  return (
+    <div className="device-card card-blue">
+      <div className="device-header">
+        <h4 className="device-name">{getDisplayDeviceName(device)}</h4>
+      </div>
+      <div className="device-body">
+        <div className="device-row"><span className="label">狀態</span><span className={`badge ${isPairing ? "bg-blue" : "bg-gray"}`}>{isPairing ? "配對中" : "等待配對"}</span></div>
+      </div>
+      <button className="btn-pair bg-blue w-full" type="button" disabled={isPairing} onClick={() => onPair(device)}>
+        {isPairing ? "配對中" : "配對"}
+      </button>
+    </div>
+  );
+}
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/features/devices/SessionPage.jsx</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/features/devices/SessionPage.jsx frontend/src/features/devices/SessionPage.jsx
new file mode 100644
index 0000000..7698f5f
--- /dev/null
+++ frontend/src/features/devices/SessionPage.jsx
@@ -0,0 +1,173 @@
+// 後端路由: GET /devices/
+import { useEffect, useMemo, useState } from "react";
+import PageHeader from "../../components/PageHeader.jsx";
+import { normalizeList } from "../../services/api.js";
+import { deviceApi } from "./deviceApi.js";
+
+function readMinutes(key, fallback) {
+  const value = Number(localStorage.getItem(key) || fallback);
+  return Number.isFinite(value) && value > 0 ? value : fallback;
+}
+
+function updateSidebarStatus(text, color = "#10b981") {
+  const status = { text, color };
+  localStorage.setItem("pomodoroStatus", JSON.stringify(status));
+  window.dispatchEvent(new CustomEvent("pomodoro-status-change", { detail: status }));
+}
+
+function getDeviceTypeLabel(deviceType) {
+  if (deviceType === "camera") return "camera";
+  if (deviceType === "pomodoro") return "pomodoro";
+  return deviceType || "other";
+}
+
+function getDisplayDeviceName(device) {
+  if (!device) return "尚未配對";
+
+  const typeLabel = getDeviceTypeLabel(device.device_type);
+  const suffix = `-${device.id}`;
+  const name = device.device_name || typeLabel;
+
+  return name.endsWith(suffix) ? typeLabel : name;
+}
+
+export default function SessionPage() {
+  const [devices, setDevices] = useState([]);
+  const [isRunning, setIsRunning] = useState(false);
+  const [isWorkMode, setIsWorkMode] = useState(true);
+  const [workMinutes] = useState(() => readMinutes("pomodoroWorkMinutes", 25));
+  const [breakMinutes] = useState(() => readMinutes("pomodoroShortBreakMinutes", 5));
+  const [timeLeft, setTimeLeft] = useState(() => readMinutes("pomodoroWorkMinutes", 25) * 60);
+
+  const camera = useMemo(() => devices.find((device) => device.device_type === "camera"), [devices]);
+  const pomodoro = useMemo(() => devices.find((device) => device.device_type === "pomodoro"), [devices]);
+  const totalTime = (isWorkMode ? workMinutes : breakMinutes) * 60;
+  const minutes = String(Math.floor(timeLeft / 60)).padStart(2, "0");
+  const seconds = String(timeLeft % 60).padStart(2, "0");
+
+  useEffect(() => {
+    async function loadDevices() {
+      try {
+        const data = await deviceApi.list();
+        setDevices(normalizeList(data));
+      } catch {
+        setDevices([]);
+      }
+    }
+
+    loadDevices();
+    const timerId = window.setInterval(loadDevices, 3000);
+    return () => window.clearInterval(timerId);
+  }, []);
+
+  useEffect(() => {
+    if (isRunning) {
+      updateSidebarStatus(isWorkMode ? "專注模式中" : "休息模式中", "#10b981");
+      return;
+    }
+
+    if (timeLeft < totalTime) {
+      updateSidebarStatus("暫停中", "#f59e0b");
+      return;
+    }
+
+    updateSidebarStatus("待機中", "#9ca3af");
+  }, [isRunning, isWorkMode, timeLeft, totalTime]);
+
+  useEffect(() => {
+    if (!isRunning) return undefined;
+    const timer = setInterval(() => {
+      setTimeLeft((current) => {
+        if (current > 1) return current - 1;
+        const nextIsWork = !isWorkMode;
+        setIsWorkMode(nextIsWork);
+        setIsRunning(false);
+        if (isWorkMode) {
+          const count = Number(localStorage.getItem("completedPomodoros") || 0) + 1;
+          localStorage.setItem("completedPomodoros", String(count));
+          localStorage.setItem(`pomodoroCompleteHistory_${new Date().toDateString()}`, String(count));
+        }
+        return (nextIsWork ? workMinutes : breakMinutes) * 60;
+      });
+    }, 1000);
+    return () => clearInterval(timer);
+  }, [breakMinutes, isRunning, isWorkMode, workMinutes]);
+
+  function resetTimer() {
+    setIsRunning(false);
+    setIsWorkMode(true);
+    setTimeLeft(workMinutes * 60);
+    updateSidebarStatus("待機中", "#9ca3af");
+  }
+
+  function renderDeviceStatus(type, device) {
+    const online = Boolean(device && (device.is_online ?? device.is_active));
+    return (
+      <div className="card setting-card device-status-card">
+        <div className="setting-layout">
+          <div className={`setting-icon ${type === "camera" ? "text-blue" : "text-gray"}`}>
+            <i className={`fa-solid ${type === "camera" ? "fa-camera" : "fa-microchip"}`} />
+          </div>
+          <div className="setting-content">
+            <p className="setting-label">{type === "camera" ? "Camera" : "Pomodoros"} 連線狀態</p>
+            <h3 className="device-status-name">{getDisplayDeviceName(device)}</h3>
+          </div>
+          <div className="setting-status">
+            <span className={`badge ${online ? "badge-green" : "badge-gray"}`}>{online ? "已連線" : "未連線"}</span>
+          </div>
+        </div>
+      </div>
+    );
+  }
+
+  return (
+    <>
+      <PageHeader title="番茄鐘" subtitle={`專注 ${workMinutes}m | 休息 ${breakMinutes}m`} center />
+      <div className="timer-container">
+        <div className="timer-circle">
+          <svg className="progress-ring" width="340" height="340">
+            <circle className="progress-ring__bg" cx="170" cy="170" r="150" stroke="#f3f4f6" strokeWidth="24" fill="transparent" />
+            <circle className="progress-ring__circle" cx="170" cy="170" r="150" stroke="#10b981" strokeWidth="24" strokeLinecap="round" fill="transparent" style={{ strokeDasharray: 942, strokeDashoffset: 942 - (timeLeft / totalTime) * 942 }} />
+          </svg>
+          <div className="timer-text">
+            <h1>{minutes}:{seconds}</h1>
+            <p>{isWorkMode ? "專注模式" : "休息模式"}</p>
+          </div>
+        </div>
+      </div>
+
+      <div className="timer-controls">
+        <button className="btn-icon bg-white outline-muted" type="button" onClick={() => setIsRunning((value) => !value)}>
+          <i className={`fa-solid ${isRunning ? "fa-pause" : "fa-play"}`} />
+        </button>
+        <button className="btn-primary btn-large" type="button" onClick={() => setIsRunning((value) => !value)}>
+          {isRunning ? "暫停" : isWorkMode ? "開始專注" : "開始休息"}
+        </button>
+        <button className="btn-icon bg-blue text-white" type="button" onClick={resetTimer}>
+          <i className="fa-solid fa-rotate-right" />
+        </button>
+      </div>
+
+      <div className="settings-cards">
+        <div className="device-status-grid">
+          {renderDeviceStatus("camera", camera)}
+          {renderDeviceStatus("pomodoros", pomodoro)}
+        </div>
+        <div className="card setting-card">
+          <div className="setting-layout">
+            <div className="setting-icon text-blue"><i className="fa-solid fa-camera" /></div>
+            <div className="setting-content w-full">
+              <p className="setting-label">AI 攝影機疲勞偵測</p>
+              <div className="progress-row">
+                <span className="pl-label">專注度</span>
+                <span className="text-green font-bold text-sm">0%</span>
+              </div>
+              <div className="progress-bar-container"><div className="progress-bar" style={{ width: "0%" }} /></div>
+              <p className="status-text text-gray text-xs mt-2"><span className="dot-indicator green inline-dot" /> 番茄鐘 WebSocket 已列入 API 文件，前端待接入即時控制</p>
+            </div>
+          </div>
+        </div>
+      </div>
+    </>
+  );
+}
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/features/devices/deviceApi.js</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/features/devices/deviceApi.js frontend/src/features/devices/deviceApi.js
new file mode 100644
index 0000000..1297bd7
--- /dev/null
+++ frontend/src/features/devices/deviceApi.js
@@ -0,0 +1,64 @@
+// 後端路由: /devices/*  WS /devices/ws/pairing/  WS /devices/ws/status/{deviceId}/
+import { apiFetch, resolveWsBaseUrl } from '../../services/api';
+
+export const deviceApi = {
+  async list(params = {}) {
+    const query = new URLSearchParams(params).toString();
+    const url = `/devices/${query ? '?' + query : ''}`;
+    return await apiFetch(url);
+  },
+
+  async get(deviceId) {
+    return await apiFetch(`/devices/${deviceId}/`);
+  },
+
+  async create(payload) {
+    return await apiFetch('/devices/', {
+      method: 'POST',
+      body: JSON.stringify(payload)
+    });
+  },
+
+  async update(deviceId, payload) {
+    return await apiFetch(`/devices/${deviceId}/`, {
+      method: 'PATCH',
+      body: JSON.stringify(payload)
+    });
+  },
+
+  async delete(deviceId) {
+    return await apiFetch(`/devices/${deviceId}/`, {
+      method: 'DELETE'
+    });
+  },
+
+  async checkKey(deviceId) {
+    return await apiFetch(`/devices/check_key/${deviceId}/`);
+  },
+
+  async getBroadcastStatus() {
+    const data = await apiFetch('/devices/broadcast/');
+    return Boolean(data?.is_broadcasting);
+  },
+
+  async setBroadcast(action) {
+    return await apiFetch('/devices/broadcast/', {
+      method: 'POST',
+      body: JSON.stringify({ action })
+    });
+  },
+
+  async createPairingSocket() {
+    const wsBaseUrl = await resolveWsBaseUrl();
+    const url = `${wsBaseUrl}/devices/ws/pairing/`;
+    const socket = new WebSocket(url);
+    socket.pairingUrl = url;
+    return socket;
+  },
+
+  async createStatusSocket(deviceId) {
+    const wsBaseUrl = await resolveWsBaseUrl();
+    const url = `${wsBaseUrl}/devices/ws/status/${deviceId}/`;
+    return new WebSocket(url);
+  }
+};
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/features/files/fileApi.js</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/features/files/fileApi.js frontend/src/features/files/fileApi.js
new file mode 100644
index 0000000..5314412
--- /dev/null
+++ frontend/src/features/files/fileApi.js
@@ -0,0 +1,30 @@
+// 後端路由: GET/POST/DELETE /filesmanage/images/
+import { apiFetch } from "../../services/api";
+
+export const fileApi = {
+  async list() {
+    return await apiFetch("/filesmanage/images/");
+  },
+
+  async uploadImages(files, purpose = "USER_PROFILE") {
+    const formData = new FormData();
+    const fileList = files instanceof FileList || Array.isArray(files) ? files : [files];
+
+    Array.from(fileList).forEach((file) => {
+      formData.append("files", file);
+    });
+    formData.append("purpose", purpose);
+
+    return await apiFetch("/filesmanage/images/", {
+      method: "POST",
+      body: formData,
+    });
+  },
+
+  async delete(ids) {
+    const query = Array.isArray(ids) ? ids.join(",") : ids;
+    return await apiFetch(`/filesmanage/images/?ids=${encodeURIComponent(query)}`, {
+      method: "DELETE",
+    });
+  },
+};
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/features/pomodoro/HistoryPage.jsx</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/features/pomodoro/HistoryPage.jsx frontend/src/features/pomodoro/HistoryPage.jsx
new file mode 100644
index 0000000..919f09c
--- /dev/null
+++ frontend/src/features/pomodoro/HistoryPage.jsx
@@ -0,0 +1,86 @@
+// 後端路由: GET /pomodoros/
+import { useEffect, useMemo, useState } from "react";
+import PageHeader from "../../components/PageHeader.jsx";
+import { normalizeList } from "../../services/api.js";
+import { pomodoroApi } from "./pomodoroApi.js";
+
+function sessionDurationSeconds(session) {
+  if (Number.isFinite(Number(session.duration))) return Number(session.duration);
+  if (!session.start_time || !session.end_time) return 0;
+
+  const start = new Date(session.start_time).getTime();
+  const end = new Date(session.end_time).getTime();
+  if (!Number.isFinite(start) || !Number.isFinite(end) || end <= start) return 0;
+
+  return Math.round((end - start) / 1000);
+}
+
+export default function HistoryPage() {
+  const [range, setRange] = useState("month");
+  const [sessions, setSessions] = useState([]);
+  const [message, setMessage] = useState("");
+
+  useEffect(() => {
+    async function load() {
+      try {
+        const data = await pomodoroApi.list();
+        setSessions(normalizeList(data));
+        setMessage("");
+      } catch (error) {
+        setSessions([]);
+        setMessage(error.message || "目前無法取得番茄鐘歷史紀錄。");
+      }
+    }
+    load();
+  }, []);
+
+  const stats = useMemo(() => {
+    const today = new Date().toDateString();
+    const totalFocusSeconds = sessions.reduce((sum, item) => sum + sessionDurationSeconds(item), 0)
+      || Number(localStorage.getItem(`focus_history_${today}`) || localStorage.getItem("totalFocusSeconds") || 0);
+    const totalPomodoros = sessions.length || Number(localStorage.getItem("completedPomodoros") || 0);
+
+    return {
+      focus: `${Math.floor(totalFocusSeconds / 3600)}h ${Math.floor((totalFocusSeconds % 3600) / 60)}m`,
+      pomodoros: totalPomodoros,
+      average: totalPomodoros ? `${Math.round(totalFocusSeconds / totalPomodoros / 60)}m` : "0m",
+    };
+  }, [sessions]);
+
+  return (
+    <>
+      <PageHeader title="歷史紀錄與統計" subtitle="查看番茄鐘紀錄與專注趨勢" />
+      {message && <p className="react-inline-message">{message}</p>}
+
+      <div className="react-range-tabs">
+        {["today", "week", "month"].map((item) => (
+          <button key={item} className={range === item ? "active" : ""} type="button" onClick={() => setRange(item)}>
+            {item === "today" ? "今日" : item === "week" ? "本週" : "本月"}
+          </button>
+        ))}
+      </div>
+
+      <section className="stat-cards">
+        <div className="card stat-card"><div className="card-header"><h3>總專注時間</h3><i className="fa-regular fa-clock icon-green" /></div><div className="card-value">{stats.focus}</div></div>
+        <div className="card stat-card"><div className="card-header"><h3>完成番茄鐘</h3><span className="dot-indicator green" /></div><div className="card-value">{stats.pomodoros} 個</div></div>
+        <div className="card stat-card"><div className="card-header"><h3>平均專注</h3><i className="fa-solid fa-chart-line icon-blue" /></div><div className="card-value">{stats.average}</div></div>
+      </section>
+
+      <section className="chart-section card">
+        <div className="chart-header">
+          <h3>Session 紀錄</h3>
+          <p>資料來源：後端 `/pomodoros/`</p>
+        </div>
+        <div className="react-session-list">
+          {sessions.length === 0 && <p className="react-empty-state">目前沒有番茄鐘紀錄</p>}
+          {sessions.map((session) => (
+            <div className="react-session-item" key={session.id}>
+              <strong>{session.summary || "番茄鐘紀錄"}</strong>
+              <span>{session.start_time ? new Date(session.start_time).toLocaleString() : `#${session.id}`}</span>
+            </div>
+          ))}
+        </div>
+      </section>
+    </>
+  );
+}
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/features/pomodoro/heatmap/HeatmapChart.jsx</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/features/pomodoro/heatmap/HeatmapChart.jsx frontend/src/features/pomodoro/heatmap/HeatmapChart.jsx
new file mode 100644
index 0000000..493ee03
--- /dev/null
+++ frontend/src/features/pomodoro/heatmap/HeatmapChart.jsx
@@ -0,0 +1,40 @@
+// TODO: 待串接
+// 後端路由: GET /pomodoros/heatmap/?year=2026&month=4
+// 回傳格式: number[] — 每天的專注分鐘數，陣列長度 = 當月天數
+// 用於: HistoryPage — 月份熱力圖
+//
+// 需要在 pomodoroApi.js 新增:
+//   async getHeatmap({ year, month }) {
+//     return await apiFetch(`/pomodoros/heatmap/?year=${year}&month=${month}`);
+//   }
+
+import { useEffect, useState } from "react";
+import { pomodoroApi } from "../pomodoroApi.js";
+
+export default function HeatmapChart({ year, month }) {
+  const [days, setDays] = useState([]);
+
+  useEffect(() => {
+    async function load() {
+      // TODO: 實作 API 呼叫
+      // const data = await pomodoroApi.getHeatmap({ year, month });
+      // setDays(data); // data 是 number[] 例如 [0, 25, 50, 0, ...]
+    }
+    load();
+  }, [year, month]);
+
+  return (
+    <div className="heatmap-grid">
+      {/* TODO: 串接後依 days 陣列渲染每日色塊 */}
+      {days.map((minutes, index) => (
+        <div
+          key={index}
+          className="heatmap-cell"
+          title={`第 ${index + 1} 日: ${minutes} 分鐘`}
+          style={{ opacity: Math.min(1, minutes / 120) }}
+        />
+      ))}
+      {days.length === 0 && <p className="react-empty-state">尚未載入熱力圖數據</p>}
+    </div>
+  );
+}
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/features/pomodoro/pomodoroApi.js</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/features/pomodoro/pomodoroApi.js frontend/src/features/pomodoro/pomodoroApi.js
new file mode 100644
index 0000000..81ed1a6
--- /dev/null
+++ frontend/src/features/pomodoro/pomodoroApi.js
@@ -0,0 +1,80 @@
+// 後端路由: /pomodoros/*  /pomodoros/tags/*  WS /pomodoros/ws/timer/
+import { getWsBaseUrl, apiFetch } from "../../services/api";
+
+export const pomodoroApi = {
+  async list(params = {}) {
+    const query = new URLSearchParams(params).toString();
+    return await apiFetch(`/pomodoros/${query ? `?${query}` : ""}`);
+  },
+
+  async create(payload) {
+    return await apiFetch("/pomodoros/", {
+      method: "POST",
+      body: JSON.stringify(payload),
+    });
+  },
+
+  async get(id) {
+    return await apiFetch(`/pomodoros/${id}/`);
+  },
+
+  async update(id, payload) {
+    return await apiFetch(`/pomodoros/${id}/`, {
+      method: "PUT",
+      body: JSON.stringify(payload),
+    });
+  },
+
+  async patch(id, payload) {
+    return await apiFetch(`/pomodoros/${id}/`, {
+      method: "PATCH",
+      body: JSON.stringify(payload),
+    });
+  },
+
+  async delete(id) {
+    return await apiFetch(`/pomodoros/${id}/`, {
+      method: "DELETE",
+    });
+  },
+
+  async listTags(params = {}) {
+    const query = new URLSearchParams(params).toString();
+    return await apiFetch(`/pomodoros/tags/${query ? `?${query}` : ""}`);
+  },
+
+  async createTag(payload) {
+    return await apiFetch("/pomodoros/tags/", {
+      method: "POST",
+      body: JSON.stringify(payload),
+    });
+  },
+
+  async getTag(id) {
+    return await apiFetch(`/pomodoros/tags/${id}/`);
+  },
+
+  async updateTag(id, payload) {
+    return await apiFetch(`/pomodoros/tags/${id}/`, {
+      method: "PUT",
+      body: JSON.stringify(payload),
+    });
+  },
+
+  async patchTag(id, payload) {
+    return await apiFetch(`/pomodoros/tags/${id}/`, {
+      method: "PATCH",
+      body: JSON.stringify(payload),
+    });
+  },
+
+  async deleteTag(id) {
+    return await apiFetch(`/pomodoros/tags/${id}/`, {
+      method: "DELETE",
+    });
+  },
+
+  createTimerSocket() {
+    return new WebSocket(`${getWsBaseUrl()}/pomodoros/ws/timer/`);
+  },
+};
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/features/pomodoro/streak/StreakBadge.jsx</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/features/pomodoro/streak/StreakBadge.jsx frontend/src/features/pomodoro/streak/StreakBadge.jsx
new file mode 100644
index 0000000..73ebd47
--- /dev/null
+++ frontend/src/features/pomodoro/streak/StreakBadge.jsx
@@ -0,0 +1,36 @@
+// TODO: 待串接
+// 後端路由: GET /pomodoros/streak/
+// 回傳格式: { total_focus_minutes: number, current_streak: number, longest_streak: number }
+// 用於: DashboardPage 或 HistoryPage — 顯示連續專注天數
+//
+// 需要在 pomodoroApi.js 新增:
+//   async getStreak() {
+//     return await apiFetch("/pomodoros/streak/");
+//   }
+
+import { useEffect, useState } from "react";
+import { pomodoroApi } from "../pomodoroApi.js";
+
+export default function StreakBadge() {
+  const [streak, setStreak] = useState(null);
+
+  useEffect(() => {
+    async function load() {
+      // TODO: 實作 API 呼叫
+      // const data = await pomodoroApi.getStreak();
+      // setStreak(data);
+    }
+    load();
+  }, []);
+
+  return (
+    <div className="card stat-card">
+      <div className="card-header">
+        <h3>連續專注天數</h3>
+      </div>
+      {/* TODO: 串接後渲染真實數據 */}
+      <div className="card-value">{streak?.current_streak ?? "--"} 天</div>
+      <div className="card-footer text-gray">最長紀錄: {streak?.longest_streak ?? "--"} 天</div>
+    </div>
+  );
+}
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/features/pomodoro/summary/SummaryStats.jsx</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/features/pomodoro/summary/SummaryStats.jsx frontend/src/features/pomodoro/summary/SummaryStats.jsx
new file mode 100644
index 0000000..725c2eb
--- /dev/null
+++ frontend/src/features/pomodoro/summary/SummaryStats.jsx
@@ -0,0 +1,39 @@
+// TODO: 待串接
+// 後端路由: GET /pomodoros/summary/?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD
+// 回傳格式: { focus_minutes: number, completed_count: number }
+// 用於: DashboardPage — 取代目前的 localStorage 假數據
+//
+// 使用範例:
+//   const data = await pomodoroApi.getSummary({ start_date: "2026-04-01", end_date: "2026-04-22" });
+//   // data.focus_minutes → 今日專注分鐘數
+//   // data.completed_count → 番茄鐘完成個數
+//
+// 需要在 pomodoroApi.js 新增:
+//   async getSummary(params) {
+//     const query = new URLSearchParams(params).toString();
+//     return await apiFetch(`/pomodoros/summary/?${query}`);
+//   }
+
+import { useEffect, useState } from "react";
+import { pomodoroApi } from "../pomodoroApi.js";
+
+export default function SummaryStats({ startDate, endDate }) {
+  const [stats, setStats] = useState(null);
+
+  useEffect(() => {
+    async function load() {
+      // TODO: 實作 API 呼叫
+      // const data = await pomodoroApi.getSummary({ start_date: startDate, end_date: endDate });
+      // setStats(data);
+    }
+    load();
+  }, [startDate, endDate]);
+
+  return (
+    <div>
+      {/* TODO: 串接後渲染真實數據 */}
+      <p>今日專注: {stats?.focus_minutes ?? "--"} 分鐘</p>
+      <p>完成番茄鐘: {stats?.completed_count ?? "--"} 個</p>
+    </div>
+  );
+}
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/features/pomodoro/tags/TagsManager.jsx</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/features/pomodoro/tags/TagsManager.jsx frontend/src/features/pomodoro/tags/TagsManager.jsx
new file mode 100644
index 0000000..11e49cc
--- /dev/null
+++ frontend/src/features/pomodoro/tags/TagsManager.jsx
@@ -0,0 +1,65 @@
+// TODO: 待串接
+// 後端路由:
+//   GET    /pomodoros/tags/          列表
+//   POST   /pomodoros/tags/          新增
+//   PATCH  /pomodoros/tags/{id}/     編輯
+//   DELETE /pomodoros/tags/{id}/     刪除
+// 用於: HistoryPage — 標籤管理 UI
+// pomodoroApi.js 已有對應方法: listTags / createTag / patchTag / deleteTag
+
+import { useEffect, useState } from "react";
+import { pomodoroApi } from "../pomodoroApi.js";
+
+export default function TagsManager() {
+  const [tags, setTags] = useState([]);
+  const [newTagName, setNewTagName] = useState("");
+
+  useEffect(() => {
+    async function load() {
+      // TODO: 實作載入
+      // const data = await pomodoroApi.listTags();
+      // setTags(data?.results ?? data ?? []);
+    }
+    load();
+  }, []);
+
+  async function handleCreate() {
+    if (!newTagName.trim()) return;
+    // TODO: await pomodoroApi.createTag({ name: newTagName });
+    // reload();
+    setNewTagName("");
+  }
+
+  async function handleDelete(tagId) {
+    // TODO: await pomodoroApi.deleteTag(tagId);
+    // reload();
+  }
+
+  return (
+    <div className="card settings-card">
+      <h3 className="settings-card-title">標籤管理</h3>
+
+      <div className="flex-gap-2">
+        <input
+          className="settings-input"
+          value={newTagName}
+          onChange={(e) => setNewTagName(e.target.value)}
+          placeholder="新增標籤名稱"
+        />
+        <button className="btn-primary" type="button" onClick={handleCreate}>新增</button>
+      </div>
+
+      <div className="react-session-list">
+        {tags.length === 0 && <p className="react-empty-state">尚未有標籤</p>}
+        {tags.map((tag) => (
+          <div className="react-session-item" key={tag.id}>
+            <span>{tag.name}</span>
+            <button className="btn-edit" type="button" onClick={() => handleDelete(tag.id)}>
+              <i className="fa-solid fa-trash" />
+            </button>
+          </div>
+        ))}
+      </div>
+    </div>
+  );
+}
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/features/pomodoro/timer-ws/TimerSocketManager.jsx</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/features/pomodoro/timer-ws/TimerSocketManager.jsx frontend/src/features/pomodoro/timer-ws/TimerSocketManager.jsx
new file mode 100644
index 0000000..a38bcca
--- /dev/null
+++ frontend/src/features/pomodoro/timer-ws/TimerSocketManager.jsx
@@ -0,0 +1,63 @@
+// TODO: 待串接
+// 後端路由: WS /pomodoros/ws/timer/
+//
+// 送出格式 (client → server):
+//   啟動: { action: "start", device: "id|null", camera: "id|null",
+//           context: { target_count, learning_t, short_rest_t, long_rest_t, long_rest_interval } }
+//   暫停: { action: "pause" }
+//   繼續: { action: "resume" }
+//   停止: { action: "stop" }
+//
+// 接收格式 (server → client):
+//   { type: "started",   pomodoro_id: "uuid", status: {...} }
+//   { type: "status",    status: { state, sub_state, elapsed, remaining, history }, ai_event?: "No_Face|Sleeping|Normal" }
+//   { type: "completed", status: {...} }
+//   { type: "stopped",   status: {...} }
+//   { type: "error",     message: "..." }
+//
+// 用於: SessionPage — 取代目前純前端 setInterval timer
+// pomodoroApi.js 已有 createTimerSocket()，直接呼叫即可
+
+import { useEffect, useRef, useState } from "react";
+import { pomodoroApi } from "../pomodoroApi.js";
+
+export function useTimerSocket({ workMinutes, breakMinutes, deviceId, cameraId }) {
+  const socketRef = useRef(null);
+  const [timerState, setTimerState] = useState(null);
+  const [aiEvent, setAiEvent] = useState(null);
+
+  function start() {
+    // TODO: 連線並送出 start 指令
+    // const socket = pomodoroApi.createTimerSocket();
+    // socketRef.current = socket;
+    // socket.onopen = () => {
+    //   socket.send(JSON.stringify({
+    //     action: "start",
+    //     device: deviceId ?? null,
+    //     camera: cameraId ?? null,
+    //     context: {
+    //       target_count: 4,
+    //       learning_t: workMinutes,
+    //       short_rest_t: breakMinutes,
+    //       long_rest_t: 15,
+    //       long_rest_interval: 4,
+    //     },
+    //   }));
+    // };
+    // socket.onmessage = (event) => {
+    //   const msg = JSON.parse(event.data);
+    //   setTimerState(msg.status ?? null);
+    //   if (msg.ai_event) setAiEvent(msg.ai_event);
+    // };
+  }
+
+  function send(action) {
+    // TODO: socketRef.current?.send(JSON.stringify({ action }));
+  }
+
+  useEffect(() => {
+    return () => socketRef.current?.close();
+  }, []);
+
+  return { timerState, aiEvent, start, pause: () => send("pause"), resume: () => send("resume"), stop: () => send("stop") };
+}
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/features/users/SettingsPage.jsx</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/features/users/SettingsPage.jsx frontend/src/features/users/SettingsPage.jsx
new file mode 100644
index 0000000..94f11e2
--- /dev/null
+++ frontend/src/features/users/SettingsPage.jsx
@@ -0,0 +1,167 @@
+// 後端路由: GET/PUT/DELETE /accounts/users/{userId}/  POST /filesmanage/images/
+import { useEffect, useState } from "react";
+import PageHeader from "../../components/PageHeader.jsx";
+import { fileApi } from "../files/fileApi.js";
+import { userApi } from "./userApi.js";
+import { useAuth } from "../../state/AuthContext.jsx";
+
+export default function SettingsPage() {
+  const { user, setUser, logout } = useAuth();
+  const [profile, setProfile] = useState(() => ({
+    username: user?.username || "",
+    email: user?.email || "",
+    avatar: user?.profile_picture || "",
+  }));
+  const [isProfileLoading, setIsProfileLoading] = useState(Boolean(user?.user_id));
+  const [avatarFile, setAvatarFile] = useState(null);
+  const [message, setMessage] = useState("");
+  const [settings, setSettings] = useState(() => ({
+    focus: localStorage.getItem("pomodoroWorkMinutes") || "25",
+    shortBreak: localStorage.getItem("pomodoroShortBreakMinutes") || "5",
+    longBreak: localStorage.getItem("pomodoroLongBreakMinutes") || "15",
+    dailyTarget: localStorage.getItem("pomodoroDailyTarget") || "8",
+    theme: localStorage.getItem("appTheme") || "light",
+  }));
+
+  useEffect(() => {
+    async function loadProfile() {
+      if (!user?.user_id) {
+        setIsProfileLoading(false);
+        return;
+      }
+      setIsProfileLoading(true);
+      try {
+        const data = await userApi.get(user.user_id);
+        setUser(data);
+        localStorage.setItem("smartPomodoroUser", JSON.stringify(data));
+        setProfile({
+          username: data.username || "",
+          email: data.email || "",
+          avatar: data.profile_picture || "",
+        });
+      } catch (error) {
+        setMessage(error.message || "個人資料載入失敗");
+      } finally {
+        setIsProfileLoading(false);
+      }
+    }
+    loadProfile();
+  }, [setUser, user?.user_id]);
+
+  function handleAvatarChange(event) {
+    const file = event.target.files?.[0];
+    if (!file) return;
+    setAvatarFile(file);
+    setProfile((current) => ({ ...current, avatar: URL.createObjectURL(file) }));
+  }
+
+  async function saveProfile() {
+    if (!user?.user_id) return;
+    try {
+      let avatarId = null;
+      if (avatarFile) {
+        const upload = await fileApi.uploadImages(avatarFile);
+        avatarId = upload?.images_pk?.[0] || null;
+      }
+
+      const payload = {
+        username: profile.username,
+        email: profile.email,
+      };
+      if (avatarId) payload.profile_picture_id = avatarId;
+
+      const updated = await userApi.update(user.user_id, payload);
+      setUser(updated);
+      localStorage.setItem("smartPomodoroUser", JSON.stringify(updated));
+      setMessage("個人資料已更新");
+    } catch (error) {
+      setMessage(error.message || "儲存失敗");
+    }
+  }
+
+  function savePomodoroSettings() {
+    localStorage.setItem("pomodoroWorkMinutes", settings.focus);
+    localStorage.setItem("pomodoroShortBreakMinutes", settings.shortBreak);
+    localStorage.setItem("pomodoroLongBreakMinutes", settings.longBreak);
+    localStorage.setItem("pomodoroDailyTarget", settings.dailyTarget);
+    localStorage.setItem("appTheme", settings.theme);
+    localStorage.setItem("pomodoroSettingsUpdatedAt", Date.now().toString());
+    setMessage("番茄鐘設定已儲存");
+  }
+
+  async function deleteAccount() {
+    if (!user?.user_id || !window.confirm("確定要刪除帳號？")) return;
+    try {
+      await userApi.delete(user.user_id);
+      await logout();
+      window.location.href = "/login";
+    } catch (error) {
+      setMessage(error.message || "刪除帳號失敗");
+    }
+  }
+
+  return (
+    <>
+      <PageHeader title="個人設定" subtitle="管理您的帳號與偏好設定" />
+      {message && <p className="react-inline-message">{message}</p>}
+
+      <div className="card settings-card mb-24">
+        <h3 className="settings-card-title"><i className="fa-regular fa-user" /> 個人資料</h3>
+        {isProfileLoading ? (
+          <p className="settings-hint">個人資料載入中...</p>
+        ) : (
+          <>
+            <div className="settings-profile-row">
+              {profile.avatar ? (
+                <img src={profile.avatar} alt="User Avatar" className="settings-avatar" />
+              ) : (
+                <div className="settings-avatar settings-avatar-placeholder">
+                  <i className="fa-regular fa-user" />
+                </div>
+              )}
+              <div className="settings-profile-actions">
+                <label className="settings-btn-outline">
+                  更換頭像
+                  <input type="file" accept="image/png, image/jpeg" hidden onChange={handleAvatarChange} />
+                </label>
+                <p className="settings-hint">支援 JPG、PNG 格式，建議尺寸 400x400px</p>
+              </div>
+            </div>
+            <div className="settings-form-row">
+              <div className="form-group flex-1">
+                <label>顯示名稱</label>
+                <input className="settings-input" value={profile.username} onChange={(event) => setProfile({ ...profile, username: event.target.value })} />
+              </div>
+              <div className="form-group flex-1">
+                <label>電子郵件</label>
+                <input className="settings-input" type="email" value={profile.email} onChange={(event) => setProfile({ ...profile, email: event.target.value })} />
+              </div>
+            </div>
+            <button className="settings-btn-save" type="button" onClick={saveProfile}>儲存變更</button>
+          </>
+        )}
+      </div>
+
+      <div className="card settings-card mb-24">
+        <h3 className="settings-card-title"><i className="fa-regular fa-clock" /> 番茄鐘設定</h3>
+        <div className="settings-form-row pt-16">
+          <div className="form-group flex-1"><label>專注時間</label><input className="settings-input" type="number" min="1" value={settings.focus} onChange={(event) => setSettings({ ...settings, focus: event.target.value })} /></div>
+          <div className="form-group flex-1"><label>短休息</label><input className="settings-input" type="number" min="1" value={settings.shortBreak} onChange={(event) => setSettings({ ...settings, shortBreak: event.target.value })} /></div>
+          <div className="form-group flex-1"><label>長休息</label><input className="settings-input" type="number" min="1" value={settings.longBreak} onChange={(event) => setSettings({ ...settings, longBreak: event.target.value })} /></div>
+        </div>
+        <div className="form-group react-narrow-field"><label>每日目標</label><input className="settings-input" type="number" min="1" value={settings.dailyTarget} onChange={(event) => setSettings({ ...settings, dailyTarget: event.target.value })} /></div>
+        <button className="settings-btn-save mt-24" type="button" onClick={savePomodoroSettings}>儲存番茄鐘設定</button>
+      </div>
+
+      <div className="card settings-card mb-24">
+        <h3 className="settings-card-title"><i className="fa-solid fa-palette" /> 外觀設定</h3>
+        <div className="form-group"><label>主題模式</label><select className="settings-input" value={settings.theme} onChange={(event) => setSettings({ ...settings, theme: event.target.value })}><option value="light">淺色</option><option value="dark">深色</option><option value="auto">跟隨系統</option></select></div>
+      </div>
+
+      <div className="card settings-card mb-32">
+        <h3 className="settings-card-title"><i className="fa-solid fa-lock" /> 隱私與安全</h3>
+        <button className="settings-btn-action action-danger mt-8" type="button" onClick={deleteAccount}>刪除帳號</button>
+      </div>
+    </>
+  );
+}
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/features/users/userApi.js</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/features/users/userApi.js frontend/src/features/users/userApi.js
new file mode 100644
index 0000000..51e39aa
--- /dev/null
+++ frontend/src/features/users/userApi.js
@@ -0,0 +1,30 @@
+// 後端路由: /accounts/users/  /accounts/users/{userId}/  /accounts/users/check/{id}/
+import { apiFetch } from "../../services/api";
+
+export const userApi = {
+  async list(params = {}) {
+    const query = new URLSearchParams(params).toString();
+    return await apiFetch(`/accounts/users/${query ? `?${query}` : ""}`);
+  },
+
+  async get(userId) {
+    return await apiFetch(`/accounts/users/${userId}/`);
+  },
+
+  async update(userId, payload) {
+    return await apiFetch(`/accounts/users/${userId}/`, {
+      method: "PUT",
+      body: JSON.stringify(payload),
+    });
+  },
+
+  async delete(userId) {
+    return await apiFetch(`/accounts/users/${userId}/`, {
+      method: "DELETE",
+    });
+  },
+
+  async check(userIdOrEmail) {
+    return await apiFetch(`/accounts/users/check/${encodeURIComponent(userIdOrEmail)}/`);
+  },
+};
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/pages/DashboardPage.jsx</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/pages/DashboardPage.jsx frontend/src/pages/DashboardPage.jsx
deleted file mode 100644
index 3261b55..0000000
--- frontend/src/pages/DashboardPage.jsx
+++ /dev/null
@@ -1,103 +0,0 @@
-import { useEffect, useState } from "react";
-import { useNavigate } from "react-router-dom";
-import PageHeader from "../components/PageHeader.jsx";
-import { normalizeList } from "../services/api.js";
-import { deviceApi } from "../services/deviceApi.js";
-
-function getTarget() {
-  const value = Number(localStorage.getItem("pomodoroDailyTarget") || 8);
-  return Number.isFinite(value) && value > 0 ? value : 8;
-}
-
-export default function DashboardPage() {
-  const navigate = useNavigate();
-  const [devices, setDevices] = useState([]);
-  const [focusMinutes, setFocusMinutes] = useState(0);
-  const completed = Number(localStorage.getItem("completedPomodoros") || 0);
-  const target = getTarget();
-  const progress = Math.min(100, Math.round((completed / target) * 100));
-
-  useEffect(() => {
-    async function load() {
-      try {
-        const data = await deviceApi.list();
-        setDevices(normalizeList(data));
-      } catch {
-        setDevices([]);
-      }
-
-      const todayKey = new Date().toDateString();
-      const seconds = Number(localStorage.getItem(`focus_history_${todayKey}`) || localStorage.getItem("totalFocusSeconds") || 0);
-      setFocusMinutes(Math.round(seconds / 60));
-    }
-    
-    load();
-    const timerId = window.setInterval(load, 3000);
-    return () => window.clearInterval(timerId);
-  }, []);
-
-  return (
-    <>
-      <PageHeader title="儀表板" subtitle="歡迎回來，讓我們開始專注吧！" />
-
-      <section className="stat-cards">
-        <div className="card stat-card">
-          <div className="card-header">
-            <h3>今日專注時間</h3>
-            <i className="fa-regular fa-clock icon-green" />
-          </div>
-          <div className="card-value">{Math.floor(focusMinutes / 60)}h {focusMinutes % 60}m</div>
-          <div className="card-footer text-green">今天的節奏正在累積</div>
-        </div>
-
-        <div className="card stat-card">
-          <div className="card-header">
-            <h3>番茄鐘完成進度</h3>
-            <span className="dot-indicator green" />
-          </div>
-          <div className="card-value">{completed}/{target}</div>
-          <div className="progress-bar-container">
-            <div className="progress-bar" style={{ width: `${progress}%` }} />
-          </div>
-          <div className="card-footer text-gray">今日目標：{target} 顆番茄鐘</div>
-        </div>
-
-        <div className="card stat-card">
-          <div className="card-header">
-            <h3>連線裝置數</h3>
-            <i className="fa-solid fa-microchip icon-blue" />
-          </div>
-          <div className="card-value">{devices.length}</div>
-          <div className="card-footer text-muted">{devices.length ? "已載入裝置列表" : "目前尚無連線裝置"}</div>
-        </div>
-      </section>
-
-      <section className="chart-section card">
-        <div className="chart-header">
-          <h3>近 7 天專注趨勢</h3>
-          <p>每日專注時間統計</p>
-        </div>
-        <div className="react-chart-bars">
-          {Array.from({ length: 7 }).map((_, index) => {
-            const date = new Date();
-            date.setDate(date.getDate() - (6 - index));
-            const seconds = Number(localStorage.getItem(`focus_history_${date.toDateString()}`) || 0);
-            const minutes = Math.round(seconds / 60);
-            return (
-              <div className="react-chart-bar" key={date.toDateString()}>
-                <span style={{ height: `${Math.max(6, Math.min(100, minutes))}%` }} />
-                <small>{date.getMonth() + 1}/{date.getDate()}</small>
-              </div>
-            );
-          })}
-        </div>
-      </section>
-
-      <div className="action-container">
-        <button className="btn-primary" type="button" onClick={() => navigate("/session")}>
-          <i className="fa-solid fa-stopwatch" /> 快速開始番茄鐘
-        </button>
-      </div>
-    </>
-  );
-}
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/pages/DevicesPage.jsx</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/pages/DevicesPage.jsx frontend/src/pages/DevicesPage.jsx
deleted file mode 100644
index e2922c5..0000000
--- frontend/src/pages/DevicesPage.jsx
+++ /dev/null
@@ -1,323 +0,0 @@
-import { useEffect, useRef, useState } from "react";
-import PageHeader from "../components/PageHeader.jsx";
-import { normalizeList } from "../services/api.js";
-import { deviceApi } from "../services/deviceApi.js";
-
-function parsePairingPayload(rawPayload) {
-  try {
-    return JSON.parse(rawPayload);
-  } catch {
-    return JSON.parse(String(rawPayload).replace(/'/g, '"'));
-  }
-}
-
-function normalizeDiscoveredDevice(payload) {
-  const chipId = payload.chip_id || payload.chipId || payload.id;
-  const deviceType = payload.device_type || payload.type || "other";
-
-  if (!chipId) return null;
-
-  return {
-    ...payload,
-    chip_id: chipId,
-    device_type: deviceType,
-  };
-}
-
-function getDeviceTypeLabel(deviceType) {
-  if (deviceType === "camera") return "camera";
-  if (deviceType === "pomodoro") return "pomodoro";
-  return deviceType || "other";
-}
-
-function getDisplayDeviceName(device) {
-  const typeLabel = getDeviceTypeLabel(device.device_type);
-  const suffix = `-${device.id || device.chip_id}`;
-  const name = device.device_name || typeLabel;
-
-  if (name.endsWith(suffix)) return typeLabel;
-
-  return name;
-}
-
-export default function DevicesPage() {
-  const [pairedDevices, setPairedDevices] = useState([]);
-  const [pendingDevices, setPendingDevices] = useState([]);
-  const [isSearching, setIsSearching] = useState(true);
-  const [message, setMessage] = useState("");
-  const [pairingDeviceIds, setPairingDeviceIds] = useState(new Set());
-  const socketRef = useRef(null);
-  const pairingIdsRef = useRef(new Set());
-  const pairedDeviceIdsRef = useRef(new Set());
-  const reconnectTimerRef = useRef(null);
-
-  async function loadDevices() {
-    try {
-      const data = await deviceApi.list();
-      setPairedDevices(normalizeList(data));
-    } catch {
-      setMessage("");
-      setPairedDevices([]);
-    }
-  }
-
-  useEffect(() => {
-    loadDevices();
-
-    const timerId = window.setInterval(loadDevices, 3000);
-
-    return () => window.clearInterval(timerId);
-  }, []);
-
-  useEffect(() => {
-    const pairedIds = new Set(pairedDevices.map((device) => device.id));
-    pairedDeviceIdsRef.current = pairedIds;
-    setPendingDevices((current) => current.filter((device) => !pairedIds.has(device.chip_id)));
-  }, [pairedDevices]);
-
-  useEffect(() => {
-    if (!isSearching) return undefined;
-
-    let searchActive = true;
-
-    async function startBackendSearch() {
-      try {
-        await deviceApi.setBroadcast("start");
-      } catch (error) {
-        console.warn("啟動廣播失敗 (可能已在執行中):", error);
-      }
-    }
-
-    startBackendSearch();
-
-    return () => {
-      searchActive = false;
-      // 離開頁面或是停止搜尋時，嘗試關閉廣播以節省資源
-      deviceApi.setBroadcast("stop").catch(() => {});
-    };
-  }, [isSearching]);
-
-  useEffect(() => {
-    let shouldReconnect = true;
-
-    async function connectPairingSocket() {
-      if (!shouldReconnect || socketRef.current) return;
-      
-      // 嘗試連線時先清空舊的錯誤訊息
-      setMessage("");
-
-      let socket;
-
-      try {
-        socket = await deviceApi.createPairingSocket();
-      } catch {
-        // 靜默處理，不跳出錯誤提示
-        if (shouldReconnect) {
-          reconnectTimerRef.current = window.setTimeout(connectPairingSocket, 1500);
-        }
-        return;
-      }
-
-      if (!shouldReconnect) {
-        socket.close();
-        return;
-      }
-
-      socketRef.current = socket;
-
-      socket.onmessage = (event) => {
-        try {
-          const device = normalizeDiscoveredDevice(parsePairingPayload(event.data));
-          if (!device) return;
-
-          setPendingDevices((current) => {
-            if (current.some((item) => item.chip_id === device.chip_id)) return current;
-            if (pairedDeviceIdsRef.current.has(device.chip_id)) return current;
-            return [...current, device];
-          });
-        } catch {
-          setMessage("配對訊息解析失敗");
-        }
-      };
-      socket.onerror = () => {
-        setMessage("裝置搜尋連線失敗");
-      };
-      socket.onclose = () => {
-        socketRef.current = null;
-
-        if (shouldReconnect) {
-          reconnectTimerRef.current = window.setTimeout(connectPairingSocket, 1500);
-        }
-      };
-    }
-
-    connectPairingSocket();
-
-    return () => {
-      shouldReconnect = false;
-      if (reconnectTimerRef.current) {
-        window.clearTimeout(reconnectTimerRef.current);
-        reconnectTimerRef.current = null;
-      }
-      socketRef.current?.close();
-      socketRef.current = null;
-    };
-  }, [isSearching]);
-
-  const [confirmingDevice, setConfirmingDevice] = useState(null);
-
-  async function registerDevice(device, requestedByUser = false) {
-    if (!requestedByUser) return;
-
-    if (!device?.chip_id || pairingIdsRef.current.has(device.chip_id) || pairedDeviceIdsRef.current.has(device.chip_id)) return;
-    pairingIdsRef.current.add(device.chip_id);
-    setPairingDeviceIds((current) => new Set(current).add(device.chip_id));
-
-    try {
-      const result = await deviceApi.create({
-        id: device.chip_id,
-        device_name: device.device_name || getDeviceTypeLabel(device.device_type),
-        device_type: device.device_type || "other",
-        is_active: true,
-      });
-      setMessage(result?.key ? `配對成功！` : "配對成功");
-      setPendingDevices((current) => current.filter((item) => item.chip_id !== device.chip_id));
-      loadDevices();
-    } catch (error) {
-      setMessage(error.message || "配對失敗");
-    } finally {
-      pairingIdsRef.current.delete(device.chip_id);
-      setPairingDeviceIds((current) => {
-        const next = new Set(current);
-        next.delete(device.chip_id);
-        return next;
-      });
-    }
-  }
-
-  async function renameDevice(device) {
-    const currentName = getDisplayDeviceName(device);
-    const deviceName = window.prompt("請輸入新的裝置名稱：", currentName);
-    if (!deviceName || deviceName === currentName) return;
-    try {
-      await deviceApi.update(device.id, { device_name: deviceName });
-      loadDevices();
-    } catch (error) {
-      setMessage(error.message || "更新名稱失敗");
-    }
-  }
-
-  async function deleteDevice(device) {
-    if (!window.confirm(`確定刪除 ${getDisplayDeviceName(device)}？`)) return;
-    try {
-      await deviceApi.delete(device.id);
-      loadDevices();
-    } catch (error) {
-      setMessage(error.message || "刪除失敗");
-    }
-  }
-
-  return (
-    <>
-      <PageHeader title="裝置管理" />
-      
-      {/* 🔮 自定義居中確認視窗 (Dead Center Modal) */}
-      {confirmingDevice && (
-        <div className="modal-overlay">
-          <div className="custom-modal animate-pop">
-            <div className="modal-icon"><i className="fa-solid fa-circle-plus"></i></div>
-            <h3>發現新設備：{getDeviceTypeLabel(confirmingDevice.device_type)}</h3>
-            <p>是否要將此設備配對到您的帳號？</p>
-            <div className="modal-actions">
-              <button className="btn-cancel" onClick={() => setConfirmingDevice(null)}>取消</button>
-              <button className="btn-confirm" onClick={() => {
-                registerDevice(confirmingDevice, true);
-                setConfirmingDevice(null);
-              }}>確定配對</button>
-            </div>
-          </div>
-        </div>
-      )}
-
-      <section className="device-stats">
-        <div className="card device-stat-card"><div className="stat-info"><p>已配對裝置</p><h3>{pairedDevices.length}</h3></div><div className="stat-icon icon-green-bg"><i className="fa-solid fa-wifi" /></div></div>
-        <div className="card device-stat-card"><div className="stat-info"><p>待配對裝置</p><h3 className="text-blue">{pendingDevices.length}</h3></div><div className="stat-icon icon-blue-bg"><i className="fa-solid fa-wifi" /></div></div>
-        <div className="card device-stat-card"><div className="stat-info"><p>總裝置數</p><h3>{pairedDevices.length + pendingDevices.length}</h3></div><div className="stat-icon icon-gray-bg"><i className="fa-solid fa-wifi" /></div></div>
-      </section>
-
-      {message && <p className="react-inline-message">{message}</p>}
-
-      <div className="section-title">
-        <div className="flex-between w-full">
-          <h3>待配對裝置</h3>
-          <div className="flex-gap-2">
-            <span className={`badge search-status-badge ${isSearching ? "badge-green" : "badge-gray"}`}>
-              {isSearching ? "搜尋中" : "已停止"}
-            </span>
-            <button 
-              className={`btn-icon-text ${isSearching ? "text-gray" : "text-blue"}`}
-              onClick={() => setIsSearching(!isSearching)}
-              title={isSearching ? "停止搜尋" : "開始搜尋"}
-            >
-              <i className={`fa-solid ${isSearching ? "fa-circle-stop" : "fa-magnifying-glass"}`}></i>
-              {isSearching ? "停止" : "重新搜尋"}
-            </button>
-          </div>
-        </div>
-        <p>偵測到附近裝置後，請按配對完成連接。</p>
-      </div>
-
-      <div className="devices-grid">
-        {pendingDevices.length === 0 && <p className="react-empty-state">正在搜尋附近的裝置...</p>}
-        {pendingDevices.map((device) => (
-          <PendingDeviceCard
-            device={device}
-            isPairing={pairingDeviceIds.has(device.chip_id)}
-            onPair={(deviceToPair) => setConfirmingDevice(deviceToPair)}
-            key={device.chip_id}
-          />
-        ))}
-      </div>
-
-      <div className="section-title mt-8"><h3>已配對裝置</h3></div>
-      <div className="devices-grid">
-        {pairedDevices.length === 0 && <p className="react-empty-state">暫無已配對裝置</p>}
-        {pairedDevices.map((device) => {
-          const online = Boolean(device.is_online);
-          return (
-            <div className="device-card card-green" key={device.id}>
-              <div className="device-header">
-                <h4 className="device-name">
-                  <span>{getDisplayDeviceName(device)}</span>
-                  <span className="react-row-actions">
-                    <button className="btn-edit" type="button" onClick={() => renameDevice(device)}><i className="fa-solid fa-pen" /></button>
-                    <button className="btn-edit" type="button" onClick={() => deleteDevice(device)}><i className="fa-solid fa-trash" /></button>
-                  </span>
-                </h4>
-              </div>
-              <div className="device-body">
-                <div className="device-row"><span className="label">狀態</span><span className={`badge ${online ? "bg-green" : "bg-gray"}`}>{online ? "裝置連線中" : "已斷開連線"}</span></div>
-              </div>
-            </div>
-          );
-        })}
-      </div>
-    </>
-  );
-}
-
-function PendingDeviceCard({ device, isPairing, onPair }) {
-  return (
-    <div className="device-card card-blue">
-      <div className="device-header">
-        <h4 className="device-name">{getDisplayDeviceName(device)}</h4>
-      </div>
-      <div className="device-body">
-        <div className="device-row"><span className="label">狀態</span><span className={`badge ${isPairing ? "bg-blue" : "bg-gray"}`}>{isPairing ? "配對中" : "等待配對"}</span></div>
-      </div>
-      <button className="btn-pair bg-blue w-full" type="button" disabled={isPairing} onClick={() => onPair(device)}>
-        {isPairing ? "配對中" : "配對"}
-      </button>
-    </div>
-  );
-}
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/pages/HistoryPage.jsx</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/pages/HistoryPage.jsx frontend/src/pages/HistoryPage.jsx
deleted file mode 100644
index 424db5c..0000000
--- frontend/src/pages/HistoryPage.jsx
+++ /dev/null
@@ -1,85 +0,0 @@
-import { useEffect, useMemo, useState } from "react";
-import PageHeader from "../components/PageHeader.jsx";
-import { normalizeList } from "../services/api.js";
-import { pomodoroApi } from "../services/pomodoroApi.js";
-
-function sessionDurationSeconds(session) {
-  if (Number.isFinite(Number(session.duration))) return Number(session.duration);
-  if (!session.start_time || !session.end_time) return 0;
-
-  const start = new Date(session.start_time).getTime();
-  const end = new Date(session.end_time).getTime();
-  if (!Number.isFinite(start) || !Number.isFinite(end) || end <= start) return 0;
-
-  return Math.round((end - start) / 1000);
-}
-
-export default function HistoryPage() {
-  const [range, setRange] = useState("month");
-  const [sessions, setSessions] = useState([]);
-  const [message, setMessage] = useState("");
-
-  useEffect(() => {
-    async function load() {
-      try {
-        const data = await pomodoroApi.list();
-        setSessions(normalizeList(data));
-        setMessage("");
-      } catch (error) {
-        setSessions([]);
-        setMessage(error.message || "目前無法取得番茄鐘歷史紀錄。");
-      }
-    }
-    load();
-  }, []);
-
-  const stats = useMemo(() => {
-    const today = new Date().toDateString();
-    const totalFocusSeconds = sessions.reduce((sum, item) => sum + sessionDurationSeconds(item), 0)
-      || Number(localStorage.getItem(`focus_history_${today}`) || localStorage.getItem("totalFocusSeconds") || 0);
-    const totalPomodoros = sessions.length || Number(localStorage.getItem("completedPomodoros") || 0);
-
-    return {
-      focus: `${Math.floor(totalFocusSeconds / 3600)}h ${Math.floor((totalFocusSeconds % 3600) / 60)}m`,
-      pomodoros: totalPomodoros,
-      average: totalPomodoros ? `${Math.round(totalFocusSeconds / totalPomodoros / 60)}m` : "0m",
-    };
-  }, [sessions]);
-
-  return (
-    <>
-      <PageHeader title="歷史紀錄與統計" subtitle="查看番茄鐘紀錄與專注趨勢" />
-      {message && <p className="react-inline-message">{message}</p>}
-
-      <div className="react-range-tabs">
-        {["today", "week", "month"].map((item) => (
-          <button key={item} className={range === item ? "active" : ""} type="button" onClick={() => setRange(item)}>
-            {item === "today" ? "今日" : item === "week" ? "本週" : "本月"}
-          </button>
-        ))}
-      </div>
-
-      <section className="stat-cards">
-        <div className="card stat-card"><div className="card-header"><h3>總專注時間</h3><i className="fa-regular fa-clock icon-green" /></div><div className="card-value">{stats.focus}</div></div>
-        <div className="card stat-card"><div className="card-header"><h3>完成番茄鐘</h3><span className="dot-indicator green" /></div><div className="card-value">{stats.pomodoros} 個</div></div>
-        <div className="card stat-card"><div className="card-header"><h3>平均專注</h3><i className="fa-solid fa-chart-line icon-blue" /></div><div className="card-value">{stats.average}</div></div>
-      </section>
-
-      <section className="chart-section card">
-        <div className="chart-header">
-          <h3>Session 紀錄</h3>
-          <p>資料來源：後端 `/pomodoros/`</p>
-        </div>
-        <div className="react-session-list">
-          {sessions.length === 0 && <p className="react-empty-state">目前沒有番茄鐘紀錄</p>}
-          {sessions.map((session) => (
-            <div className="react-session-item" key={session.id}>
-              <strong>{session.summary || "番茄鐘紀錄"}</strong>
-              <span>{session.start_time ? new Date(session.start_time).toLocaleString() : `#${session.id}`}</span>
-            </div>
-          ))}
-        </div>
-      </section>
-    </>
-  );
-}
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/pages/LoginPage.jsx</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/pages/LoginPage.jsx frontend/src/pages/LoginPage.jsx
deleted file mode 100644
index 6b5ea49..0000000
--- frontend/src/pages/LoginPage.jsx
+++ /dev/null
@@ -1,213 +0,0 @@
-import { useEffect, useState } from "react";
-import { useNavigate } from "react-router-dom";
-import { useAuth } from "../state/AuthContext.jsx";
-
-function stringifyErrorData(data) {
-  if (!data) return "";
-  if (typeof data === "string") return data;
-  if (Array.isArray(data)) return data.map(stringifyErrorData).join(" ");
-  if (typeof data === "object") return Object.values(data).map(stringifyErrorData).join(" ");
-  return String(data);
-}
-
-function getLoginErrorMessage(error) {
-  const source = `${error?.message || ""} ${stringifyErrorData(error?.data)}`.toLowerCase();
-
-  if (
-    source.includes("password") ||
-    source.includes("密碼") ||
-    source.includes("incorrect password") ||
-    source.includes("wrong password")
-  ) {
-    return "帳號密碼輸入錯誤，請確認密碼或使用忘記密碼。";
-  }
-
-  if (
-    source.includes("not found") ||
-    source.includes("does not exist") ||
-    source.includes("not registered") ||
-    source.includes("no active account") ||
-    source.includes("未註冊") ||
-    source.includes("不存在") ||
-    source.includes("找不到")
-  ) {
-    return "您尚未註冊，請先建立帳號。";
-  }
-
-  if (
-    error?.status === 400 ||
-    error?.status === 401 ||
-    source.includes("unable to log in") ||
-    source.includes("provided credentials") ||
-    source.includes("credentials")
-  ) {
-    return "您未註冊或是帳號密碼輸入錯誤。";
-  }
-
-  return error?.message || "登入失敗";
-}
-
-export default function LoginPage({ initialPanel = "login" }) {
-  const navigate = useNavigate();
-  const { isAuthenticated, login, register } = useAuth();
-  const [panel, setPanel] = useState(initialPanel);
-  const [message, setMessage] = useState("");
-  const [isError, setIsError] = useState(false);
-  const [loading, setLoading] = useState(false);
-
-  useEffect(() => {
-    setPanel(initialPanel);
-  }, [initialPanel]);
-
-  useEffect(() => {
-    setMessage("");
-    setIsError(false);
-    setLoading(false);
-  }, [panel]);
-
-  useEffect(() => {
-    if (isAuthenticated) navigate("/dashboard", { replace: true });
-  }, [isAuthenticated, navigate]);
-
-  function showMessage(text, error = false) {
-    setMessage(text);
-    setIsError(error);
-  }
-
-  function switchPanel(nextPanel) {
-    setPanel(nextPanel);
-    setMessage("");
-    setIsError(false);
-    setLoading(false);
-  }
-
-  async function handleLogin(event) {
-    event.preventDefault();
-    const form = new FormData(event.currentTarget);
-    setLoading(true);
-    setIsError(false);
-    showMessage("登入中...");
-    try {
-      await login({
-        id_or_email: form.get("id_or_email"),
-        password: form.get("password"),
-      });
-      showMessage("登入成功，正在前往儀表板。");
-      navigate("/dashboard");
-    } catch (error) {
-      showMessage(getLoginErrorMessage(error), true);
-    } finally {
-      setLoading(false);
-    }
-  }
-
-  async function handleRegister(event) {
-    event.preventDefault();
-    const form = new FormData(event.currentTarget);
-    setLoading(true);
-    setIsError(false);
-    showMessage("建立帳號中...");
-    try {
-      await register({
-        user_id: form.get("user_id"),
-        username: form.get("username"),
-        email: form.get("email"),
-        password: form.get("password"),
-      });
-      showMessage("註冊成功，正在前往儀表板。");
-      navigate("/dashboard");
-    } catch (error) {
-      showMessage(error.message || "註冊失敗", true);
-    } finally {
-      setLoading(false);
-    }
-  }
-
-  return (
-    <main className="auth-page">
-      <section className="auth-intro">
-        <div className="logo-icon auth-logo"><i className="fa-solid fa-stopwatch" /></div>
-        <p className="auth-kicker">Smart Pomodoro AIoT</p>
-        <h1>開始今天的專注節奏</h1>
-        <p>登入後同步番茄鐘、IoT 裝置與專注紀錄。</p>
-      </section>
-
-      <section className="auth-forms" aria-label="登入與註冊">
-        {panel === "login" && (
-          <form className="auth-form auth-login-card" onSubmit={handleLogin}>
-            <div className="auth-form-header">
-              <h2>登入</h2>
-              <p>使用既有帳號回到工作台。</p>
-            </div>
-            <label>
-              帳號 或 Email
-              <input type="text" name="id_or_email" placeholder="帳號 或 name@example.com" required />
-            </label>
-            <label>
-              密碼
-              <input type="password" name="password" placeholder="輸入密碼" autoComplete="current-password" required />
-            </label>
-            <div className="auth-secondary-actions">
-              <button className="auth-text-button" type="button" onClick={() => switchPanel("register")}>註冊</button>
-              <button className="auth-text-button" type="button" onClick={() => switchPanel("forgot")}>忘記密碼？</button>
-            </div>
-            {message && <p className={`auth-message${isError ? " is-error" : ""}`} role="status">{message}</p>}
-            <button className="btn-primary auth-submit" type="submit" disabled={loading}>登入</button>
-          </form>
-        )}
-
-        {panel === "register" && (
-          <form className="auth-form auth-login-card" onSubmit={handleRegister}>
-            <div className="auth-form-header">
-              <h2>註冊</h2>
-              <p>建立帳號後開始管理專注資料。</p>
-            </div>
-            <label>
-              帳號 (User ID)
-              <input type="text" name="user_id" placeholder="僅限英數，如 john123" pattern="[a-zA-Z0-9]+" maxLength="20" required />
-            </label>
-            <label>
-              顯示名稱
-              <input type="text" name="username" placeholder="請輸入顯示名稱" autoComplete="name" required />
-            </label>
-            <label>
-              Email
-              <input type="email" name="email" placeholder="name@example.com" autoComplete="email" required />
-            </label>
-            <label>
-              密碼
-              <input type="password" name="password" placeholder="至少 8 個字元" autoComplete="new-password" minLength="8" required />
-            </label>
-            <div className="auth-secondary-actions">
-              <button className="auth-text-button" type="button" onClick={() => switchPanel("login")}>回到登入</button>
-            </div>
-            {message && <p className={`auth-message${isError ? " is-error" : ""}`} role="status">{message}</p>}
-            <button className="btn-primary auth-submit" type="submit" disabled={loading}>建立帳號</button>
-          </form>
-        )}
-
-        {panel === "forgot" && (
-          <form className="auth-form auth-login-card" onSubmit={(event) => {
-            event.preventDefault();
-            setIsError(false);
-            showMessage("後端目前尚未提供忘記密碼 API，暫時無法送出。", true);
-          }}>
-            <div className="auth-form-header">
-              <h2>忘記密碼</h2>
-              <p>輸入註冊 Email，系統會寄送重設密碼連結。</p>
-            </div>
-            <label>
-              Email
-              <input type="email" name="email" placeholder="name@example.com" autoComplete="email" required />
-            </label>
-            <div className="auth-secondary-actions">
-              <button className="auth-text-button" type="button" onClick={() => switchPanel("login")}>回到登入</button>
-            </div>
-            {message && <p className={`auth-message${isError ? " is-error" : ""}`} role="status">{message}</p>}
-            <button className="btn-primary auth-submit" type="submit">寄送重設連結</button>
-          </form>
-        )}
-      </section>
-    </main>
-  );
-}
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/pages/SessionPage.jsx</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/pages/SessionPage.jsx frontend/src/pages/SessionPage.jsx
deleted file mode 100644
index fca1911..0000000
--- frontend/src/pages/SessionPage.jsx
+++ /dev/null
@@ -1,176 +0,0 @@
-import { useEffect, useMemo, useState } from "react";
-import PageHeader from "../components/PageHeader.jsx";
-import { normalizeList } from "../services/api.js";
-import { deviceApi } from "../services/deviceApi.js";
-
-function readMinutes(key, fallback) {
-  const value = Number(localStorage.getItem(key) || fallback);
-  return Number.isFinite(value) && value > 0 ? value : fallback;
-}
-
-function updateSidebarStatus(text, color = "#10b981") {
-  const status = { text, color };
-  localStorage.setItem("pomodoroStatus", JSON.stringify(status));
-  window.dispatchEvent(new CustomEvent("pomodoro-status-change", { detail: status }));
-}
-
-function getDeviceTypeLabel(deviceType) {
-  if (deviceType === "camera") return "camera";
-  if (deviceType === "pomodoro") return "pomodoro";
-  return deviceType || "other";
-}
-
-function getDisplayDeviceName(device) {
-  if (!device) return "尚未配對";
-
-  const typeLabel = getDeviceTypeLabel(device.device_type);
-  const suffix = `-${device.id}`;
-  const name = device.device_name || typeLabel;
-
-  return name.endsWith(suffix) ? typeLabel : name;
-}
-
-export default function SessionPage() {
-  const [devices, setDevices] = useState([]);
-  const [isRunning, setIsRunning] = useState(false);
-  const [isWorkMode, setIsWorkMode] = useState(true);
-  const [workMinutes] = useState(() => readMinutes("pomodoroWorkMinutes", 25));
-  const [breakMinutes] = useState(() => readMinutes("pomodoroShortBreakMinutes", 5));
-  const [timeLeft, setTimeLeft] = useState(() => readMinutes("pomodoroWorkMinutes", 25) * 60);
-
-  const camera = useMemo(() => devices.find((device) => device.device_type === "camera"), [devices]);
-  const pomodoro = useMemo(() => devices.find((device) => device.device_type === "pomodoro"), [devices]);
-  const totalTime = (isWorkMode ? workMinutes : breakMinutes) * 60;
-  const minutes = String(Math.floor(timeLeft / 60)).padStart(2, "0");
-  const seconds = String(timeLeft % 60).padStart(2, "0");
-
-  useEffect(() => {
-    async function loadDevices() {
-      try {
-        const data = await deviceApi.list();
-        setDevices(normalizeList(data));
-      } catch {
-        setDevices([]);
-      }
-    }
-    
-    // 初始載入
-    loadDevices();
-
-    // 🌟 每 3 秒自動同步一次連線狀態
-    const timerId = window.setInterval(loadDevices, 3000);
-
-    return () => window.clearInterval(timerId);
-  }, []);
-
-  useEffect(() => {
-    if (isRunning) {
-      updateSidebarStatus(isWorkMode ? "專注模式中" : "休息模式中", "#10b981");
-      return;
-    }
-
-    if (timeLeft < totalTime) {
-      updateSidebarStatus("暫停中", "#f59e0b");
-      return;
-    }
-
-    updateSidebarStatus("待機中", "#9ca3af");
-  }, [isRunning, isWorkMode, timeLeft, totalTime]);
-
-  useEffect(() => {
-    if (!isRunning) return undefined;
-    const timer = setInterval(() => {
-      setTimeLeft((current) => {
-        if (current > 1) return current - 1;
-        const nextIsWork = !isWorkMode;
-        setIsWorkMode(nextIsWork);
-        setIsRunning(false);
-        if (isWorkMode) {
-          const count = Number(localStorage.getItem("completedPomodoros") || 0) + 1;
-          localStorage.setItem("completedPomodoros", String(count));
-          localStorage.setItem(`pomodoroCompleteHistory_${new Date().toDateString()}`, String(count));
-        }
-        return (nextIsWork ? workMinutes : breakMinutes) * 60;
-      });
-    }, 1000);
-    return () => clearInterval(timer);
-  }, [breakMinutes, isRunning, isWorkMode, workMinutes]);
-
-  function resetTimer() {
-    setIsRunning(false);
-    setIsWorkMode(true);
-    setTimeLeft(workMinutes * 60);
-    updateSidebarStatus("待機中", "#9ca3af");
-  }
-
-  function renderDeviceStatus(type, device) {
-    const online = Boolean(device && (device.is_online ?? device.is_active));
-    return (
-      <div className="card setting-card device-status-card">
-        <div className="setting-layout">
-          <div className={`setting-icon ${type === "camera" ? "text-blue" : "text-gray"}`}>
-            <i className={`fa-solid ${type === "camera" ? "fa-camera" : "fa-microchip"}`} />
-          </div>
-          <div className="setting-content">
-            <p className="setting-label">{type === "camera" ? "Camera" : "Pomodoros"} 連線狀態</p>
-            <h3 className="device-status-name">{getDisplayDeviceName(device)}</h3>
-          </div>
-          <div className="setting-status">
-            <span className={`badge ${online ? "badge-green" : "badge-gray"}`}>{online ? "已連線" : "未連線"}</span>
-          </div>
-        </div>
-      </div>
-    );
-  }
-
-  return (
-    <>
-      <PageHeader title="番茄鐘" subtitle={`專注 ${workMinutes}m | 休息 ${breakMinutes}m`} center />
-      <div className="timer-container">
-        <div className="timer-circle">
-          <svg className="progress-ring" width="340" height="340">
-            <circle className="progress-ring__bg" cx="170" cy="170" r="150" stroke="#f3f4f6" strokeWidth="24" fill="transparent" />
-            <circle className="progress-ring__circle" cx="170" cy="170" r="150" stroke="#10b981" strokeWidth="24" strokeLinecap="round" fill="transparent" style={{ strokeDasharray: 942, strokeDashoffset: 942 - (timeLeft / totalTime) * 942 }} />
-          </svg>
-          <div className="timer-text">
-            <h1>{minutes}:{seconds}</h1>
-            <p>{isWorkMode ? "專注模式" : "休息模式"}</p>
-          </div>
-        </div>
-      </div>
-
-      <div className="timer-controls">
-        <button className="btn-icon bg-white outline-muted" type="button" onClick={() => setIsRunning((value) => !value)}>
-          <i className={`fa-solid ${isRunning ? "fa-pause" : "fa-play"}`} />
-        </button>
-        <button className="btn-primary btn-large" type="button" onClick={() => setIsRunning((value) => !value)}>
-          {isRunning ? "暫停" : isWorkMode ? "開始專注" : "開始休息"}
-        </button>
-        <button className="btn-icon bg-blue text-white" type="button" onClick={resetTimer}>
-          <i className="fa-solid fa-rotate-right" />
-        </button>
-      </div>
-
-      <div className="settings-cards">
-        <div className="device-status-grid">
-          {renderDeviceStatus("camera", camera)}
-          {renderDeviceStatus("pomodoros", pomodoro)}
-        </div>
-        <div className="card setting-card">
-          <div className="setting-layout">
-            <div className="setting-icon text-blue"><i className="fa-solid fa-camera" /></div>
-            <div className="setting-content w-full">
-              <p className="setting-label">AI 攝影機疲勞偵測</p>
-              <div className="progress-row">
-                <span className="pl-label">專注度</span>
-                <span className="text-green font-bold text-sm">0%</span>
-              </div>
-              <div className="progress-bar-container"><div className="progress-bar" style={{ width: "0%" }} /></div>
-              <p className="status-text text-gray text-xs mt-2"><span className="dot-indicator green inline-dot" /> 番茄鐘 WebSocket 已列入 API 文件，前端待接入即時控制</p>
-            </div>
-          </div>
-        </div>
-      </div>
-    </>
-  );
-}
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/pages/SettingsPage.jsx</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/pages/SettingsPage.jsx frontend/src/pages/SettingsPage.jsx
deleted file mode 100644
index 35174f7..0000000
--- frontend/src/pages/SettingsPage.jsx
+++ /dev/null
@@ -1,166 +0,0 @@
-import { useEffect, useState } from "react";
-import PageHeader from "../components/PageHeader.jsx";
-import { fileApi } from "../services/fileApi.js";
-import { userApi } from "../services/userApi.js";
-import { useAuth } from "../state/AuthContext.jsx";
-
-export default function SettingsPage() {
-  const { user, setUser, logout } = useAuth();
-  const [profile, setProfile] = useState(() => ({
-    username: user?.username || "",
-    email: user?.email || "",
-    avatar: user?.profile_picture || "",
-  }));
-  const [isProfileLoading, setIsProfileLoading] = useState(Boolean(user?.user_id));
-  const [avatarFile, setAvatarFile] = useState(null);
-  const [message, setMessage] = useState("");
-  const [settings, setSettings] = useState(() => ({
-    focus: localStorage.getItem("pomodoroWorkMinutes") || "25",
-    shortBreak: localStorage.getItem("pomodoroShortBreakMinutes") || "5",
-    longBreak: localStorage.getItem("pomodoroLongBreakMinutes") || "15",
-    dailyTarget: localStorage.getItem("pomodoroDailyTarget") || "8",
-    theme: localStorage.getItem("appTheme") || "light",
-  }));
-
-  useEffect(() => {
-    async function loadProfile() {
-      if (!user?.user_id) {
-        setIsProfileLoading(false);
-        return;
-      }
-      setIsProfileLoading(true);
-      try {
-        const data = await userApi.get(user.user_id);
-        setUser(data);
-        localStorage.setItem("smartPomodoroUser", JSON.stringify(data));
-        setProfile({
-          username: data.username || "",
-          email: data.email || "",
-          avatar: data.profile_picture || "",
-        });
-      } catch (error) {
-        setMessage(error.message || "個人資料載入失敗");
-      } finally {
-        setIsProfileLoading(false);
-      }
-    }
-    loadProfile();
-  }, [setUser, user?.user_id]);
-
-  function handleAvatarChange(event) {
-    const file = event.target.files?.[0];
-    if (!file) return;
-    setAvatarFile(file);
-    setProfile((current) => ({ ...current, avatar: URL.createObjectURL(file) }));
-  }
-
-  async function saveProfile() {
-    if (!user?.user_id) return;
-    try {
-      let avatarId = null;
-      if (avatarFile) {
-        const upload = await fileApi.uploadImages(avatarFile);
-        avatarId = upload?.images_pk?.[0] || null;
-      }
-
-      const payload = {
-        username: profile.username,
-        email: profile.email,
-      };
-      if (avatarId) payload.profile_picture_id = avatarId;
-
-      const updated = await userApi.update(user.user_id, payload);
-      setUser(updated);
-      localStorage.setItem("smartPomodoroUser", JSON.stringify(updated));
-      setMessage("個人資料已更新");
-    } catch (error) {
-      setMessage(error.message || "儲存失敗");
-    }
-  }
-
-  function savePomodoroSettings() {
-    localStorage.setItem("pomodoroWorkMinutes", settings.focus);
-    localStorage.setItem("pomodoroShortBreakMinutes", settings.shortBreak);
-    localStorage.setItem("pomodoroLongBreakMinutes", settings.longBreak);
-    localStorage.setItem("pomodoroDailyTarget", settings.dailyTarget);
-    localStorage.setItem("appTheme", settings.theme);
-    localStorage.setItem("pomodoroSettingsUpdatedAt", Date.now().toString());
-    setMessage("番茄鐘設定已儲存");
-  }
-
-  async function deleteAccount() {
-    if (!user?.user_id || !window.confirm("確定要刪除帳號？")) return;
-    try {
-      await userApi.delete(user.user_id);
-      await logout();
-      window.location.href = "/login";
-    } catch (error) {
-      setMessage(error.message || "刪除帳號失敗");
-    }
-  }
-
-  return (
-    <>
-      <PageHeader title="個人設定" subtitle="管理您的帳號與偏好設定" />
-      {message && <p className="react-inline-message">{message}</p>}
-
-      <div className="card settings-card mb-24">
-        <h3 className="settings-card-title"><i className="fa-regular fa-user" /> 個人資料</h3>
-        {isProfileLoading ? (
-          <p className="settings-hint">個人資料載入中...</p>
-        ) : (
-          <>
-            <div className="settings-profile-row">
-              {profile.avatar ? (
-                <img src={profile.avatar} alt="User Avatar" className="settings-avatar" />
-              ) : (
-                <div className="settings-avatar settings-avatar-placeholder">
-                  <i className="fa-regular fa-user" />
-                </div>
-              )}
-              <div className="settings-profile-actions">
-                <label className="settings-btn-outline">
-                  更換頭像
-                  <input type="file" accept="image/png, image/jpeg" hidden onChange={handleAvatarChange} />
-                </label>
-                <p className="settings-hint">支援 JPG、PNG 格式，建議尺寸 400x400px</p>
-              </div>
-            </div>
-            <div className="settings-form-row">
-              <div className="form-group flex-1">
-                <label>顯示名稱</label>
-                <input className="settings-input" value={profile.username} onChange={(event) => setProfile({ ...profile, username: event.target.value })} />
-              </div>
-              <div className="form-group flex-1">
-                <label>電子郵件</label>
-                <input className="settings-input" type="email" value={profile.email} onChange={(event) => setProfile({ ...profile, email: event.target.value })} />
-              </div>
-            </div>
-            <button className="settings-btn-save" type="button" onClick={saveProfile}>儲存變更</button>
-          </>
-        )}
-      </div>
-
-      <div className="card settings-card mb-24">
-        <h3 className="settings-card-title"><i className="fa-regular fa-clock" /> 番茄鐘設定</h3>
-        <div className="settings-form-row pt-16">
-          <div className="form-group flex-1"><label>專注時間</label><input className="settings-input" type="number" min="1" value={settings.focus} onChange={(event) => setSettings({ ...settings, focus: event.target.value })} /></div>
-          <div className="form-group flex-1"><label>短休息</label><input className="settings-input" type="number" min="1" value={settings.shortBreak} onChange={(event) => setSettings({ ...settings, shortBreak: event.target.value })} /></div>
-          <div className="form-group flex-1"><label>長休息</label><input className="settings-input" type="number" min="1" value={settings.longBreak} onChange={(event) => setSettings({ ...settings, longBreak: event.target.value })} /></div>
-        </div>
-        <div className="form-group react-narrow-field"><label>每日目標</label><input className="settings-input" type="number" min="1" value={settings.dailyTarget} onChange={(event) => setSettings({ ...settings, dailyTarget: event.target.value })} /></div>
-        <button className="settings-btn-save mt-24" type="button" onClick={savePomodoroSettings}>儲存番茄鐘設定</button>
-      </div>
-
-      <div className="card settings-card mb-24">
-        <h3 className="settings-card-title"><i className="fa-solid fa-palette" /> 外觀設定</h3>
-        <div className="form-group"><label>主題模式</label><select className="settings-input" value={settings.theme} onChange={(event) => setSettings({ ...settings, theme: event.target.value })}><option value="light">淺色</option><option value="dark">深色</option><option value="auto">跟隨系統</option></select></div>
-      </div>
-
-      <div className="card settings-card mb-32">
-        <h3 className="settings-card-title"><i className="fa-solid fa-lock" /> 隱私與安全</h3>
-        <button className="settings-btn-action action-danger mt-8" type="button" onClick={deleteAccount}>刪除帳號</button>
-      </div>
-    </>
-  );
-}
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/services/authApi.js</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/services/authApi.js frontend/src/services/authApi.js
deleted file mode 100644
index 4dc861e..0000000
--- frontend/src/services/authApi.js
+++ /dev/null
@@ -1,46 +0,0 @@
-import { apiFetch } from "./api";
-
-function persistAuth(data) {
-  if (!data?.token || !data?.user) {
-    throw new Error("登入回應缺少認證 token 或用戶資訊");
-  }
-
-  localStorage.setItem("smartPomodoroToken", data.token);
-  localStorage.setItem("smartPomodoroUser", JSON.stringify(data.user));
-
-  if (data.expiry) {
-    localStorage.setItem("smartPomodoroTokenExpiry", data.expiry);
-  } else {
-    localStorage.removeItem("smartPomodoroTokenExpiry");
-  }
-}
-
-export const authApi = {
-  async login(payload) {
-    const data = await apiFetch("/accounts/login/", {
-      method: "POST",
-      body: JSON.stringify(payload),
-    });
-    persistAuth(data);
-    return data;
-  },
-
-  async register(payload) {
-    const data = await apiFetch("/accounts/register/", {
-      method: "POST",
-      body: JSON.stringify(payload),
-    });
-    persistAuth(data);
-    return data;
-  },
-
-  async logout() {
-    try {
-      await apiFetch("/accounts/logout/", { method: "POST" });
-    } finally {
-      localStorage.removeItem("smartPomodoroToken");
-      localStorage.removeItem("smartPomodoroUser");
-      localStorage.removeItem("smartPomodoroTokenExpiry");
-    }
-  },
-};
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/services/deviceApi.js</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/services/deviceApi.js frontend/src/services/deviceApi.js
deleted file mode 100644
index f2e8ef5..0000000
--- frontend/src/services/deviceApi.js
+++ /dev/null
@@ -1,96 +0,0 @@
-/**
- * deviceApi.js - 處理所有 IoT 裝置相關請求
- */
-import { apiFetch, resolveWsBaseUrl } from './api';
-
-export const deviceApi = {
-  /**
-   * 獲取裝置列表
-   */
-  async list(params = {}) {
-    const query = new URLSearchParams(params).toString();
-    const url = `/devices/${query ? '?' + query : ''}`;
-    return await apiFetch(url);
-  },
-
-  /**
-   * 取得單一裝置
-   */
-  async get(deviceId) {
-    return await apiFetch(`/devices/${deviceId}/`);
-  },
-
-  /**
-   * 註冊/配對新裝置
-   */
-  async create(payload) {
-    return await apiFetch('/devices/', {
-      method: 'POST',
-      body: JSON.stringify(payload)
-    });
-  },
-
-  /**
-   * 更新裝置名稱
-   */
-  async update(deviceId, payload) {
-    return await apiFetch(`/devices/${deviceId}/`, {
-      method: 'PATCH',
-      body: JSON.stringify(payload)
-    });
-  },
-
-  /**
-   * 刪除裝置
-   */
-  async delete(deviceId) {
-    return await apiFetch(`/devices/${deviceId}/`, {
-      method: 'DELETE'
-    });
-  },
-
-  /**
-   * ESP32 查詢裝置 key 產生狀態
-   */
-  async checkKey(deviceId) {
-    return await apiFetch(`/devices/check_key/${deviceId}/`);
-  },
-
-  /**
-   * 獲取廣播搜尋狀態
-   */
-  async getBroadcastStatus() {
-    const data = await apiFetch('/devices/broadcast/');
-    return Boolean(data?.is_broadcasting);
-  },
-
-  /**
-   * 切換廣播搜尋 (start/stop)
-   */
-  async setBroadcast(action) {
-    return await apiFetch('/devices/broadcast/', {
-      method: 'POST',
-      body: JSON.stringify({ action })
-    });
-  },
-
-  /**
-   * 建立配對 WebSocket
-   */
-  async createPairingSocket() {
-    const wsBaseUrl = await resolveWsBaseUrl();
-    const url = `${wsBaseUrl}/devices/ws/pairing/`;
-    const socket = new WebSocket(url);
-    socket.pairingUrl = url;
-    return socket;
-  },
-
-  /**
-   * 裝置狀態 WebSocket：裝置連線後會更新 is_online 與 last_seen
-   */
-  async createStatusSocket(deviceId) {
-    const wsBaseUrl = await resolveWsBaseUrl();
-    const url = `${wsBaseUrl}/devices/ws/status/${deviceId}/`;
-    return new WebSocket(url);
-  }
-};
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/services/fileApi.js</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/services/fileApi.js frontend/src/services/fileApi.js
deleted file mode 100644
index f263987..0000000
--- frontend/src/services/fileApi.js
+++ /dev/null
@@ -1,29 +0,0 @@
-import { apiFetch } from "./api";
-
-export const fileApi = {
-  async list() {
-    return await apiFetch("/filesmanage/images/");
-  },
-
-  async uploadImages(files, purpose = "USER_PROFILE") {
-    const formData = new FormData();
-    const fileList = files instanceof FileList || Array.isArray(files) ? files : [files];
-
-    Array.from(fileList).forEach((file) => {
-      formData.append("files", file);
-    });
-    formData.append("purpose", purpose);
-
-    return await apiFetch("/filesmanage/images/", {
-      method: "POST",
-      body: formData,
-    });
-  },
-
-  async delete(ids) {
-    const query = Array.isArray(ids) ? ids.join(",") : ids;
-    return await apiFetch(`/filesmanage/images/?ids=${encodeURIComponent(query)}`, {
-      method: "DELETE",
-    });
-  },
-};
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/services/pomodoroApi.js</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/services/pomodoroApi.js frontend/src/services/pomodoroApi.js
deleted file mode 100644
index c670bf3..0000000
--- frontend/src/services/pomodoroApi.js
+++ /dev/null
@@ -1,79 +0,0 @@
-import { getWsBaseUrl, apiFetch } from "./api";
-
-export const pomodoroApi = {
-  async list(params = {}) {
-    const query = new URLSearchParams(params).toString();
-    return await apiFetch(`/pomodoros/${query ? `?${query}` : ""}`);
-  },
-
-  async create(payload) {
-    return await apiFetch("/pomodoros/", {
-      method: "POST",
-      body: JSON.stringify(payload),
-    });
-  },
-
-  async get(id) {
-    return await apiFetch(`/pomodoros/${id}/`);
-  },
-
-  async update(id, payload) {
-    return await apiFetch(`/pomodoros/${id}/`, {
-      method: "PUT",
-      body: JSON.stringify(payload),
-    });
-  },
-
-  async patch(id, payload) {
-    return await apiFetch(`/pomodoros/${id}/`, {
-      method: "PATCH",
-      body: JSON.stringify(payload),
-    });
-  },
-
-  async delete(id) {
-    return await apiFetch(`/pomodoros/${id}/`, {
-      method: "DELETE",
-    });
-  },
-
-  async listTags(params = {}) {
-    const query = new URLSearchParams(params).toString();
-    return await apiFetch(`/pomodoros/tags/${query ? `?${query}` : ""}`);
-  },
-
-  async createTag(payload) {
-    return await apiFetch("/pomodoros/tags/", {
-      method: "POST",
-      body: JSON.stringify(payload),
-    });
-  },
-
-  async getTag(id) {
-    return await apiFetch(`/pomodoros/tags/${id}/`);
-  },
-
-  async updateTag(id, payload) {
-    return await apiFetch(`/pomodoros/tags/${id}/`, {
-      method: "PUT",
-      body: JSON.stringify(payload),
-    });
-  },
-
-  async patchTag(id, payload) {
-    return await apiFetch(`/pomodoros/tags/${id}/`, {
-      method: "PATCH",
-      body: JSON.stringify(payload),
-    });
-  },
-
-  async deleteTag(id) {
-    return await apiFetch(`/pomodoros/tags/${id}/`, {
-      method: "DELETE",
-    });
-  },
-
-  createTimerSocket() {
-    return new WebSocket(`${getWsBaseUrl()}/pomodoros/ws/timer/`);
-  },
-};
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 frontend/src/services/userApi.js</summary>

    ```diff
commit cadc7a26d2fe1c4433fea147544018d5d24009fe
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 22:51:08 2026 +0800

    分類 後端已串接資料夾
    優化自動開發紀錄內容
    番茄鐘demo 增加cam板塊

diff --git frontend/src/services/userApi.js frontend/src/services/userApi.js
deleted file mode 100644
index 175e054..0000000
--- frontend/src/services/userApi.js
+++ /dev/null
@@ -1,29 +0,0 @@
-import { apiFetch } from "./api";
-
-export const userApi = {
-  async list(params = {}) {
-    const query = new URLSearchParams(params).toString();
-    return await apiFetch(`/accounts/users/${query ? `?${query}` : ""}`);
-  },
-
-  async get(userId) {
-    return await apiFetch(`/accounts/users/${userId}/`);
-  },
-
-  async update(userId, payload) {
-    return await apiFetch(`/accounts/users/${userId}/`, {
-      method: "PUT",
-      body: JSON.stringify(payload),
-    });
-  },
-
-  async delete(userId) {
-    return await apiFetch(`/accounts/users/${userId}/`, {
-      method: "DELETE",
-    });
-  },
-
-  async check(userIdOrEmail) {
-    return await apiFetch(`/accounts/users/check/${encodeURIComponent(userIdOrEmail)}/`);
-  },
-};
    ```
    </details>
    <details style='margin-left: 20px; border-left: 2px solid #eee; padding-left: 10px;'>
    <summary>📄 "frontend/\345\211\215\345\276\214\347\253\257\344\270\262\346\216\245\344\273\243\350\276\246\346\270\205\345\226\256.md"</summary>

    ```diff

    ```
    </details>
</details>

---

## 📅 2026-04-22 23:37:36 +0800
- **訊息**: 推版
- **Commit ID**: `7fedb87`
<details>
<summary>📂 查看變動目錄結構 (點擊展開內容)</summary>

    <details style='margin-left: 20px; margin-bottom: 5px; border-left: 2px solid #ddd; padding-left: 10px;'>
    <summary>📁 "frontend/\345\205\250\347\263\273\347\265\261\345\225\237\345\213\225\345\256\214\345\205\250\346\211\213\345\206/</summary>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 212.md"</summary>

        ```diff

        ```
        </details>
    </details>
    <details style='margin-left: 20px; margin-bottom: 5px; border-left: 2px solid #ddd; padding-left: 10px;'>
    <summary>📁 "frontend/\345\211\215\345\276\214\347\253\257\344\270\262\346\216\245\344\273\243\350\276\246\346\270\205\345\226/</summary>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 256.md"</summary>

        ```diff

        ```
        </details>
    </details>
    <details style='margin-left: 20px; margin-bottom: 5px; border-left: 2px solid #ddd; padding-left: 10px;'>
    <summary>📁 backend/smart_pomodoro/</summary>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 settings.py</summary>

        ```diff
commit 7fedb8790dd38b4a412d5aa95479ffab5930f68a
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 23:37:36 2026 +0800

    推版

diff --git backend/smart_pomodoro/settings.py backend/smart_pomodoro/settings.py
index c34f2e4..0cb3546 100644
--- backend/smart_pomodoro/settings.py
+++ backend/smart_pomodoro/settings.py
@@ -246,14 +246,7 @@ DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
 
 CHANNEL_LAYERS = {
     "default": {
-        # 使用標準的 Redis 頻道層
-        "BACKEND": "channels_redis.core.RedisChannelLayer",
-        "CONFIG": {
-            # 指定 Redis 伺服器的位址與 Port
-            # 如果 Redis 與 Django 在同一台機器，通常是 127.0.0.1 或 localhost
-            "hosts": [("127.0.0.1", 6379)],
-            # (選用) 如果您的 Redis 有設定密碼：
-            # "hosts": ["redis://:your_password@127.0.0.1:6379/0"],
-        },
+        # 本地開發改用記憶體頻道層，免除 Windows 安裝 Redis 的麻煩
+        "BACKEND": "channels.layers.InMemoryChannelLayer"
     },
 }
        ```
        </details>
    </details>
    <details style='margin-left: 20px; margin-bottom: 5px; border-left: 2px solid #ddd; padding-left: 10px;'>
    <summary>📁 frontend/src/features/devices/</summary>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 DashboardPage.jsx</summary>

        ```diff
commit 7fedb8790dd38b4a412d5aa95479ffab5930f68a
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 23:37:36 2026 +0800

    推版

diff --git frontend/src/features/devices/DashboardPage.jsx frontend/src/features/devices/DashboardPage.jsx
index 1d96ea6..6ecc03f 100644
--- frontend/src/features/devices/DashboardPage.jsx
+++ frontend/src/features/devices/DashboardPage.jsx
@@ -4,6 +4,7 @@ import { useNavigate } from "react-router-dom";
 import PageHeader from "../../components/PageHeader.jsx";
 import { normalizeList } from "../../services/api.js";
 import { deviceApi } from "./deviceApi.js";
+import { pomodoroApi } from "../pomodoro/pomodoroApi.js";
 
 function getTarget() {
   const value = Number(localStorage.getItem("pomodoroDailyTarget") || 8);
@@ -13,10 +14,9 @@ function getTarget() {
 export default function DashboardPage() {
   const navigate = useNavigate();
   const [devices, setDevices] = useState([]);
-  const [focusMinutes, setFocusMinutes] = useState(0);
-  const completed = Number(localStorage.getItem("completedPomodoros") || 0);
+  const [summary, setSummary] = useState({ focus_minutes: 0, completed_count: 0 });
   const target = getTarget();
-  const progress = Math.min(100, Math.round((completed / target) * 100));
+  const progress = Math.min(100, Math.round((summary.completed_count / target) * 100));
 
   useEffect(() => {
     async function load() {
@@ -27,9 +27,19 @@ export default function DashboardPage() {
         setDevices([]);
       }
 
-      const todayKey = new Date().toDateString();
-      const seconds = Number(localStorage.getItem(`focus_history_${todayKey}`) || localStorage.getItem("totalFocusSeconds") || 0);
-      setFocusMinutes(Math.round(seconds / 60));
+      try {
+        const today = new Date();
+        const dateStr = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, '0')}-${String(today.getDate()).padStart(2, '0')}`;
+        const summaryData = await pomodoroApi.getSummary({ start_date: dateStr, end_date: dateStr });
+        if (summaryData) {
+          setSummary({
+            focus_minutes: summaryData.focus_minutes || 0,
+            completed_count: summaryData.completed_count || 0,
+          });
+        }
+      } catch (error) {
+        console.error("Failed to fetch summary:", error);
+      }
     }
 
     load();
@@ -47,7 +57,7 @@ export default function DashboardPage() {
             <h3>今日專注時間</h3>
             <i className="fa-regular fa-clock icon-green" />
           </div>
-          <div className="card-value">{Math.floor(focusMinutes / 60)}h {focusMinutes % 60}m</div>
+          <div className="card-value">{Math.floor(summary.focus_minutes / 60)}h {summary.focus_minutes % 60}m</div>
           <div className="card-footer text-green">今天的節奏正在累積</div>
         </div>
 
@@ -56,7 +66,7 @@ export default function DashboardPage() {
             <h3>番茄鐘完成進度</h3>
             <span className="dot-indicator green" />
           </div>
-          <div className="card-value">{completed}/{target}</div>
+          <div className="card-value">{summary.completed_count}/{target}</div>
           <div className="progress-bar-container">
             <div className="progress-bar" style={{ width: `${progress}%` }} />
           </div>
        ```
        </details>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 SessionPage.jsx</summary>

        ```diff
commit 7fedb8790dd38b4a412d5aa95479ffab5930f68a
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 23:37:36 2026 +0800

    推版

diff --git frontend/src/features/devices/SessionPage.jsx frontend/src/features/devices/SessionPage.jsx
index 7698f5f..a8bc2ff 100644
--- frontend/src/features/devices/SessionPage.jsx
+++ frontend/src/features/devices/SessionPage.jsx
@@ -1,8 +1,10 @@
-// 後端路由: GET /devices/
+// 後端路由: GET /devices/ (初始載入一次)
+//           WS /devices/ws/status/{deviceId}/ (即時連線狀態)
 import { useEffect, useMemo, useState } from "react";
 import PageHeader from "../../components/PageHeader.jsx";
 import { normalizeList } from "../../services/api.js";
 import { deviceApi } from "./deviceApi.js";
+import { useDeviceStatusSocket } from "./ws-status/DeviceStatusSocket.jsx";
 
 function readMinutes(key, fallback) {
   const value = Number(localStorage.getItem(key) || fallback);
@@ -39,12 +41,17 @@ export default function SessionPage() {
   const [breakMinutes] = useState(() => readMinutes("pomodoroShortBreakMinutes", 5));
   const [timeLeft, setTimeLeft] = useState(() => readMinutes("pomodoroWorkMinutes", 25) * 60);
 
-  const camera = useMemo(() => devices.find((device) => device.device_type === "camera"), [devices]);
-  const pomodoro = useMemo(() => devices.find((device) => device.device_type === "pomodoro"), [devices]);
+  const camera = useMemo(() => devices.find((d) => d.device_type === "camera"), [devices]);
+  const pomodoro = useMemo(() => devices.find((d) => d.device_type === "pomodoro"), [devices]);
   const totalTime = (isWorkMode ? workMinutes : breakMinutes) * 60;
   const minutes = String(Math.floor(timeLeft / 60)).padStart(2, "0");
   const seconds = String(timeLeft % 60).padStart(2, "0");
 
+  // WS 即時連線狀態（取代 3 秒輪詢）
+  const { isOnline: cameraOnline } = useDeviceStatusSocket(camera?.id);
+  const { isOnline: pomodoroOnline } = useDeviceStatusSocket(pomodoro?.id);
+
+  // 只在 mount 時載入一次裝置清單，取得 id 後由 WS 接手狀態
   useEffect(() => {
     async function loadDevices() {
       try {
@@ -54,10 +61,7 @@ export default function SessionPage() {
         setDevices([]);
       }
     }
-
     loadDevices();
-    const timerId = window.setInterval(loadDevices, 3000);
-    return () => window.clearInterval(timerId);
   }, []);
 
   useEffect(() => {
@@ -100,8 +104,7 @@ export default function SessionPage() {
     updateSidebarStatus("待機中", "#9ca3af");
   }
 
-  function renderDeviceStatus(type, device) {
-    const online = Boolean(device && (device.is_online ?? device.is_active));
+  function renderDeviceStatus(type, device, online) {
     return (
       <div className="card setting-card device-status-card">
         <div className="setting-layout">
@@ -137,10 +140,10 @@ export default function SessionPage() {
       </div>
 
       <div className="timer-controls">
-        <button className="btn-icon bg-white outline-muted" type="button" onClick={() => setIsRunning((value) => !value)}>
+        <button className="btn-icon bg-white outline-muted" type="button" onClick={() => setIsRunning((v) => !v)}>
           <i className={`fa-solid ${isRunning ? "fa-pause" : "fa-play"}`} />
         </button>
-        <button className="btn-primary btn-large" type="button" onClick={() => setIsRunning((value) => !value)}>
+        <button className="btn-primary btn-large" type="button" onClick={() => setIsRunning((v) => !v)}>
           {isRunning ? "暫停" : isWorkMode ? "開始專注" : "開始休息"}
         </button>
         <button className="btn-icon bg-blue text-white" type="button" onClick={resetTimer}>
@@ -150,8 +153,8 @@ export default function SessionPage() {
 
       <div className="settings-cards">
         <div className="device-status-grid">
-          {renderDeviceStatus("camera", camera)}
-          {renderDeviceStatus("pomodoros", pomodoro)}
+          {renderDeviceStatus("camera", camera, cameraOnline)}
+          {renderDeviceStatus("pomodoros", pomodoro, pomodoroOnline)}
         </div>
         <div className="card setting-card">
           <div className="setting-layout">
        ```
        </details>
    </details>
    <details style='margin-left: 20px; margin-bottom: 5px; border-left: 2px solid #ddd; padding-left: 10px;'>
    <summary>📁 frontend/src/features/devices/ws-status/</summary>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 DeviceStatusSocket.jsx</summary>

        ```diff
commit 7fedb8790dd38b4a412d5aa95479ffab5930f68a
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 23:37:36 2026 +0800

    推版

diff --git frontend/src/features/devices/ws-status/DeviceStatusSocket.jsx frontend/src/features/devices/ws-status/DeviceStatusSocket.jsx
new file mode 100644
index 0000000..bc8b2e3
--- /dev/null
+++ frontend/src/features/devices/ws-status/DeviceStatusSocket.jsx
@@ -0,0 +1,87 @@
+// 後端路由: WS /devices/ws/status/{deviceId}/
+// 接收格式:
+//   { status: "alive", datetime: [...] }          → 啟動確認，裝置上線
+//   { type: "pong", status: "alive", ... }        → 心跳回應，裝置上線
+//   { type: "pomo_cmd", action: "pause|resume" }  → AI 指令 (ESP32 端用)
+//   { type: "error", code: "AUTH_FAILED" }        → 認證失敗，停止重連
+import { useEffect, useRef, useState } from "react";
+import { deviceApi } from "../deviceApi.js";
+
+export function useDeviceStatusSocket(deviceId) {
+  const socketRef = useRef(null);
+  const reconnectTimerRef = useRef(null);
+  const activeRef = useRef(false);
+  const [isOnline, setIsOnline] = useState(false);
+  const [lastSeen, setLastSeen] = useState(null);
+
+  useEffect(() => {
+    if (!deviceId) return;
+
+    activeRef.current = true;
+
+    async function connect() {
+      if (!activeRef.current) return;
+
+      socketRef.current?.close();
+      socketRef.current = null;
+
+      let socket;
+      try {
+        socket = await deviceApi.createStatusSocket(deviceId);
+      } catch {
+        if (activeRef.current) {
+          reconnectTimerRef.current = setTimeout(connect, 5000);
+        }
+        return;
+      }
+
+      if (!activeRef.current) {
+        socket.close();
+        return;
+      }
+
+      socketRef.current = socket;
+
+      socket.onmessage = (event) => {
+        try {
+          const msg = JSON.parse(event.data);
+
+          if (msg.status === "alive" || msg.type === "pong") {
+            setIsOnline(true);
+            setLastSeen(new Date());
+            return;
+          }
+
+          if (msg.type === "error" && msg.code === "AUTH_FAILED") {
+            activeRef.current = false;
+          }
+        } catch {
+          // 忽略無法解析的訊息
+        }
+      };
+
+      socket.onerror = () => {
+        // onerror 之後一定會觸發 onclose，在 onclose 處理重連
+      };
+
+      socket.onclose = () => {
+        socketRef.current = null;
+        setIsOnline(false);
+        if (activeRef.current) {
+          reconnectTimerRef.current = setTimeout(connect, 5000);
+        }
+      };
+    }
+
+    connect();
+
+    return () => {
+      activeRef.current = false;
+      clearTimeout(reconnectTimerRef.current);
+      socketRef.current?.close();
+      socketRef.current = null;
+    };
+  }, [deviceId]);
+
+  return { isOnline, lastSeen };
+}
        ```
        </details>
    </details>
    <details style='margin-left: 20px; margin-bottom: 5px; border-left: 2px solid #ddd; padding-left: 10px;'>
    <summary>📁 frontend/src/features/pomodoro/heatmap/</summary>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 HeatmapChart.jsx</summary>

        ```diff
commit 7fedb8790dd38b4a412d5aa95479ffab5930f68a
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 23:37:36 2026 +0800

    推版

diff --git frontend/src/features/pomodoro/heatmap/HeatmapChart.jsx frontend/src/features/pomodoro/heatmap/HeatmapChart.jsx
index 493ee03..d1a6637 100644
--- frontend/src/features/pomodoro/heatmap/HeatmapChart.jsx
+++ frontend/src/features/pomodoro/heatmap/HeatmapChart.jsx
@@ -1,13 +1,4 @@
-// TODO: 待串接
-// 後端路由: GET /pomodoros/heatmap/?year=2026&month=4
-// 回傳格式: number[] — 每天的專注分鐘數，陣列長度 = 當月天數
-// 用於: HistoryPage — 月份熱力圖
-//
-// 需要在 pomodoroApi.js 新增:
-//   async getHeatmap({ year, month }) {
-//     return await apiFetch(`/pomodoros/heatmap/?year=${year}&month=${month}`);
-//   }
-
+// 後端路由: GET /pomodoros/heatmap/?year=YYYY&month=M
 import { useEffect, useState } from "react";
 import { pomodoroApi } from "../pomodoroApi.js";
 
@@ -16,16 +7,18 @@ export default function HeatmapChart({ year, month }) {
 
   useEffect(() => {
     async function load() {
-      // TODO: 實作 API 呼叫
-      // const data = await pomodoroApi.getHeatmap({ year, month });
-      // setDays(data); // data 是 number[] 例如 [0, 25, 50, 0, ...]
+      try {
+        const data = await pomodoroApi.getHeatmap({ year, month });
+        setDays(Array.isArray(data) ? data : []);
+      } catch (error) {
+        console.error("Failed to load heatmap:", error);
+      }
     }
     load();
   }, [year, month]);
 
   return (
     <div className="heatmap-grid">
-      {/* TODO: 串接後依 days 陣列渲染每日色塊 */}
       {days.map((minutes, index) => (
         <div
           key={index}
        ```
        </details>
    </details>
    <details style='margin-left: 20px; margin-bottom: 5px; border-left: 2px solid #ddd; padding-left: 10px;'>
    <summary>📁 frontend/src/features/pomodoro/</summary>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 HistoryPage.jsx</summary>

        ```diff
commit 7fedb8790dd38b4a412d5aa95479ffab5930f68a
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 23:37:36 2026 +0800

    推版

diff --git frontend/src/features/pomodoro/HistoryPage.jsx frontend/src/features/pomodoro/HistoryPage.jsx
index 919f09c..d5c4ee6 100644
--- frontend/src/features/pomodoro/HistoryPage.jsx
+++ frontend/src/features/pomodoro/HistoryPage.jsx
@@ -3,6 +3,9 @@ import { useEffect, useMemo, useState } from "react";
 import PageHeader from "../../components/PageHeader.jsx";
 import { normalizeList } from "../../services/api.js";
 import { pomodoroApi } from "./pomodoroApi.js";
+import HeatmapChart from "./heatmap/HeatmapChart.jsx";
+import StreakBadge from "./streak/StreakBadge.jsx";
+import TagsManager from "./tags/TagsManager.jsx";
 
 function sessionDurationSeconds(session) {
   if (Number.isFinite(Number(session.duration))) return Number(session.duration);
@@ -19,20 +22,38 @@ export default function HistoryPage() {
   const [range, setRange] = useState("month");
   const [sessions, setSessions] = useState([]);
   const [message, setMessage] = useState("");
+  const [page, setPage] = useState(1);
+  const [hasMore, setHasMore] = useState(false);
 
   useEffect(() => {
     async function load() {
       try {
-        const data = await pomodoroApi.list();
-        setSessions(normalizeList(data));
+        const data = await pomodoroApi.list({ page });
+        const items = normalizeList(data);
+        if (page === 1) {
+          setSessions(items);
+        } else {
+          setSessions((prev) => [...prev, ...items]);
+        }
+        setHasMore(data?.next != null);
         setMessage("");
       } catch (error) {
-        setSessions([]);
+        if (page === 1) setSessions([]);
         setMessage(error.message || "目前無法取得番茄鐘歷史紀錄。");
       }
     }
     load();
-  }, []);
+  }, [page]);
+
+  async function handleDelete(id) {
+    if (!window.confirm("確定要刪除此紀錄？")) return;
+    try {
+      await pomodoroApi.delete(id);
+      setSessions((prev) => prev.filter((s) => s.id !== id));
+    } catch (error) {
+      alert("刪除失敗: " + error.message);
+    }
+  }
 
   const stats = useMemo(() => {
     const today = new Date().toDateString();
@@ -63,7 +84,14 @@ export default function HistoryPage() {
       <section className="stat-cards">
         <div className="card stat-card"><div className="card-header"><h3>總專注時間</h3><i className="fa-regular fa-clock icon-green" /></div><div className="card-value">{stats.focus}</div></div>
         <div className="card stat-card"><div className="card-header"><h3>完成番茄鐘</h3><span className="dot-indicator green" /></div><div className="card-value">{stats.pomodoros} 個</div></div>
-        <div className="card stat-card"><div className="card-header"><h3>平均專注</h3><i className="fa-solid fa-chart-line icon-blue" /></div><div className="card-value">{stats.average}</div></div>
+        <StreakBadge />
+      </section>
+
+      <section className="chart-section card">
+        <div className="chart-header">
+          <h3>本月專注熱力圖</h3>
+        </div>
+        <HeatmapChart year={new Date().getFullYear()} month={new Date().getMonth() + 1} />
       </section>
 
       <section className="chart-section card">
@@ -74,12 +102,28 @@ export default function HistoryPage() {
         <div className="react-session-list">
           {sessions.length === 0 && <p className="react-empty-state">目前沒有番茄鐘紀錄</p>}
           {sessions.map((session) => (
-            <div className="react-session-item" key={session.id}>
-              <strong>{session.summary || "番茄鐘紀錄"}</strong>
-              <span>{session.start_time ? new Date(session.start_time).toLocaleString() : `#${session.id}`}</span>
+            <div className="react-session-item flex-between" key={session.id}>
+              <div>
+                <strong>{session.summary || "番茄鐘紀錄"}</strong>
+                <span>{session.start_time ? new Date(session.start_time).toLocaleString() : `#${session.id}`}</span>
+              </div>
+              <button className="btn-edit text-gray" type="button" onClick={() => handleDelete(session.id)}>
+                <i className="fa-solid fa-trash" />
+              </button>
             </div>
           ))}
         </div>
+        {hasMore && (
+          <div className="action-container mt-16">
+            <button className="btn-secondary" type="button" onClick={() => setPage((p) => p + 1)}>
+              載入更多紀錄
+            </button>
+          </div>
+        )}
+      </section>
+
+      <section className="mt-24 mb-32">
+        <TagsManager />
       </section>
     </>
   );
        ```
        </details>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 pomodoroApi.js</summary>

        ```diff
commit 7fedb8790dd38b4a412d5aa95479ffab5930f68a
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 23:37:36 2026 +0800

    推版

diff --git frontend/src/features/pomodoro/pomodoroApi.js frontend/src/features/pomodoro/pomodoroApi.js
index 81ed1a6..91d3881 100644
--- frontend/src/features/pomodoro/pomodoroApi.js
+++ frontend/src/features/pomodoro/pomodoroApi.js
@@ -74,6 +74,20 @@ export const pomodoroApi = {
     });
   },
 
+  async getHeatmap(params) {
+    const query = new URLSearchParams(params).toString();
+    return await apiFetch(`/pomodoros/heatmap/?${query}`);
+  },
+
+  async getStreak() {
+    return await apiFetch("/pomodoros/streak/");
+  },
+
+  async getSummary(params) {
+    const query = new URLSearchParams(params).toString();
+    return await apiFetch(`/pomodoros/summary/?${query}`);
+  },
+
   createTimerSocket() {
     return new WebSocket(`${getWsBaseUrl()}/pomodoros/ws/timer/`);
   },
        ```
        </details>
    </details>
    <details style='margin-left: 20px; margin-bottom: 5px; border-left: 2px solid #ddd; padding-left: 10px;'>
    <summary>📁 frontend/src/features/pomodoro/streak/</summary>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 StreakBadge.jsx</summary>

        ```diff
commit 7fedb8790dd38b4a412d5aa95479ffab5930f68a
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 23:37:36 2026 +0800

    推版

diff --git frontend/src/features/pomodoro/streak/StreakBadge.jsx frontend/src/features/pomodoro/streak/StreakBadge.jsx
index 73ebd47..57ff990 100644
--- frontend/src/features/pomodoro/streak/StreakBadge.jsx
+++ frontend/src/features/pomodoro/streak/StreakBadge.jsx
@@ -1,13 +1,4 @@
-// TODO: 待串接
 // 後端路由: GET /pomodoros/streak/
-// 回傳格式: { total_focus_minutes: number, current_streak: number, longest_streak: number }
-// 用於: DashboardPage 或 HistoryPage — 顯示連續專注天數
-//
-// 需要在 pomodoroApi.js 新增:
-//   async getStreak() {
-//     return await apiFetch("/pomodoros/streak/");
-//   }
-
 import { useEffect, useState } from "react";
 import { pomodoroApi } from "../pomodoroApi.js";
 
@@ -16,9 +7,12 @@ export default function StreakBadge() {
 
   useEffect(() => {
     async function load() {
-      // TODO: 實作 API 呼叫
-      // const data = await pomodoroApi.getStreak();
-      // setStreak(data);
+      try {
+        const data = await pomodoroApi.getStreak();
+        setStreak(data);
+      } catch (error) {
+        console.error("Failed to load streak:", error);
+      }
     }
     load();
   }, []);
@@ -28,7 +22,6 @@ export default function StreakBadge() {
       <div className="card-header">
         <h3>連續專注天數</h3>
       </div>
-      {/* TODO: 串接後渲染真實數據 */}
       <div className="card-value">{streak?.current_streak ?? "--"} 天</div>
       <div className="card-footer text-gray">最長紀錄: {streak?.longest_streak ?? "--"} 天</div>
     </div>
        ```
        </details>
    </details>
    <details style='margin-left: 20px; margin-bottom: 5px; border-left: 2px solid #ddd; padding-left: 10px;'>
    <summary>📁 frontend/src/features/pomodoro/tags/</summary>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 TagsManager.jsx</summary>

        ```diff
commit 7fedb8790dd38b4a412d5aa95479ffab5930f68a
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Wed Apr 22 23:37:36 2026 +0800

    推版

diff --git frontend/src/features/pomodoro/tags/TagsManager.jsx frontend/src/features/pomodoro/tags/TagsManager.jsx
index 11e49cc..4847c34 100644
--- frontend/src/features/pomodoro/tags/TagsManager.jsx
+++ frontend/src/features/pomodoro/tags/TagsManager.jsx
@@ -1,9 +1,3 @@
-// TODO: 待串接
-// 後端路由:
-//   GET    /pomodoros/tags/          列表
-//   POST   /pomodoros/tags/          新增
-//   PATCH  /pomodoros/tags/{id}/     編輯
-//   DELETE /pomodoros/tags/{id}/     刪除
 // 用於: HistoryPage — 標籤管理 UI
 // pomodoroApi.js 已有對應方法: listTags / createTag / patchTag / deleteTag
 
@@ -13,26 +7,64 @@ import { pomodoroApi } from "../pomodoroApi.js";
 export default function TagsManager() {
   const [tags, setTags] = useState([]);
   const [newTagName, setNewTagName] = useState("");
+  const [editingTagId, setEditingTagId] = useState(null);
+  const [editTagName, setEditTagName] = useState("");
 
   useEffect(() => {
     async function load() {
-      // TODO: 實作載入
-      // const data = await pomodoroApi.listTags();
-      // setTags(data?.results ?? data ?? []);
+      try {
+        const data = await pomodoroApi.listTags();
+        setTags(data?.results ?? data ?? []);
+      } catch (error) {
+        console.error("Failed to load tags:", error);
+      }
     }
     load();
   }, []);
 
   async function handleCreate() {
     if (!newTagName.trim()) return;
-    // TODO: await pomodoroApi.createTag({ name: newTagName });
-    // reload();
-    setNewTagName("");
+    try {
+      await pomodoroApi.createTag({ name: newTagName });
+      setNewTagName("");
+      const data = await pomodoroApi.listTags();
+      setTags(data?.results ?? data ?? []);
+    } catch (error) {
+      console.error("Failed to create tag:", error);
+    }
   }
 
   async function handleDelete(tagId) {
-    // TODO: await pomodoroApi.deleteTag(tagId);
-    // reload();
+    try {
+      await pomodoroApi.deleteTag(tagId);
+      const data = await pomodoroApi.listTags();
+      setTags(data?.results ?? data ?? []);
+    } catch (error) {
+      console.error("Failed to delete tag:", error);
+    }
+  }
+
+  function handleEditStart(tag) {
+    setEditingTagId(tag.id);
+    setEditTagName(tag.name);
+  }
+
+  function handleEditCancel() {
+    setEditingTagId(null);
+    setEditTagName("");
+  }
+
+  async function handleEditSave(tagId) {
+    if (!editTagName.trim()) return;
+    try {
+      await pomodoroApi.patchTag(tagId, { name: editTagName });
+      setEditingTagId(null);
+      setEditTagName("");
+      const data = await pomodoroApi.listTags();
+      setTags(data?.results ?? data ?? []);
+    } catch (error) {
+      console.error("Failed to update tag:", error);
+    }
   }
 
   return (
@@ -52,11 +84,31 @@ export default function TagsManager() {
       <div className="react-session-list">
         {tags.length === 0 && <p className="react-empty-state">尚未有標籤</p>}
         {tags.map((tag) => (
-          <div className="react-session-item" key={tag.id}>
-            <span>{tag.name}</span>
-            <button className="btn-edit" type="button" onClick={() => handleDelete(tag.id)}>
-              <i className="fa-solid fa-trash" />
-            </button>
+          <div className="react-session-item flex-between" key={tag.id}>
+            {editingTagId === tag.id ? (
+              <div className="flex-gap-2 w-full">
+                <input
+                  className="settings-input flex-1"
+                  value={editTagName}
+                  onChange={(e) => setEditTagName(e.target.value)}
+                  autoFocus
+                />
+                <button className="btn-primary" type="button" onClick={() => handleEditSave(tag.id)}>儲存</button>
+                <button className="btn-secondary" type="button" onClick={handleEditCancel}>取消</button>
+              </div>
+            ) : (
+              <>
+                <span>{tag.name}</span>
+                <div>
+                  <button className="btn-edit text-blue mr-2" type="button" onClick={() => handleEditStart(tag)}>
+                    <i className="fa-solid fa-pen" />
+                  </button>
+                  <button className="btn-edit text-gray" type="button" onClick={() => handleDelete(tag.id)}>
+                    <i className="fa-solid fa-trash" />
+                  </button>
+                </div>
+              </>
+            )}
           </div>
         ))}
       </div>
        ```
        </details>
    </details>
</details>

---

## 📅 2026-04-22 23:37:59 +0800
- **訊息**: 推
- **Commit ID**: `7003978`
<details>
<summary>📂 查看變動目錄結構 (點擊展開內容)</summary>

    <details style='margin-left: 20px; margin-bottom: 5px; border-left: 2px solid #ddd; padding-left: 10px;'>
    <summary>📁 "frontend/\345\205\250\347\263\273\347\265\261\345\225\237\345\213\225\345\256\214\345\205\250\346\211\213\345\206/</summary>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 212.md"</summary>

        ```diff

        ```
        </details>
    </details>
</details>

---

## 📅 2026-04-22 23:41:43 +0800
- **訊息**: feat: reorganize project structure into feature-based folders, update demo UI with AI camera support, and initialize automated tracking tools
- **Commit ID**: `2833c06`
<details>
<summary>📂 查看變動目錄結構 (點擊展開內容)</summary>

</details>

---

## 📅 2026-04-22 23:49:23 +0800
- **訊息**: Please provide the code changes or file diffs you would like me to summarize.
- **Commit ID**: `fdb77ef`
<details>
<summary>📂 查看變動目錄結構 (點擊展開內容)</summary>

    <details style='margin-left: 20px; margin-bottom: 5px; border-left: 2px solid #ddd; padding-left: 10px;'>
    <summary>📁 "frontend/\345\205\250\347\263\273\347\265\261\345\225\237\345\213\225\345\256\214\345\205\250\346\211\213\345\206/</summary>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 212.md"</summary>

        ```diff

        ```
        </details>
    </details>
</details>

---
