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

## 📅 2026-04-23 08:32:41 +0800
- **訊息**: Please provide the code changes or file diffs you would like me to summarize.
- **Commit ID**: `7f5e512`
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

## 📅 2026-04-23 09:22:47 +0800
- **訊息**: feat: 同步 frontend/demo 至俞沛辰分支
- **Commit ID**: `0d7be55`
<details>
<summary>📂 查看變動目錄結構 (點擊展開內容)</summary>

    <details style='margin-left: 20px; margin-bottom: 5px; border-left: 2px solid #ddd; padding-left: 10px;'>
    <summary>📁 frontend/demo/</summary>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 console.html</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/console.html frontend/demo/console.html
new file mode 100644
index 0000000..7e870ea
--- /dev/null
+++ frontend/demo/console.html
@@ -0,0 +1,161 @@
+<!DOCTYPE html>
+<html lang="zh-TW">
+<head>
+    <meta charset="UTF-8">
+    <meta name="viewport" content="width=device-width, initial-scale=1.0">
+    <title>Smart Pomodoro - 番茄鐘</title>
+    <!-- Google Fonts -->
+    <link rel="preconnect" href="https://fonts.googleapis.com">
+    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
+    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
+    <!-- Font Awesome -->
+    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
+    <link rel="stylesheet" href="./styles/index.css">
+    <link rel="stylesheet" href="./styles/console.css">
+</head>
+<body>
+    <div class="app-wrapper">
+        <!-- 左側側邊欄 -->
+        <aside class="sidebar">
+            <div class="sidebar-header">
+                <div class="logo-icon"><i class="fa-solid fa-stopwatch"></i></div>
+                <div class="logo-text">
+                    <h1>Smart Pomodoro</h1>
+                    <p>AIoT Dashboard</p>
+                </div>
+            </div>
+            
+            <a href="settings.html" class="user-profile-link">
+                <div class="user-profile">
+                    <!-- 頭像假圖 -->
+                    <img src="https://i.pravatar.cc/150?img=47" alt="User Avatar" class="avatar">
+                    <div class="user-info">
+                        <p class="user-name">王小明</p>
+                        <p class="user-status"><span class="status-dot"></span> 專注模式中</p>
+                    </div>
+                </div>
+            </a>
+            
+            <nav class="sidebar-nav">
+                <a href="dashboard.html" class="nav-item">
+                    <i class="fa-solid fa-border-all"></i>
+                    <span>儀表板</span>
+                </a>
+                <a href="console.html" class="nav-item active">
+                    <i class="fa-solid fa-stopwatch"></i>
+                    <span>番茄鐘</span>
+                </a>
+                <a href="devices.html" class="nav-item">
+                    <i class="fa-solid fa-microchip"></i>
+                    <span>裝置管理</span>
+                </a>
+                <a href="history.html" class="nav-item">
+                    <i class="fa-solid fa-chart-line"></i>
+                    <span>歷史與統計</span>
+                </a>
+                <a href="report.html" class="nav-item">
+                    <i class="fa-solid fa-bolt"></i>
+                    <span>AI 分析報告</span>
+                </a>
+                <a href="settings.html" class="nav-item">
+                    <i class="fa-solid fa-gear"></i>
+                    <span>個人設定</span>
+                </a>
+            </nav>
+            
+            <div class="sidebar-footer">
+                <p>v1.0.0 &copy; 2026 Smart Pomodoro</p>
+            </div>
+        </aside>
+
+        <!-- 主要內容區 -->
+        <main class="main-content">
+            <header class="page-header text-center mt-4">
+                <h2>番茄鐘</h2>
+                <p id="timer-info-text">專注 25 分鐘，休息 5 分鐘</p>
+            </header>
+
+            <div class="timer-container">
+                <div class="timer-circle">
+                    <!-- SVG Progress Ring for dynamic calculation -->
+                    <svg class="progress-ring" width="340" height="340">
+                        <circle class="progress-ring__bg" cx="170" cy="170" r="150" stroke="#f3f4f6" stroke-width="24" fill="transparent"/>
+                        <circle class="progress-ring__circle" cx="170" cy="170" r="150" stroke="#10b981" stroke-width="24" stroke-linecap="round" fill="transparent"/>
+                    </svg>
+                    <div class="timer-text">
+                        <h1 id="timeDisplay">25:00</h1>
+                        <p id="modeDisplay">專注模式</p>
+                    </div>
+                </div>
+            </div>
+
+            <div class="timer-controls">
+                <button class="btn-primary btn-large" id="mainActionBtn">開始專注</button>
+            </div>
+
+            <div class="settings-cards">
+                <!-- IoT Connection Status Cards -->
+                <div class="device-status-grid">
+
+
+                    <div class="card setting-card device-status-card" id="pomodoros-device-card">
+                        <div class="setting-layout">
+                            <div class="setting-icon text-gray"><i class="fa-solid fa-microchip"></i></div>
+                            <div class="setting-content">
+                                <p class="setting-label">Pomodoros 連線狀態</p>
+                                <h3 class="device-status-name">ESP32 Pomodoros</h3>
+                                <p class="device-status-meta" id="pomodoros-online-detail">已連線至智慧盒</p>
+                            </div>
+                            <div class="setting-status">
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
+                            </div>
+                        </div>
+                    </div>
+                </div>
+
+
+                
+                <!-- Stats Row Card -->
+                <div class="card setting-card p-0">
+                    <div class="stats-row">
+                        <div class="stat-col">
+                            <h4 id="console-today-complete">0</h4>
+                            <p>今日完成</p>
+                        </div>
+                        <div class="stat-col">
+                            <h4 id="console-week-complete">0</h4>
+                            <p>本週完成</p>
+                        </div>
+                        <div class="stat-col">
+                            <h4 id="console-month-complete">0</h4>
+                            <p>本月完成</p>
+                        </div>
+                    </div>
+                </div>
+            </div>
+
+            <!-- Floating Help Button -->
+            <button class="btn-floating-help">
+                <i class="fa-solid fa-question"></i>
+            </button>
+        </main>
+    </div>
+    <script src="./scripts/global.js"></script>
+    <script src="./scripts/timer.js"></script>
+
+</body>
+</html>
        ```
        </details>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 dashboard.html</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/dashboard.html frontend/demo/dashboard.html
new file mode 100644
index 0000000..2915509
--- /dev/null
+++ frontend/demo/dashboard.html
@@ -0,0 +1,144 @@
+<!DOCTYPE html>
+<html lang="zh-TW">
+<head>
+    <meta charset="UTF-8">
+    <meta name="viewport" content="width=device-width, initial-scale=1.0">
+    <title>Smart Pomodoro AIoT</title>
+    <!-- Google Fonts -->
+    <link rel="preconnect" href="https://fonts.googleapis.com">
+    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
+    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
+    <!-- Font Awesome -->
+    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
+    <!-- Chart.js -->
+    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
+    <link rel="stylesheet" href="./styles/index.css">
+</head>
+<body>
+    <div class="app-wrapper">
+        <!-- 左側側邊欄 -->
+        <aside class="sidebar">
+            <div class="sidebar-header">
+                <div class="logo-icon"><i class="fa-solid fa-stopwatch"></i></div>
+                <div class="logo-text">
+                    <h1>Smart Pomodoro</h1>
+                    <p>AIoT Dashboard</p>
+                </div>
+            </div>
+            
+            <a href="settings.html" class="user-profile-link">
+                <div class="user-profile">
+                    <!-- 頭像假圖 -->
+                    <img src="https://i.pravatar.cc/150?img=47" alt="User Avatar" class="avatar">
+                    <div class="user-info">
+                        <p class="user-name">王小明</p>
+                        <p class="user-status"><span class="status-dot"></span> 專注模式中</p>
+                    </div>
+                </div>
+            </a>
+            
+            <nav class="sidebar-nav">
+                <a href="dashboard.html" class="nav-item active">
+                    <i class="fa-solid fa-border-all"></i>
+                    <span>儀表板</span>
+                </a>
+                <a href="console.html" class="nav-item">
+                    <i class="fa-solid fa-stopwatch"></i>
+                    <span>番茄鐘</span>
+                </a>
+                <a href="devices.html" class="nav-item">
+                    <i class="fa-solid fa-microchip"></i>
+                    <span>裝置管理</span>
+                </a>
+                <a href="history.html" class="nav-item">
+                    <i class="fa-solid fa-chart-line"></i>
+                    <span>歷史與統計</span>
+                </a>
+                <a href="report.html" class="nav-item">
+                    <i class="fa-solid fa-bolt"></i>
+                    <span>AI 分析報告</span>
+                </a>
+                <a href="settings.html" class="nav-item">
+                    <i class="fa-solid fa-gear"></i>
+                    <span>個人設定</span>
+                </a>
+            </nav>
+            
+            <div class="sidebar-footer">
+                <p>v1.0.0 &copy; 2026 Smart Pomodoro</p>
+            </div>
+        </aside>
+
+        <!-- 主要內容區 -->
+        <main class="main-content">
+            <header class="page-header">
+                <h2>儀表板</h2>
+                <p>歡迎回來，讓我們開始專注吧！</p>
+            </header>
+
+            <section class="stat-cards">
+                <!-- 卡片 1 -->
+                <div class="card stat-card">
+                    <div class="card-header">
+                        <h3>今日專注時間</h3>
+                        <i class="fa-regular fa-clock icon-green"></i>
+                    </div>
+                    <div class="card-value" id="dashboard-today-time">4h 25m</div>
+                    <div class="card-footer text-green">
+                        <i class="fa-solid fa-arrow-trend-up"></i> 比昨天多 15%
+                    </div>
+                </div>
+                <!-- 卡片 2 -->
+                <div class="card stat-card">
+                    <div class="card-header">
+                        <h3>番茄鐘完成進度</h3>
+                        <span class="dot-indicator green"></span>
+                    </div>
+                    <div class="card-value" id="dashboard-pomodoro-count">5/8</div>
+                    <div class="progress-bar-container">
+                        <div class="progress-bar" id="dashboard-pomodoro-bar" style="width: 62.5%;"></div>
+                    </div>
+                    <div class="card-footer text-gray" id="dashboard-target-text">
+                        今日目標：8 顆番茄鐘
+                    </div>
+                </div>
+                <!-- 卡片 3 -->
+                <div class="card stat-card">
+                    <div class="card-header">
+                        <h3>連線裝置數</h3>
+                        <i class="fa-solid fa-microchip icon-blue"></i>
+                    </div>
+                    <div class="card-value" id="dashboard-device-count">1</div>
+                    <div class="card-footer text-muted" id="dashboard-device-status">
+                        ESP32 Pomodoro 已連線
+                    </div>
+                </div>
+            </section>
+
+            <section class="chart-section card">
+                <div class="chart-header">
+                    <h3>近 7 天專注趨勢</h3>
+                    <p>每日專注時間統計 ( 分鐘 )</p>
+                </div>
+                <div class="chart-container">
+                    <canvas id="focusChart"></canvas>
+                </div>
+            </section>
+
+            <div class="action-container">
+                <button class="btn-primary" id="quickStartBtn">
+                    <i class="fa-solid fa-stopwatch"></i> 快速開始番茄鐘
+                </button>
+            </div>
+            
+            <!-- 懸浮問號按鈕 -->
+            <button class="btn-floating-help">
+                <i class="fa-solid fa-question"></i>
+            </button>
+        </main>
+    </div>
+    <script src="./scripts/global.js"></script>
+    <script src="./scripts/app.js"></script>
+
+</body>
+</html>
        ```
        </details>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 devices.html</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/devices.html frontend/demo/devices.html
new file mode 100644
index 0000000..fa4fdd0
--- /dev/null
+++ frontend/demo/devices.html
@@ -0,0 +1,135 @@
+<!DOCTYPE html>
+<html lang="zh-TW">
+
+<head>
+    <meta charset="UTF-8">
+    <meta name="viewport" content="width=device-width, initial-scale=1.0">
+    <title>Smart Pomodoro - 裝置管理</title>
+    <!-- Google Fonts -->
+    <link rel="preconnect" href="https://fonts.googleapis.com">
+    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
+    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
+    <!-- Font Awesome -->
+    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
+    <link rel="stylesheet" href="./styles/index.css">
+    <link rel="stylesheet" href="./styles/devices.css">
+</head>
+
+<body>
+    <div class="app-wrapper">
+        <!-- 左側側邊欄 -->
+        <aside class="sidebar">
+            <div class="sidebar-header">
+                <div class="logo-icon"><i class="fa-solid fa-stopwatch"></i></div>
+                <div class="logo-text">
+                    <h1>Smart Pomodoro</h1>
+                    <p>AIoT Dashboard</p>
+                </div>
+            </div>
+
+            <a href="settings.html" class="user-profile-link">
+                <div class="user-profile">
+                    <!-- 頭像假圖 -->
+                    <img src="https://i.pravatar.cc/150?img=47" alt="User Avatar" class="avatar">
+                    <div class="user-info">
+                        <p class="user-name">王小明</p>
+                        <p class="user-status"><span class="status-dot"></span> 專注模式中</p>
+                    </div>
+                </div>
+            </a>
+
+            <nav class="sidebar-nav">
+                <a href="dashboard.html" class="nav-item">
+                    <i class="fa-solid fa-border-all"></i>
+                    <span>儀表板</span>
+                </a>
+                <a href="console.html" class="nav-item">
+                    <i class="fa-solid fa-stopwatch"></i>
+                    <span>番茄鐘</span>
+                </a>
+                <a href="devices.html" class="nav-item active">
+                    <i class="fa-solid fa-microchip"></i>
+                    <span>裝置管理</span>
+                </a>
+                <a href="history.html" class="nav-item">
+                    <i class="fa-solid fa-chart-line"></i>
+                    <span>歷史與統計</span>
+                </a>
+                <a href="report.html" class="nav-item">
+                    <i class="fa-solid fa-bolt"></i>
+                    <span>AI 分析報告</span>
+                </a>
+                <a href="settings.html" class="nav-item">
+                    <i class="fa-solid fa-gear"></i>
+                    <span>個人設定</span>
+                </a>
+            </nav>
+
+            <div class="sidebar-footer">
+                <p>v1.0.0 &copy; 2026 Smart Pomodoro</p>
+            </div>
+        </aside>
+
+        <!-- 主要內容區 -->
+        <main class="main-content">
+            <header class="page-header text-left">
+                <h2>裝置管理</h2>
+                <p>管理您的 IoT 裝置連線</p>
+            </header>
+
+            <section class="device-stats">
+                <!-- 卡片 1 -->
+                <div class="card device-stat-card">
+                    <div class="stat-info">
+                        <p>已配對裝置</p>
+                        <h3 id="stat-paired-count">0</h3>
+                    </div>
+                    <div class="stat-icon icon-green-bg"><i class="fa-solid fa-wifi"></i></div>
+                </div>
+                <!-- 卡片 2 -->
+                <div class="card device-stat-card">
+                    <div class="stat-info">
+                        <p>待配對裝置</p>
+                        <h3 class="text-blue" id="stat-pending-count">0</h3>
+                    </div>
+                    <div class="stat-icon icon-blue-bg"><i class="fa-solid fa-wifi"></i></div>
+                </div>
+                <!-- 卡片 3 -->
+                <div class="card device-stat-card">
+                    <div class="stat-info">
+                        <p>總裝置數</p>
+                        <h3 id="stat-total-count">0</h3>
+                    </div>
+                    <div class="stat-icon icon-gray-bg"><i class="fa-solid fa-wifi"></i></div>
+                </div>
+            </section>
+
+            <div class="section-title">
+                <h3>待配對裝置</h3>
+                <p>點擊裝置卡片即可自動配對</p>
+            </div>
+
+            <div class="devices-grid" id="pending-devices-list">
+                <!-- 待配對裝置將由 JS 動態生成 -->
+            </div>
+
+            <div class="section-title mt-8">
+                <h3>已配對裝置</h3>
+                <p>可編輯裝置名稱以便識別</p>
+            </div>
+
+            <div class="devices-grid" id="paired-devices-list">
+                <!-- 已配對裝置將由 JS 動態生成 -->
+            </div>
+
+            <!-- Floating Help Button -->
+            <button class="btn-floating-help">
+                <i class="fa-solid fa-question"></i>
+            </button>
+        </main>
+    </div>
+    <script src="./scripts/global.js"></script>
+    <script src="./scripts/devices.js"></script>
+</body>
+
+</html>
\ No newline at end of file
        ```
        </details>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 history.html</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/history.html frontend/demo/history.html
new file mode 100644
index 0000000..27a3079
--- /dev/null
+++ frontend/demo/history.html
@@ -0,0 +1,165 @@
+<!DOCTYPE html>
+<html lang="zh-TW">
+
+<head>
+    <meta charset="UTF-8">
+    <meta name="viewport" content="width=device-width, initial-scale=1.0">
+    <title>Smart Pomodoro - 歷史與統計</title>
+    <!-- Google Fonts -->
+    <link rel="preconnect" href="https://fonts.googleapis.com">
+    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
+    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
+    <!-- Font Awesome -->
+    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
+    <!-- Chart.js -->
+    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
+    <link rel="stylesheet" href="./styles/index.css">
+    <link rel="stylesheet" href="./styles/history.css">
+</head>
+
+<body>
+    <div class="app-wrapper">
+        <!-- 左側側邊欄 -->
+        <aside class="sidebar">
+            <div class="sidebar-header">
+                <div class="logo-icon"><i class="fa-solid fa-stopwatch"></i></div>
+                <div class="logo-text">
+                    <h1>Smart Pomodoro</h1>
+                    <p>AIoT Dashboard</p>
+                </div>
+            </div>
+
+            <a href="settings.html" class="user-profile-link">
+                <div class="user-profile">
+                    <img src="https://i.pravatar.cc/150?img=47" alt="User Avatar" class="avatar">
+                    <div class="user-info">
+                        <p class="user-name">王小明</p>
+                        <p class="user-status"><span class="status-dot"></span> 專注模式中</p>
+                    </div>
+                </div>
+            </a>
+
+            <nav class="sidebar-nav">
+                <a href="dashboard.html" class="nav-item">
+                    <i class="fa-solid fa-border-all"></i>
+                    <span>儀表板</span>
+                </a>
+                <a href="console.html" class="nav-item">
+                    <i class="fa-solid fa-stopwatch"></i>
+                    <span>番茄鐘</span>
+                </a>
+                <a href="devices.html" class="nav-item">
+                    <i class="fa-solid fa-microchip"></i>
+                    <span>裝置管理</span>
+                </a>
+                <a href="history.html" class="nav-item active">
+                    <i class="fa-solid fa-chart-line"></i>
+                    <span>歷史與統計</span>
+                </a>
+                <a href="report.html" class="nav-item">
+                    <i class="fa-solid fa-bolt"></i>
+                    <span>AI 分析報告</span>
+                </a>
+                <a href="settings.html" class="nav-item">
+                    <i class="fa-solid fa-gear"></i>
+                    <span>個人設定</span>
+                </a>
+            </nav>
+
+            <div class="sidebar-footer">
+                <p>v1.0.0 &copy; 2026 Smart Pomodoro</p>
+            </div>
+        </aside>
+
+        <!-- 主要內容區 -->
+        <main class="main-content">
+            <header class="page-header text-left">
+                <h2>歷史與統計</h2>
+                <p>追蹤您的專注歷程與習慣</p>
+            </header>
+
+            <div class="history-range-toggle mb-24" aria-label="歷史統計範圍切換">
+                <button class="range-btn" id="history-range-today" data-range="today" type="button">今日</button>
+                <button class="range-btn" id="history-range-week" data-range="week" type="button">本週</button>
+                <button class="range-btn" id="history-range-month" data-range="month" type="button">本月</button>
+            </div>
+
+            <!-- Top Stats -->
+            <section class="history-stats">
+                <div class="card stat-card-simple">
+                    <p>總專注時間</p>
+                    <h3 id="history-total-focus">0h 0m</h3>
+                </div>
+                <div class="card stat-card-simple">
+                    <p>完成番茄鐘</p>
+                    <h3 id="history-total-pomodoros">0 個</h3>
+                </div>
+                <div class="card stat-card-simple">
+                    <p>平均專注時間</p>
+                    <h3 id="history-average-focus">0h/天</h3>
+                </div>
+                <div class="card stat-card-simple">
+                    <p>連續天數</p>
+                    <h3 id="history-streak-days"><span class="text-green">0 天</span> 🔥</h3>
+                </div>
+            </section>
+
+            <!-- Heatmap Card -->
+            <div class="card mb-24">
+                <div class="card-header-flex">
+                    <div>
+                        <h3>年度專注力熱力圖</h3>
+                        <p>過去 52 週的每日專注分布</p>
+                    </div>
+                    <i class="fa-regular fa-calendar text-gray"></i>
+                </div>
+                <div class="heatmap-container" id="heatmapContainer">
+                    <!-- JS dynamically injects grid here -->
+                </div>
+                <div class="heatmap-legend mt-3">
+                    <span>少</span>
+                    <div class="legend-color" style="background-color: #ebedf0;"></div>
+                    <div class="legend-color" style="background-color: #c6e48b;"></div>
+                    <div class="legend-color" style="background-color: #7bc96f;"></div>
+                    <div class="legend-color" style="background-color: #239a3b;"></div>
+                    <div class="legend-color" style="background-color: #196127;"></div>
+                    <span>多</span>
+                </div>
+            </div>
+
+            <!-- Bar Chart Card -->
+            <div class="card mb-24">
+                <div class="card-header-flex">
+                    <div>
+                        <h3>本週專注時段分佈</h3>
+                        <p>按時段統計 (分鐘)</p>
+                    </div>
+                </div>
+                <div class="chart-wrapper pb-4">
+                    <canvas id="timeDistributionChart"></canvas>
+                </div>
+            </div>
+
+            <!-- Radar Chart Card -->
+            <div class="card mb-24">
+                <div class="card-header-flex">
+                    <div>
+                        <h3>每週專注力分析</h3>
+                        <p>各天效率評分</p>
+                    </div>
+                </div>
+                <div class="chart-wrapper radar-wrapper">
+                    <canvas id="efficiencyRadarChart"></canvas>
+                </div>
+            </div>
+
+            <button class="btn-floating-help">
+                <i class="fa-solid fa-question"></i>
+            </button>
+        </main>
+    </div>
+    <script src="./scripts/global.js"></script>
+    <script src="./scripts/history.js"></script>
+</body>
+
+</html>
\ No newline at end of file
        ```
        </details>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 index.html</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/index.html frontend/demo/index.html
new file mode 100644
index 0000000..e2c1acf
--- /dev/null
+++ frontend/demo/index.html
@@ -0,0 +1,100 @@
+<!DOCTYPE html>
+<html lang="zh-TW">
+
+<head>
+    <meta charset="UTF-8">
+    <meta name="viewport" content="width=device-width, initial-scale=1.0">
+    <title>Smart Pomodoro - 登入 / 註冊</title>
+    <!-- Google Fonts -->
+    <link rel="preconnect" href="https://fonts.googleapis.com">
+    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
+    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
+    <!-- Font Awesome -->
+    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
+    <link rel="stylesheet" href="./styles/index.css">
+    <link rel="stylesheet" href="./styles/auth.css">
+</head>
+
+<body>
+    <main class="auth-page">
+        <section class="auth-intro">
+            <div class="logo-icon auth-logo"><i class="fa-solid fa-stopwatch"></i></div>
+            <p class="auth-kicker">Smart Pomodoro AIoT</p>
+            <h1>開始今天的專注節奏</h1>
+            <p>登入後同步番茄鐘、IoT 裝置與專注紀錄。</p>
+        </section>
+
+        <section class="auth-forms" aria-label="登入">
+            <form class="auth-form auth-login-card" id="login" data-auth-endpoint="/api/auth/login">
+                <div class="auth-form-header">
+                    <h2>登入</h2>
+                    <p>使用既有帳號回到工作台。</p>
+                </div>
+                <label>
+                    Email
+                    <input type="email" name="email" placeholder="name@example.com" autocomplete="email" required>
+                </label>
+                <label>
+                    密碼
+                    <input type="password" name="password" placeholder="輸入密碼" autocomplete="current-password" required>
+                </label>
+                <div class="auth-secondary-actions">
+                    <button class="auth-text-button" type="button" data-auth-open="register">註冊</button>
+                    <button class="auth-text-button" type="button" data-auth-open="forgot-password">忘記密碼？</button>
+                </div>
+                <p class="auth-message" id="login-message" role="status"></p>
+                <button class="btn-primary auth-submit" type="submit">登入</button>
+            </form>
+        </section>
+    </main>
+
+    <div class="auth-modal" id="auth-modal" aria-hidden="true">
+        <div class="auth-modal-backdrop" data-auth-close></div>
+        <section class="auth-modal-panel" role="dialog" aria-modal="true" aria-labelledby="auth-modal-title">
+            <button class="auth-modal-close" type="button" aria-label="關閉" data-auth-close>
+                <i class="fa-solid fa-xmark"></i>
+            </button>
+
+            <form class="auth-form auth-modal-form" id="register" data-auth-panel="register"
+                data-auth-endpoint="/api/auth/register">
+                <div class="auth-form-header">
+                    <h2 id="auth-modal-title">註冊</h2>
+                    <p>建立帳號後開始管理專注資料。</p>
+                </div>
+                <label>
+                    使用者名稱
+                    <input type="text" name="name" placeholder="王小明" autocomplete="name" required>
+                </label>
+                <label>
+                    Email
+                    <input type="email" name="email" placeholder="name@example.com" autocomplete="email" required>
+                </label>
+                <label>
+                    密碼
+                    <input type="password" name="password" placeholder="至少 8 個字元" autocomplete="new-password"
+                        minlength="8" required>
+                </label>
+                <p class="auth-message" id="register-message" role="status"></p>
+                <button class="btn-primary auth-submit" type="submit">建立帳號</button>
+            </form>
+
+            <form class="auth-form auth-modal-form" id="forgot-password" data-auth-panel="forgot-password"
+                data-auth-endpoint="/api/auth/forgot-password">
+                <div class="auth-form-header">
+                    <h2>忘記密碼</h2>
+                    <p>輸入註冊 Email，系統會寄送重設密碼連結。</p>
+                </div>
+                <label>
+                    Email
+                    <input type="email" name="email" placeholder="name@example.com" autocomplete="email" required>
+                </label>
+                <p class="auth-message" id="forgot-password-message" role="status"></p>
+                <button class="btn-primary auth-submit" type="submit">寄送重設連結</button>
+            </form>
+        </section>
+    </div>
+
+    <script src="./scripts/auth.js"></script>
+</body>
+
+</html>
\ No newline at end of file
        ```
        </details>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 login.html</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/login.html frontend/demo/login.html
new file mode 100644
index 0000000..a639fe7
--- /dev/null
+++ frontend/demo/login.html
@@ -0,0 +1,13 @@
+<!DOCTYPE html>
+<html lang="zh-TW">
+<head>
+    <meta charset="UTF-8">
+    <meta name="viewport" content="width=device-width, initial-scale=1.0">
+    <title>Smart Pomodoro - 登入</title>
+    <meta http-equiv="refresh" content="0; url=index.html">
+</head>
+<body>
+    <script>window.location.replace('index.html');</script>
+    <a href="index.html">前往登入頁</a>
+</body>
+</html>
        ```
        </details>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 register.html</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/register.html frontend/demo/register.html
new file mode 100644
index 0000000..7bcb7a1
--- /dev/null
+++ frontend/demo/register.html
@@ -0,0 +1,13 @@
+<!DOCTYPE html>
+<html lang="zh-TW">
+<head>
+    <meta charset="UTF-8">
+    <meta name="viewport" content="width=device-width, initial-scale=1.0">
+    <title>Smart Pomodoro - 註冊</title>
+    <meta http-equiv="refresh" content="0; url=index.html#register">
+</head>
+<body>
+    <script>window.location.replace('index.html#register');</script>
+    <a href="index.html#register">前往註冊頁</a>
+</body>
+</html>
        ```
        </details>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 report.html</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/report.html frontend/demo/report.html
new file mode 100644
index 0000000..3398c0e
--- /dev/null
+++ frontend/demo/report.html
@@ -0,0 +1,260 @@
+<!DOCTYPE html>
+<html lang="zh-TW">
+
+<head>
+    <meta charset="UTF-8">
+    <meta name="viewport" content="width=device-width, initial-scale=1.0">
+    <title>Smart Pomodoro - AI 分析報告</title>
+    <!-- Google Fonts -->
+    <link rel="preconnect" href="https://fonts.googleapis.com">
+    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
+    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
+    <!-- Font Awesome -->
+    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
+    <!-- Chart.js -->
+    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
+    <link rel="stylesheet" href="./styles/index.css">
+    <link rel="stylesheet" href="./styles/report.css">
+</head>
+
+<body>
+    <div class="app-wrapper">
+        <!-- 左側側邊欄 -->
+        <aside class="sidebar">
+            <div class="sidebar-header">
+                <div class="logo-icon"><i class="fa-solid fa-stopwatch"></i></div>
+                <div class="logo-text">
+                    <h1>Smart Pomodoro</h1>
+                    <p>AIoT Dashboard</p>
+                </div>
+            </div>
+
+            <a href="settings.html" class="user-profile-link">
+                <div class="user-profile">
+                    <img src="https://i.pravatar.cc/150?img=47" alt="User Avatar" class="avatar">
+                    <div class="user-info">
+                        <p class="user-name">王小明</p>
+                        <p class="user-status"><span class="status-dot"></span> 專注模式中</p>
+                    </div>
+                </div>
+            </a>
+
+            <nav class="sidebar-nav">
+                <a href="dashboard.html" class="nav-item">
+                    <i class="fa-solid fa-border-all"></i>
+                    <span>儀表板</span>
+                </a>
+                <a href="console.html" class="nav-item">
+                    <i class="fa-solid fa-stopwatch"></i>
+                    <span>番茄鐘</span>
+                </a>
+                <a href="devices.html" class="nav-item">
+                    <i class="fa-solid fa-microchip"></i>
+                    <span>裝置管理</span>
+                </a>
+                <a href="history.html" class="nav-item">
+                    <i class="fa-solid fa-chart-line"></i>
+                    <span>歷史與統計</span>
+                </a>
+                <a href="report.html" class="nav-item active" style="background-color: #faf5ff; color: #a855f7;">
+                    <i class="fa-solid fa-bolt"></i>
+                    <span>AI 分析報告</span>
+                </a>
+                <a href="settings.html" class="nav-item">
+                    <i class="fa-solid fa-gear"></i>
+                    <span>個人設定</span>
+                </a>
+            </nav>
+
+            <div class="sidebar-footer">
+                <p>v1.0.0 &copy; 2026 Smart Pomodoro</p>
+            </div>
+        </aside>
+
+        <!-- 主要內容區 -->
+        <main class="main-content">
+            <header class="page-header flex-between mb-24">
+                <div class="text-left">
+                    <h2><i class="fa-solid fa-brain" style="color: #a855f7;"></i> AI 分析報告</h2>
+                    <p>基於 AI 攝影機與感測器的智能分析</p>
+                </div>
+                <button class="btn-primary"
+                    style="background-color: #a855f7; box-shadow: 0 4px 6px rgba(168,85,247,0.3);">即時分析</button>
+            </header>
+
+            <!-- Hero Card -->
+            <div class="card mb-24 report-hero">
+                <div class="score-circle">0<span class="score-unit">綜合評分</span></div>
+                <h3>等待分析中...</h3>
+                <p>請開始番茄鐘專注，AI 將為您生成個人化分析報告</p>
+            </div>
+
+            <!-- 4 Stats Grid -->
+            <div class="report-stats-grid mb-24">
+                <div class="card p-24">
+                    <p class="text-sm text-gray mb-8">專注力趨勢</p>
+                    <h3 class="text-gray text-2xl font-bold">0%</h3>
+                    <p class="text-xs text-gray mt-4">尚無數據</p>
+                </div>
+                <div class="card p-24">
+                    <p class="text-sm text-gray mb-8">疲勞指數</p>
+                    <h3 class="text-gray text-2xl font-bold">0%</h3>
+                    <p class="text-xs text-gray mt-4">尚無數據</p>
+                </div>
+                <div class="card p-24">
+                    <p class="text-sm text-gray mb-8">姿勢評分</p>
+                    <h3 class="text-gray text-2xl font-bold">0/100</h3>
+                    <p class="text-xs text-gray mt-4">尚無數據</p>
+                </div>
+                <div class="card p-24">
+                    <p class="text-sm text-gray mb-8">休息品質</p>
+                    <h3 class="text-gray text-2xl font-bold">0/100</h3>
+                    <p class="text-xs text-gray mt-4">尚無數據</p>
+                </div>
+            </div>
+
+            <!-- Multi-dimension (Radar + Bars) -->
+            <div class="card mb-24 p-32">
+                <h3 class="card-title mb-24"><i class="fa-solid fa-bullseye" style="color: #a855f7;"></i> 多維度專注力分析</h3>
+                <div class="radar-bar-container">
+                    <div class="radar-section">
+                        <canvas id="multiRadarChart"></canvas>
+                    </div>
+                    <div class="bars-section mt-16">
+                        <div class="report-bar-row">
+                            <div class="bar-labels">
+                                <span class="bar-name">專注力</span>
+                                <span class="bar-val text-purple">0/100</span>
+                            </div>
+                            <div class="report-bar-bg">
+                                <div class="report-bar-fill" style="width:0%"></div>
+                            </div>
+                        </div>
+                        <div class="report-bar-row">
+                            <div class="bar-labels">
+                                <span class="bar-name">效率</span>
+                                <span class="bar-val text-purple">0/100</span>
+                            </div>
+                            <div class="report-bar-bg">
+                                <div class="report-bar-fill" style="width:0%"></div>
+                            </div>
+                        </div>
+                        <div class="report-bar-row">
+                            <div class="bar-labels">
+                                <span class="bar-name">持續力</span>
+                                <span class="bar-val text-purple">0/100</span>
+                            </div>
+                            <div class="report-bar-bg">
+                                <div class="report-bar-fill" style="width:0%"></div>
+                            </div>
+                        </div>
+                        <div class="report-bar-row">
+                            <div class="bar-labels">
+                                <span class="bar-name">休息品質</span>
+                                <span class="bar-val text-purple">0/100</span>
+                            </div>
+                            <div class="report-bar-bg">
+                                <div class="report-bar-fill" style="width:0%"></div>
+                            </div>
+                        </div>
+                        <div class="report-bar-row">
+                            <div class="bar-labels">
+                                <span class="bar-name">時間 management</span>
+                                <span class="bar-val text-purple">0/100</span>
+                            </div>
+                            <div class="report-bar-bg">
+                                <div class="report-bar-fill" style="width:0%"></div>
+                            </div>
+                        </div>
+                    </div>
+                </div>
+            </div>
+
+            <!-- Posture Tracker -->
+            <div class="card mb-24 p-32">
+                <h3 class="card-title mb-24"><i class="fa-solid fa-person" style="color: #3b82f6;"></i> 姿勢評分追蹤</h3>
+                <div class="chart-wrapper">
+                    <canvas id="postureChart"></canvas>
+                </div>
+                <div class="alert-box alert-blue mt-16">
+                    <i class="fa-solid fa-chart-line"></i> 姿勢整體良好，建議每小時站起來活動
+                </div>
+            </div>
+
+            <!-- Fatigue Tracker -->
+            <div class="card mb-24 p-32">
+                <h3 class="card-title mb-24 text-orange"><i class="fa-solid fa-circle-exclamation text-orange"></i>
+                    疲勞度偵測</h3>
+                <div class="chart-wrapper">
+                    <canvas id="fatigueChart"></canvas>
+                </div>
+                <div class="alert-box alert-orange mt-16">
+                    <i class="fa-solid fa-circle-exclamation"></i> 下午 4-5 點疲勞度較高，建議適時休息
+                </div>
+            </div>
+
+            <!-- AI Suggestions -->
+            <div class="mb-24">
+                <h3 class="card-title mb-16" style="font-size: 20px;"><i class="fa-regular fa-lightbulb"
+                        style="color: #eab308;"></i> AI 智能建議</h3>
+                <div class="suggestions-grid">
+                    <div class="card suggestion-card">
+                        <div class="sugg-icon icon-orange"><i class="fa-regular fa-lightbulb"></i></div>
+                        <div>
+                            <h4>建議增加短休息 <span class="badge-red">重要</span></h4>
+                            <p>根據您的專注模式，建議在每 2 個番茄鐘後增加 5 分鐘的短休息時間</p>
+                        </div>
+                    </div>
+                    <div class="card suggestion-card">
+                        <div class="sugg-icon icon-blue"><i class="fa-solid fa-person-arrow-up-from-line"></i></div>
+                        <div>
+                            <h4>注意姿勢調整</h4>
+                            <p>AI 偵測到您在下午 3-5 點時段姿勢較差，建議設置提醒定時調整坐姿</p>
+                        </div>
+                    </div>
+                    <div class="card suggestion-card">
+                        <div class="sugg-icon icon-green"><i class="fa-solid fa-crosshairs"></i></div>
+                        <div>
+                            <h4>最佳專注時段</h4>
+                            <p>您的最佳專注時段是上午 9-11 點，建議將重要任務安排在這個時段</p>
+                        </div>
+                    </div>
+                    <div class="card suggestion-card">
+                        <div class="sugg-icon icon-purple"><i class="fa-solid fa-arrow-trend-up"></i></div>
+                        <div>
+                            <h4>效率提升建議</h4>
+                            <p>過去一週效率提升了 15%，繼續保持當前的作息規律會有更好的表現</p>
+                        </div>
+                    </div>
+                </div>
+            </div>
+
+            <!-- Bottom summary -->
+            <div class="card mb-24 report-summary">
+                <h3 class="mb-8" style="padding: 0 32px; font-size: 18px;">本週 AI 分析總結</h3>
+                <div class="summary-grid border-top-divider">
+                    <div class="summary-item">
+                        <h2 class="text-purple">0</h2>
+                        <p>AI 偵測次數</p>
+                    </div>
+                    <div class="summary-item center-border">
+                        <h2 class="text-green">0%</h2>
+                        <p>建議採納率</p>
+                    </div>
+                    <div class="summary-item">
+                        <h2 class="text-blue">0%</h2>
+                        <p>效率提升</p>
+                    </div>
+                </div>
+            </div>
+
+            <button class="btn-floating-help">
+                <i class="fa-solid fa-question"></i>
+            </button>
+        </main>
+    </div>
+    <script src="./scripts/global.js"></script>
+    <script src="./scripts/report.js"></script>
+</body>
+
+</html>
\ No newline at end of file
        ```
        </details>
    </details>
    <details style='margin-left: 20px; margin-bottom: 5px; border-left: 2px solid #ddd; padding-left: 10px;'>
    <summary>📁 frontend/demo/scripts/</summary>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 app.js</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/scripts/app.js frontend/demo/scripts/app.js
new file mode 100644
index 0000000..65515ae
--- /dev/null
+++ frontend/demo/scripts/app.js
@@ -0,0 +1,90 @@
+/**
+ * app.js - 儀表板資料驅動與圖表渲染 (靜態 Demo 版)
+ */
+document.addEventListener('DOMContentLoaded', async () => {
+    
+    // 1. 生成模擬數據
+    function getMockFocusHistory() {
+        const dynamicLabels = [];
+        const dynamicData = [];
+        const mockValues = [120, 150, 90, 210, 180, 240, 265];
+        const daysOfWeek = ['週日', '週一', '週二', '週三', '週四', '週五', '週六'];
+        
+        for (let i = 6; i >= 0; i--) {
+            const d = new Date();
+            d.setDate(d.getDate() - i);
+            dynamicLabels.push(daysOfWeek[d.getDay()]);
+            dynamicData.push(mockValues[6 - i]);
+        }
+        return { labels: dynamicLabels, data: dynamicData };
+    }
+
+    // 2. 初始化 Chart.js 折線圖
+    const chartCanvas = document.getElementById('focusChart');
+    if (chartCanvas) {
+        const { labels, data: dynamicData } = getMockFocusHistory();
+        const ctx = chartCanvas.getContext('2d');
+        
+        const gradient = ctx.createLinearGradient(0, 0, 0, 300);
+        gradient.addColorStop(0, 'rgba(16, 185, 129, 0.3)');
+        gradient.addColorStop(1, 'rgba(16, 185, 129, 0.0)');
+
+        new Chart(ctx, {
+            type: 'line',
+            data: {
+                labels: labels,
+                datasets: [{
+                    label: '專注時間 (分鐘)',
+                    data: dynamicData,
+                    borderColor: '#10b981',
+                    backgroundColor: gradient,
+                    borderWidth: 3,
+                    pointBackgroundColor: '#10b981',
+                    pointBorderColor: '#fff',
+                    pointBorderWidth: 2,
+                    pointRadius: 6,
+                    pointHoverRadius: 8,
+                    fill: true,
+                    tension: 0.4
+                }]
+            },
+            options: {
+                responsive: true,
+                maintainAspectRatio: false,
+                plugins: {
+                    legend: { display: false },
+                    tooltip: {
+                        backgroundColor: '#1f2937',
+                        padding: 12,
+                        callbacks: {
+                            label: (context) => context.parsed.y + ' 分鐘'
+                        }
+                    }
+                },
+                scales: {
+                    y: {
+                        min: 0,
+                        ticks: { color: '#9ca3af' },
+                        grid: { color: '#f3f4f6' }
+                    },
+                    x: {
+                        ticks: { color: '#9ca3af' },
+                        grid: { display: false }
+                    }
+                }
+            }
+        });
+    }
+
+    // 3. 互動按鈕：快速開始番茄鐘
+    const quickStartBtn = document.getElementById('quickStartBtn');
+    if (quickStartBtn) {
+        quickStartBtn.addEventListener('click', () => {
+            quickStartBtn.style.transform = 'scale(0.95)';
+            setTimeout(() => {
+                quickStartBtn.style.transform = '';
+                window.location.href = 'console.html';
+            }, 150);
+        });
+    }
+});
        ```
        </details>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 auth.js</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/scripts/auth.js frontend/demo/scripts/auth.js
new file mode 100644
index 0000000..8a98b65
--- /dev/null
+++ frontend/demo/scripts/auth.js
@@ -0,0 +1,54 @@
+/**
+ * auth.js - 登入/註冊邏輯 (靜態 Demo 版)
+ */
+document.addEventListener('DOMContentLoaded', () => {
+    const loginForm = document.getElementById('login');
+    const registerForm = document.getElementById('register');
+    const modal = document.getElementById('auth-modal');
+    const modalForms = document.querySelectorAll('.auth-modal-form');
+    
+    // 模擬登入
+    loginForm?.addEventListener('submit', (e) => {
+        e.preventDefault();
+        const msg = document.getElementById('login-message');
+        if (msg) msg.textContent = '登入中...';
+        
+        setTimeout(() => {
+            window.location.href = 'dashboard.html';
+        }, 800);
+    });
+
+    // 模擬註冊
+    registerForm?.addEventListener('submit', (e) => {
+        e.preventDefault();
+        const msg = document.getElementById('register-message');
+        if (msg) msg.textContent = '註冊成功，請登入...';
+        
+        setTimeout(() => {
+            closeModal();
+        }, 1500);
+    });
+
+    // 切換 Modal
+    document.querySelectorAll('[data-auth-open]').forEach(btn => {
+        btn.addEventListener('click', () => {
+            const panelId = btn.getAttribute('data-auth-open');
+            openModal(panelId);
+        });
+    });
+
+    document.querySelectorAll('[data-auth-close]').forEach(btn => {
+        btn.addEventListener('click', closeModal);
+    });
+
+    function openModal(panelId) {
+        modal?.classList.add('is-open');
+        modalForms.forEach(f => {
+            f.classList.toggle('is-active', f.getAttribute('data-auth-panel') === panelId);
+        });
+    }
+
+    function closeModal() {
+        modal?.classList.remove('is-open');
+    }
+});
        ```
        </details>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 devices.js</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/scripts/devices.js frontend/demo/scripts/devices.js
new file mode 100644
index 0000000..2dfeb57
--- /dev/null
+++ frontend/demo/scripts/devices.js
@@ -0,0 +1,163 @@
+/**
+ * devices.js - 裝置管理核心邏輯 (靜態 Demo 版)
+ */
+
+document.addEventListener('DOMContentLoaded', () => {
+    
+    let pairedDevices = [
+        {
+            id: "ESP32-9A4B",
+            device_name: "工作桌 ESP32 番茄鐘",
+            device_type: "ESP32 Pomodoro",
+            is_online: true,
+            is_active: true
+        }
+    ];
+    let pendingDevices = []; 
+    let isSearching = false;
+
+    const UIManager = {
+        containers: {
+            pending: document.getElementById('pending-devices-list'),
+            paired: document.getElementById('paired-devices-list'),
+            statPaired: document.getElementById('stat-paired-count'),
+            statPending: document.getElementById('stat-pending-count'),
+            statTotal: document.getElementById('stat-total-count'),
+            searchBtn: document.getElementById('search-toggle-btn')
+        },
+
+        init() {
+            if (this.containers.searchBtn) {
+                this.containers.searchBtn.addEventListener('click', () => this.handleToggleSearch());
+            }
+            this.refreshUI();
+        },
+
+        updateSearchBtnUI(searching) {
+            if (!this.containers.searchBtn) return;
+            if (searching) {
+                this.containers.searchBtn.textContent = '停止搜尋';
+                this.containers.searchBtn.classList.replace('bg-blue', 'bg-gray');
+            } else {
+                this.containers.searchBtn.textContent = '啟動搜尋';
+                this.containers.searchBtn.classList.replace('bg-gray', 'bg-blue');
+            }
+        },
+
+        handleToggleSearch() {
+            isSearching = !isSearching;
+            this.updateSearchBtnUI(isSearching);
+            if (isSearching) {
+                // 模擬搜尋到一個裝置
+                setTimeout(() => {
+                    if (isSearching) {
+                        pendingDevices = [{
+                            chip_id: "ESP32-DUMMY",
+                            device_name: "客廳 ESP32",
+                            device_type: "ESP32 Pomodoro",
+                            ip: "192.168.1.105"
+                        }];
+                        this.refreshUI();
+                    }
+                }, 2000);
+            } else {
+                pendingDevices = [];
+            }
+            this.refreshUI();
+        },
+
+        refreshUI() {
+            const pairedCount = pairedDevices.length;
+            const pendingCount = pendingDevices.length;
+            if (this.containers.statPaired) this.containers.statPaired.textContent = pairedCount;
+            if (this.containers.statPending) this.containers.statPending.textContent = pendingCount;
+            if (this.containers.statTotal) this.containers.statTotal.textContent = pairedCount + pendingCount;
+            this.renderPairedList();
+            this.renderPendingList();
+        },
+
+        renderPairedList() {
+            const container = this.containers.paired;
+            if (!container) return;
+            container.innerHTML = '';
+            if (pairedDevices.length === 0) {
+                container.innerHTML = `<p style="grid-column: 1/-1; text-align: center; color: var(--text-secondary); padding: 20px;">暫無已配對裝置</p>`;
+                return;
+            }
+            pairedDevices.forEach(device => {
+                const card = this.createPairedCard(device);
+                container.appendChild(card);
+            });
+        },
+
+        renderPendingList() {
+            const container = this.containers.pending;
+            if (!container) return;
+            container.innerHTML = '';
+            if (pendingDevices.length === 0) {
+                const msg = isSearching ? '正在搜尋附近的裝置...' : '點擊「啟動搜尋」來尋找附近的裝置';
+                container.innerHTML = `<p style="grid-column: 1/-1; text-align: center; color: var(--text-secondary); padding: 20px;">${msg}</p>`;
+                return;
+            }
+            pendingDevices.forEach(device => {
+                const card = this.createPendingCard(device);
+                container.appendChild(card);
+            });
+        },
+
+        createPairedCard(device) {
+            const div = document.createElement('div');
+            div.className = `device-card card-green`;
+            div.innerHTML = `
+                <div class="device-header">
+                    <h4 class="device-name">
+                        <span class="name-text">${device.device_name}</span>
+                        <div class="flex gap-2">
+                             <button class="btn-edit" title="編輯名稱"><i class="fa-solid fa-pen"></i></button>
+                             <button class="btn-delete text-red-500" title="刪除裝置"><i class="fa-solid fa-trash"></i></button>
+                        </div>
+                    </h4>
+                    <p>${device.device_type} (ID: ${device.id})</p>
+                </div>
+                <div class="device-body">
+                    <div class="device-row">
+                        <span class="label">狀態</span>
+                        <span class="badge bg-green"><i class="fa-solid fa-wifi"></i> 運作中</span>
+                    </div>
+                </div>
+            `;
+            return div;
+        },
+
+        createPendingCard(device) {
+            const div = document.createElement('div');
+            div.className = `device-card card-blue`;
+            div.innerHTML = `
+                <div class="device-header">
+                    <h4 class="device-name">${device.device_name}</h4>
+                    <p>${device.device_type} (Chip ID: ${device.chip_id})</p>
+                </div>
+                <div class="device-body">
+                    <div class="device-row">
+                        <span class="label">IP 位址</span>
+                        <span class="value">${device.ip}</span>
+                    </div>
+                </div>
+                <button class="btn-pair bg-blue w-full mt-4">配對並新增</button>
+            `;
+            div.querySelector('.btn-pair').addEventListener('click', () => {
+                pairedDevices.push({
+                    id: device.chip_id,
+                    device_name: device.device_name,
+                    device_type: device.device_type,
+                    is_online: true
+                });
+                pendingDevices = [];
+                this.refreshUI();
+            });
+            return div;
+        }
+    };
+
+    UIManager.init();
+});
        ```
        </details>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 global.js</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/scripts/global.js frontend/demo/scripts/global.js
new file mode 100644
index 0000000..234a034
--- /dev/null
+++ frontend/demo/scripts/global.js
@@ -0,0 +1,115 @@
+// global.js - 靜態 Demo 版 (隔離 API)
+document.addEventListener('DOMContentLoaded', () => {
+    
+    // --- 0. 靜態模擬 API (隔離後端) ---
+    window.apiFetch = async (url, options = {}) => {
+        console.log(`[Demo API Mock] Request to: ${url}`);
+        
+        // 模擬延遲
+        await new Promise(resolve => setTimeout(resolve, 300));
+
+        if (url.includes('/pomodoros/')) {
+            // 生成隨機歷史數據
+            const results = [];
+            const now = new Date();
+            for (let i = 0; i < 30; i++) {
+                const d = new Date();
+                d.setDate(now.getDate() - i);
+                const count = Math.floor(Math.random() * 5) + 1;
+                for (let j = 0; j < count; j++) {
+                    const st = new Date(d);
+                    st.setHours(9 + Math.floor(Math.random() * 12), Math.floor(Math.random() * 60));
+                    results.push({
+                        start_time: st.toISOString(),
+                        duration: 25 * 60
+                    });
+                }
+            }
+            return results;
+        }
+
+        if (url.includes('/devices/broadcast/')) {
+            return { is_broadcasting: localStorage.getItem('demo_broadcasting') === 'true' };
+        }
+
+        if (url.includes('/devices/')) {
+            return [{
+                id: "ESP32-9A4B",
+                device_name: "工作桌 ESP32 番茄鐘",
+                device_type: "ESP32 Pomodoro",
+                is_online: true,
+                is_active: true
+            }];
+        }
+
+        return {};
+    };
+
+    // --- 1. 主題切換邏輯 ---
+    function applyTheme(mode) {
+        const body = document.body;
+        let resolvedTheme = mode;
+        if (mode === 'auto') {
+            const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
+            if (prefersDark) {
+                resolvedTheme = 'dark';
+            } else {
+                const now = new Date();
+                const hours = now.getHours();
+                resolvedTheme = (hours < 6 || hours >= 18) ? 'dark' : 'light';
+            }
+        }
+        
+        if (resolvedTheme === 'dark') {
+            body.classList.add('dark-theme');
+        } else {
+            body.classList.remove('dark-theme');
+        }
+    }
+    window.syncAppTheme = applyTheme;
+
+    function initTheme() {
+        const savedTheme = localStorage.getItem('appTheme') || 'light';
+        applyTheme(savedTheme);
+    }
+    initTheme();
+
+    // --- 2. 側邊欄資料同步 (使用靜態資料) ---
+    function syncSidebar() {
+        const sidebarName = document.querySelector('.sidebar .user-name');
+        const sidebarAvatar = document.querySelector('.sidebar .avatar');
+        const sidebarStatus = document.querySelector('.sidebar .user-status');
+
+        if (sidebarName) sidebarName.textContent = "王小明 (Demo)";
+        if (sidebarAvatar) sidebarAvatar.src = "https://i.pravatar.cc/150?img=47";
+        
+        const savedStatusText = localStorage.getItem('pomodoroStatusText') || '休息模式中';
+        const savedStatusColor = localStorage.getItem('pomodoroStatusColor') || '#9ca3af';
+        if (sidebarStatus) {
+            sidebarStatus.innerHTML = `<span class="status-dot" style="background-color: ${savedStatusColor}"></span> ${savedStatusText}`;
+        }
+    }
+
+    // --- 3. 數據同步 ---
+    function syncDashboardStats() {
+        const dashboardTodayTime = document.getElementById('dashboard-today-time');
+        const dashboardPomodoroCount = document.getElementById('dashboard-pomodoro-count');
+        const dashboardPomodoroBar = document.getElementById('dashboard-pomodoro-bar');
+        const dashboardDeviceCount = document.getElementById('dashboard-device-count');
+
+        if (dashboardTodayTime) dashboardTodayTime.textContent = "4h 25m";
+        if (dashboardPomodoroCount) dashboardPomodoroCount.textContent = "5/8";
+        if (dashboardPomodoroBar) dashboardPomodoroBar.style.width = "62.5%";
+        if (dashboardDeviceCount) dashboardDeviceCount.textContent = "1";
+    }
+
+    syncSidebar();
+    syncDashboardStats();
+
+    // 監聽本地儲存變更 (主題等)
+    window.addEventListener('storage', (event) => {
+        if (event.key === 'appTheme') {
+            applyTheme(localStorage.getItem('appTheme') || 'light');
+        }
+    });
+});
        ```
        </details>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 history.js</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/scripts/history.js frontend/demo/scripts/history.js
new file mode 100644
index 0000000..38dcf8d
--- /dev/null
+++ frontend/demo/scripts/history.js
@@ -0,0 +1,239 @@
+/**
+ * history.js - 處理歷史紀錄統計與圖表 (靜態 Demo 版)
+ */
+
+document.addEventListener('DOMContentLoaded', async () => {
+
+    const totalFocusEl = document.getElementById('history-total-focus');
+    const totalPomodorosEl = document.getElementById('history-total-pomodoros');
+    const averageFocusEl = document.getElementById('history-average-focus');
+    const streakDaysEl = document.getElementById('history-streak-days');
+
+    const btnToday = document.getElementById('history-range-today');
+    const btnWeek = document.getElementById('history-range-week');
+    const btnMonth = document.getElementById('history-range-month');
+
+    let sessions = [];
+    let statsByDate = {}; // { "toDateString": { seconds, count } }
+
+    const RANGE_KEYS = {
+        today: 'today',
+        week: 'week',
+        month: 'month'
+    };
+
+    // 1. 獲取資料 (改為直接生成模擬數據)
+    function fetchMockData() {
+        sessions = [];
+        statsByDate = {};
+        const now = new Date();
+        // 生成最近 90 天的模擬數據
+        for (let i = 0; i < 90; i++) {
+            const d = new Date();
+            d.setDate(now.getDate() - i);
+            const dayKey = d.toDateString();
+            
+            // 隨機 1-5 顆番茄
+            const count = Math.floor(Math.random() * 5) + (i < 7 ? 2 : 1); 
+            const seconds = count * 25 * 60;
+            
+            statsByDate[dayKey] = { seconds, count };
+            
+            for (let j = 0; j < count; j++) {
+                const st = new Date(d);
+                st.setHours(9 + Math.floor(Math.random() * 12), Math.floor(Math.random() * 60));
+                sessions.push({
+                    start_time: st.toISOString(),
+                    duration: 25 * 60
+                });
+            }
+        }
+    }
+
+    function setActiveRange(range) {
+        const map = { today: btnToday, week: btnWeek, month: btnMonth };
+        Object.keys(map).forEach((k) => {
+            const el = map[k];
+            if (!el) return;
+            el.classList.toggle('active', k === range);
+        });
+    }
+
+    function getWeekStart(date) {
+        const d = new Date(date);
+        d.setHours(0, 0, 0, 0);
+        const day = d.getDay();
+        const diff = (day === 0 ? -6 : 1 - day);
+        d.setDate(d.getDate() + diff);
+        return d;
+    }
+
+    function getRangeDates(range) {
+        const now = new Date();
+        const end = new Date(now);
+        end.setHours(23, 59, 59, 999);
+
+        let start;
+        if (range === RANGE_KEYS.today) {
+            start = new Date(now);
+            start.setHours(0, 0, 0, 0);
+        } else if (range === RANGE_KEYS.week) {
+            start = getWeekStart(now);
+        } else {
+            start = new Date(now.getFullYear(), now.getMonth(), 1);
+            start.setHours(0, 0, 0, 0);
+        }
+
+        const dates = [];
+        for (let d = new Date(start); d <= end; d.setDate(d.getDate() + 1)) {
+            dates.push(new Date(d));
+        }
+        return dates;
+    }
+
+    function formatHM(seconds) {
+        const h = Math.floor(seconds / 3600);
+        const m = Math.floor((seconds % 3600) / 60);
+        return `${h}h ${m}m`;
+    }
+
+    function renderTopStats(range) {
+        const dates = getRangeDates(range);
+
+        let totalSeconds = 0;
+        let totalPomodoros = 0;
+        let usedDays = 0;
+
+        dates.forEach((d) => {
+            const dayKey = d.toDateString();
+            const stat = statsByDate[dayKey] || { seconds: 0, count: 0 };
+            if (stat.seconds > 0) usedDays++;
+            totalSeconds += stat.seconds;
+            totalPomodoros += stat.count;
+        });
+
+        // 連續天數 (從今天往前算)
+        let streak = 0;
+        let checkDate = new Date();
+        while (statsByDate[checkDate.toDateString()] && statsByDate[checkDate.toDateString()].seconds > 0) {
+            streak++;
+            checkDate.setDate(checkDate.getDate() - 1);
+        }
+
+        if (totalFocusEl) totalFocusEl.textContent = formatHM(totalSeconds);
+        if (totalPomodorosEl) totalPomodorosEl.textContent = `${totalPomodoros} 個`;
+        if (averageFocusEl) {
+            const avg = usedDays > 0 ? totalSeconds / usedDays : 0;
+            averageFocusEl.textContent = formatHM(avg) + '/天';
+        }
+        if (streakDaysEl) streakDaysEl.innerHTML = `<span class="text-green">${streak} 天</span> 🔥`;
+    }
+
+    function renderCharts() {
+        // 熱力圖
+        const heatmapContainer = document.getElementById('heatmapContainer');
+        if (heatmapContainer) {
+            heatmapContainer.innerHTML = '';
+            const weeks = 52; // 增加到 52 週以填滿板塊
+            const colors = ['#ebedf0', '#c6e48b', '#7bc96f', '#239a3b', '#196127'];
+            for (let w = 0; w < weeks; w++) {
+                const col = document.createElement('div');
+                col.className = 'heatmap-col';
+                for (let d = 0; d < 7; d++) {
+                    const cell = document.createElement('div');
+                    cell.className = 'heatmap-cell';
+                    const targetDate = new Date();
+                    targetDate.setDate(targetDate.getDate() - ((weeks - w - 1) * 7 + (6 - d)));
+                    const dayKey = targetDate.toDateString();
+                    const stat = statsByDate[dayKey] || { seconds: 0 };
+                    const minutes = Math.floor(stat.seconds / 60);
+                    let intensity = 0;
+                    if (minutes > 120) intensity = 4;
+                    else if (minutes > 60) intensity = 3;
+                    else if (minutes > 30) intensity = 2;
+                    else if (minutes > 0) intensity = 1;
+                    cell.style.backgroundColor = colors[intensity];
+                    cell.title = `${targetDate.toLocaleDateString()}: ${minutes}m`;
+                    col.appendChild(cell);
+                }
+                heatmapContainer.appendChild(col);
+            }
+        }
+
+        // 時段分佈
+        const barCtx = document.getElementById('timeDistributionChart');
+        if (barCtx) {
+            const hourlyStats = new Array(7).fill(0); 
+            sessions.forEach(s => {
+                const hour = new Date(s.start_time).getHours();
+                const dur = Math.round((s.duration || 0) / 60);
+                if (hour < 6) hourlyStats[0] += dur;
+                else if (hour < 9) hourlyStats[1] += dur;
+                else if (hour < 12) hourlyStats[2] += dur;
+                else if (hour < 14) hourlyStats[3] += dur;
+                else if (hour < 18) hourlyStats[4] += dur;
+                else if (hour < 21) hourlyStats[5] += dur;
+                else hourlyStats[6] += dur;
+            });
+
+            new Chart(barCtx, {
+                type: 'bar',
+                data: {
+                    labels: ['00-06', '06-09', '09-12', '12-14', '14-18', '18-21', '21-24'],
+                    datasets: [{ label: '分鐘', data: hourlyStats, backgroundColor: '#10b981' }]
+                },
+                options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { display: false } } }
+            });
+        }
+
+        // 每週效率雷達圖
+        const radarCtx = document.getElementById('efficiencyRadarChart');
+        if (radarCtx) {
+            new Chart(radarCtx, {
+                type: 'radar',
+                data: {
+                    labels: ['週一', '週二', '週三', '週四', '週五', '週六', '週日'],
+                    datasets: [{
+                        label: '效率評分',
+                        data: [85, 72, 90, 88, 65, 45, 55],
+                        backgroundColor: 'rgba(16, 185, 129, 0.2)',
+                        borderColor: '#10b981',
+                        pointBackgroundColor: '#10b981',
+                        borderWidth: 2
+                    }]
+                },
+                options: {
+                    responsive: true,
+                    maintainAspectRatio: false,
+                    scales: {
+                        r: {
+                            min: 0,
+                            max: 100,
+                            ticks: { stepSize: 25, display: false },
+                            grid: { color: 'rgba(0,0,0,0.05)' },
+                            angleLines: { color: 'rgba(0,0,0,0.05)' },
+                            pointLabels: { font: { size: 12 } }
+                        }
+                    },
+                    plugins: { legend: { display: false } }
+                }
+            });
+        }
+    }
+
+    fetchMockData();
+    const currentRange = RANGE_KEYS.month;
+    setActiveRange(currentRange);
+    renderTopStats(currentRange);
+    renderCharts();
+
+    [btnToday, btnWeek, btnMonth].forEach(btn => {
+        if (btn) {
+            btn.addEventListener('click', (e) => {
+                const range = e.currentTarget.id.replace('history-range-', '');
+                setActiveRange(range);
+                renderTopStats(range);
+            });
+        }
+    });
+});
        ```
        </details>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 report.js</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/scripts/report.js frontend/demo/scripts/report.js
new file mode 100644
index 0000000..ed19689
--- /dev/null
+++ frontend/demo/scripts/report.js
@@ -0,0 +1,116 @@
+/**
+ * report.js - AI 分析報告 (靜態 Demo 版)
+ */
+document.addEventListener('DOMContentLoaded', () => {
+    
+    // 初始化所有圖表與數據
+    function initMockReport() {
+        // 1. Hero Score
+        const heroScore = document.querySelector('.score-circle');
+        const heroTitle = document.querySelector('.report-hero h3');
+        const heroDesc = document.querySelector('.report-hero p');
+        
+        if (heroScore) heroScore.childNodes[0].textContent = "88";
+        if (heroTitle) heroTitle.textContent = "表現優秀！";
+        if (heroDesc) heroDesc.textContent = "本週專注效率穩定提升，平均專注時長增加了 12%";
+
+        // 2. Stats Grid
+        const stats = document.querySelectorAll('.report-stats-grid .card h3');
+        const subTexts = document.querySelectorAll('.report-stats-grid .card .text-xs');
+        
+        if (stats[0]) stats[0].textContent = "92%";
+        if (subTexts[0]) subTexts[0].textContent = "↑ 5% vs 上週";
+        
+        if (stats[1]) stats[1].textContent = "15%";
+        if (subTexts[1]) subTexts[1].textContent = "↓ 3% vs 上週";
+        
+        if (stats[2]) stats[2].textContent = "85/100";
+        if (subTexts[2]) subTexts[2].textContent = "姿勢評分優良";
+        
+        if (stats[3]) stats[3].textContent = "78/100";
+        if (subTexts[3]) subTexts[3].textContent = "休息品質穩定";
+
+        // 3. Bars Section
+        const fills = document.querySelectorAll('.report-bar-fill');
+        const vals = document.querySelectorAll('.bar-val');
+        const percentages = [92, 85, 78, 82, 88];
+        
+        fills.forEach((f, i) => {
+            if (percentages[i]) f.style.width = percentages[i] + '%';
+        });
+        vals.forEach((v, i) => {
+            if (percentages[i]) v.textContent = percentages[i] + '/100';
+        });
+
+        // 4. Summary
+        const summaryH2 = document.querySelectorAll('.report-summary h2');
+        if (summaryH2[0]) summaryH2[0].textContent = "124";
+        if (summaryH2[1]) summaryH2[1].textContent = "85%";
+        if (summaryH2[2]) summaryH2[2].textContent = "12%";
+
+        // 5. Charts (Radar, Posture, Fatigue)
+        initCharts();
+    }
+
+    function initCharts() {
+        // Radar Chart
+        const radarCtx = document.getElementById('multiRadarChart');
+        if (radarCtx) {
+            new Chart(radarCtx, {
+                type: 'radar',
+                data: {
+                    labels: ['專注力', '效率', '持續力', '休息品質', '時間管理'],
+                    datasets: [{
+                        label: '個人表現',
+                        data: [92, 85, 78, 82, 88],
+                        backgroundColor: 'rgba(168, 85, 247, 0.2)',
+                        borderColor: '#a855f7',
+                        pointBackgroundColor: '#a855f7'
+                    }]
+                },
+                options: {
+                    scales: { r: { min: 0, max: 100 } },
+                    plugins: { legend: { display: false } }
+                }
+            });
+        }
+
+        // Posture Chart
+        const postureCtx = document.getElementById('postureChart');
+        if (postureCtx) {
+            new Chart(postureCtx, {
+                type: 'line',
+                data: {
+                    labels: ['09:00', '11:00', '13:00', '15:00', '17:00'],
+                    datasets: [{
+                        label: '姿勢評分',
+                        data: [90, 88, 75, 82, 85],
+                        borderColor: '#3b82f6',
+                        tension: 0.4
+                    }]
+                },
+                options: { responsive: true, maintainAspectRatio: false }
+            });
+        }
+
+        // Fatigue Chart
+        const fatigueCtx = document.getElementById('fatigueChart');
+        if (fatigueCtx) {
+            new Chart(fatigueCtx, {
+                type: 'line',
+                data: {
+                    labels: ['09:00', '11:00', '13:00', '15:00', '17:00'],
+                    datasets: [{
+                        label: '疲勞指數',
+                        data: [10, 25, 40, 65, 45],
+                        borderColor: '#ea580c',
+                        tension: 0.4
+                    }]
+                },
+                options: { responsive: true, maintainAspectRatio: false }
+            });
+        }
+    }
+
+    initMockReport();
+});
        ```
        </details>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 settings.js</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/scripts/settings.js frontend/demo/scripts/settings.js
new file mode 100644
index 0000000..698e802
--- /dev/null
+++ frontend/demo/scripts/settings.js
@@ -0,0 +1,64 @@
+/**
+ * settings.js - 管理個人資料與應用程式設定 (靜態 Demo 版)
+ */
+document.addEventListener('DOMContentLoaded', () => {
+    
+    // 選取 DOM 元素
+    const nameInput = document.getElementById('setting-name');
+    const saveProfileBtn = document.getElementById('save-profile-btn');
+
+    // 番茄鐘設定相關元素
+    const focusMinutesInput = document.getElementById('setting-focus-minutes');
+    const shortBreakInput = document.getElementById('setting-short-break-minutes');
+    const longBreakInput = document.getElementById('setting-long-break-minutes');
+    const dailyTargetInput = document.getElementById('setting-daily-target');
+    const savePomodoroBtn = document.getElementById('save-pomodoro-btn');
+
+    // 外觀設定
+    const themeSelect = document.getElementById('theme-select');
+
+    // 1. 初始化：載入靜態資料
+    function loadProfile() {
+        if (nameInput) nameInput.value = "王小明 (Demo)";
+    }
+
+    // 2. 儲存個人資料 (純 Demo 效果)
+    saveProfileBtn?.addEventListener('click', () => {
+        saveProfileBtn.textContent = '儲存中...';
+        setTimeout(() => {
+            saveProfileBtn.innerHTML = '<i class="fa-solid fa-check"></i> 已儲存';
+            setTimeout(() => saveProfileBtn.textContent = '儲存個人資料', 1500);
+        }, 1000);
+    });
+
+    // 3. 番茄鐘設定
+    function initPomodoroSettings() {
+        if (focusMinutesInput) focusMinutesInput.value = localStorage.getItem('pomodoroWorkMinutes') || '25';
+        if (shortBreakInput) shortBreakInput.value = localStorage.getItem('pomodoroShortBreakMinutes') || '5';
+        if (longBreakInput) longBreakInput.value = localStorage.getItem('pomodoroLongBreakMinutes') || '15';
+        if (dailyTargetInput) dailyTargetInput.value = localStorage.getItem('pomodoroDailyTarget') || '8';
+    }
+
+    savePomodoroBtn?.addEventListener('click', () => {
+        localStorage.setItem('pomodoroWorkMinutes', focusMinutesInput.value);
+        localStorage.setItem('pomodoroShortBreakMinutes', shortBreakInput.value);
+        localStorage.setItem('pomodoroLongBreakMinutes', longBreakInput.value);
+        localStorage.setItem('pomodoroDailyTarget', dailyTargetInput.value);
+        
+        savePomodoroBtn.innerHTML = '<i class="fa-solid fa-check"></i> 已儲存';
+        setTimeout(() => savePomodoroBtn.textContent = '儲存設定', 1500);
+    });
+
+    // 4. 主題切換
+    if (themeSelect) {
+        themeSelect.value = localStorage.getItem('appTheme') || 'light';
+        themeSelect.addEventListener('change', () => {
+            const newTheme = themeSelect.value;
+            localStorage.setItem('appTheme', newTheme);
+            if (window.syncAppTheme) window.syncAppTheme(newTheme);
+        });
+    }
+
+    loadProfile();
+    initPomodoroSettings();
+});
        ```
        </details>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 timer.js</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/scripts/timer.js frontend/demo/scripts/timer.js
new file mode 100644
index 0000000..07fa793
--- /dev/null
+++ frontend/demo/scripts/timer.js
@@ -0,0 +1,128 @@
+/**
+ * timer.js - 番茄鐘計時邏輯 (靜態 Demo 版)
+ */
+document.addEventListener('DOMContentLoaded', () => {
+    let WORK_TIME = 25 * 60;
+    let BREAK_TIME = 5 * 60;
+    let LONG_BREAK_TIME = 15 * 60;
+    let DAILY_TARGET = 8;
+
+    function loadDurationsFromSettings() {
+        const savedWorkMinutes = parseInt(localStorage.getItem('pomodoroWorkMinutes') || '25');
+        const savedBreakMinutes = parseInt(localStorage.getItem('pomodoroShortBreakMinutes') || '5');
+        const savedLongBreakMinutes = parseInt(localStorage.getItem('pomodoroLongBreakMinutes') || '15');
+        const savedDailyTarget = parseInt(localStorage.getItem('pomodoroDailyTarget') || '8');
+
+        WORK_TIME = savedWorkMinutes * 60;
+        BREAK_TIME = savedBreakMinutes * 60;
+        LONG_BREAK_TIME = savedLongBreakMinutes * 60;
+        DAILY_TARGET = savedDailyTarget;
+        
+        updateTimerUI();
+    }
+
+    // 模擬裝置連線狀態
+    function updateDeviceStatuses() {
+        const pomodoroBadge = document.getElementById(`pomodoros-online-status`);
+        const pomodoroDetail = document.getElementById(`pomodoros-online-detail`);
+        if (pomodoroBadge && pomodoroDetail) {
+            pomodoroBadge.textContent = '已連線';
+            pomodoroBadge.className = 'badge badge-green';
+            pomodoroDetail.textContent = `工作桌 ESP32 番茄鐘 (ID: ESP32-9A4B)`;
+        }
+
+        const camBadge = document.getElementById(`cam-online-status`);
+        const camDetail = document.getElementById(`cam-online-detail`);
+        if (camBadge && camDetail) {
+            camBadge.textContent = '已連線';
+            camBadge.className = 'badge badge-green';
+            camDetail.textContent = `AI Vision 攝影機 (ID: CAM-7F22)`;
+        }
+    }
+
+    function updateTimerUI() {
+        const infoText = document.getElementById('timer-info-text');
+        if (infoText) {
+            const workMin = Math.floor(WORK_TIME / 60);
+            const breakMin = Math.floor(BREAK_TIME / 60);
+            const longBreakMin = Math.floor(LONG_BREAK_TIME / 60);
+            infoText.textContent = `專注 ${workMin}m | 休息 ${breakMin}m | 長休 ${longBreakMin}m`;
+        }
+    }
+
+    loadDurationsFromSettings();
+    updateDeviceStatuses();
+
+    let isRunning = false;
+    let timerInterval = null;
+    let isWorkMode = true;
+    let timeLeft = WORK_TIME;
+
+    const timeDisplay = document.getElementById('timeDisplay');
+    const modeDisplay = document.getElementById('modeDisplay');
+    const mainActionBtn = document.getElementById('mainActionBtn');
+    const playBtn = document.getElementById('playBtn');
+    const resetBtn = document.getElementById('resetBtn');
+
+    const circle = document.querySelector('.progress-ring__circle');
+    const radius = circle.r.baseVal.value;
+    const circumference = radius * 2 * Math.PI;
+    circle.style.strokeDasharray = `${circumference} ${circumference}`;
+    circle.style.strokeDashoffset = 0;
+
+    function setProgress(percent) {
+        const offset = circumference - percent / 100 * circumference;
+        circle.style.strokeDashoffset = offset;
+    }
+
+    function updateDisplay() {
+        const minutes = Math.floor(timeLeft / 60);
+        const seconds = timeLeft % 60;
+        if (timeDisplay) timeDisplay.textContent = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
+        
+        let totalTime = isWorkMode ? WORK_TIME : BREAK_TIME;
+        let percent = (timeLeft / totalTime) * 100;
+        setProgress(percent);
+    }
+
+    function toggleTimer() {
+        if (isRunning) {
+            clearInterval(timerInterval);
+            if (mainActionBtn) mainActionBtn.textContent = isWorkMode ? '繼續專注' : '繼續休息';
+            if (playBtn) playBtn.innerHTML = '<i class="fa-solid fa-play"></i>';
+        } else {
+            timerInterval = setInterval(() => {
+                if (timeLeft > 0) {
+                    timeLeft--;
+                    updateDisplay();
+                } else {
+                    clearInterval(timerInterval);
+                    isWorkMode = !isWorkMode;
+                    timeLeft = isWorkMode ? WORK_TIME : BREAK_TIME;
+                    if (modeDisplay) modeDisplay.textContent = isWorkMode ? '專注模式' : '休息模式';
+                    updateDisplay();
+                    isRunning = false;
+                    if (mainActionBtn) mainActionBtn.textContent = isWorkMode ? '開始專注' : '開始休息';
+                    if (playBtn) playBtn.innerHTML = '<i class="fa-solid fa-play"></i>';
+                    alert(isWorkMode ? '休息結束！' : '專注完成！');
+                }
+            }, 1000);
+            if (mainActionBtn) mainActionBtn.textContent = '暫停';
+            if (playBtn) playBtn.innerHTML = '<i class="fa-solid fa-pause"></i>';
+        }
+        isRunning = !isRunning;
+    }
+
+    if (mainActionBtn) mainActionBtn.addEventListener('click', toggleTimer);
+    if (playBtn) playBtn.addEventListener('click', toggleTimer);
+    if (resetBtn) resetBtn.addEventListener('click', () => {
+        clearInterval(timerInterval);
+        isRunning = false;
+        timeLeft = isWorkMode ? WORK_TIME : BREAK_TIME;
+        updateDisplay();
+        if (mainActionBtn) mainActionBtn.textContent = isWorkMode ? '開始專注' : '開始休息';
+        if (playBtn) playBtn.innerHTML = '<i class="fa-solid fa-play"></i>';
+    });
+
+    updateDisplay();
+});
        ```
        </details>
    </details>
    <details style='margin-left: 20px; margin-bottom: 5px; border-left: 2px solid #ddd; padding-left: 10px;'>
    <summary>📁 frontend/demo/</summary>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 settings.html</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/settings.html frontend/demo/settings.html
new file mode 100644
index 0000000..576fa76
--- /dev/null
+++ frontend/demo/settings.html
@@ -0,0 +1,233 @@
+<!DOCTYPE html>
+<html lang="zh-TW">
+
+<head>
+    <meta charset="UTF-8">
+    <meta name="viewport" content="width=device-width, initial-scale=1.0">
+    <title>Smart Pomodoro - 個人設定</title>
+    <!-- Google Fonts -->
+    <link rel="preconnect" href="https://fonts.googleapis.com">
+    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
+    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
+    <!-- Font Awesome -->
+    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
+    <link rel="stylesheet" href="./styles/index.css">
+    <link rel="stylesheet" href="./styles/settings.css">
+</head>
+
+<body>
+    <div class="app-wrapper">
+        <!-- 左側側邊欄 -->
+        <aside class="sidebar">
+            <div class="sidebar-header">
+                <div class="logo-icon"><i class="fa-solid fa-stopwatch"></i></div>
+                <div class="logo-text">
+                    <h1>Smart Pomodoro</h1>
+                    <p>AIoT Dashboard</p>
+                </div>
+            </div>
+
+            <a href="settings.html" class="user-profile-link">
+                <div class="user-profile">
+                    <img src="https://i.pravatar.cc/150?img=47" alt="User Avatar" class="avatar">
+                    <div class="user-info">
+                        <p class="user-name">王小明</p>
+                        <p class="user-status"><span class="status-dot"></span> 專注模式中</p>
+                    </div>
+                </div>
+            </a>
+
+            <nav class="sidebar-nav">
+                <a href="dashboard.html" class="nav-item">
+                    <i class="fa-solid fa-border-all"></i>
+                    <span>儀表板</span>
+                </a>
+                <a href="console.html" class="nav-item">
+                    <i class="fa-solid fa-stopwatch"></i>
+                    <span>番茄鐘</span>
+                </a>
+                <a href="devices.html" class="nav-item">
+                    <i class="fa-solid fa-microchip"></i>
+                    <span>裝置管理</span>
+                </a>
+                <a href="history.html" class="nav-item">
+                    <i class="fa-solid fa-chart-line"></i>
+                    <span>歷史與統計</span>
+                </a>
+                <a href="report.html" class="nav-item">
+                    <i class="fa-solid fa-bolt"></i>
+                    <span>AI 分析報告</span>
+                </a>
+                <a href="settings.html" class="nav-item active">
+                    <i class="fa-solid fa-gear"></i>
+                    <span>個人設定</span>
+                </a>
+            </nav>
+
+            <div class="sidebar-footer">
+                <p>v1.0.0 &copy; 2026 Smart Pomodoro</p>
+            </div>
+        </aside>
+
+        <!-- 主要內容區 -->
+        <main class="main-content">
+            <header class="page-header text-left">
+                <h2>個人設定</h2>
+                <p>管理您的帳號與偏好設定</p>
+            </header>
+
+            <!-- Card 1: 變更個人資料 -->
+            <div class="card settings-card mb-24">
+                <h3 class="settings-card-title"><i class="fa-regular fa-user"
+                        style="color:#6b7280; margin-right:8px;"></i> 個人資料</h3>
+
+                <div class="settings-profile-row">
+                    <img src="https://i.pravatar.cc/150?img=47" alt="User Avatar" class="settings-avatar"
+                        id="setting-avatar-preview">
+                    <div class="settings-profile-actions">
+                        <button class="settings-btn-outline" id="avatar-upload-btn">更換頭像</button>
+                        <input type="file" id="avatar-file-input" accept="image/png, image/jpeg" style="display:none">
+                        <p class="settings-hint">支援 JPG、PNG 格式，建議尺寸 400x400px</p>
+                    </div>
+                </div>
+
+                <div class="settings-form-row">
+                    <div class="form-group flex-1">
+                        <label>顯示名稱</label>
+                        <input type="text" class="settings-input" id="setting-name" value="王小明">
+                    </div>
+                    <div class="form-group flex-1">
+                        <label>電子郵件</label>
+                        <input type="email" class="settings-input" value="wang@example.com">
+                    </div>
+                </div>
+
+                <button class="settings-btn-save" id="save-profile-btn">儲存變更</button>
+            </div>
+
+            <!-- Card 2: 番茄鐘設定 -->
+            <div class="card settings-card mb-24">
+                <h3 class="settings-card-title"><i class="fa-regular fa-clock"
+                        style="color:#6b7280; margin-right:8px;"></i> 番茄鐘設定</h3>
+
+                <div class="settings-form-row pt-16">
+                    <div class="form-group flex-1">
+                        <label>專注時間 (分鐘)</label>
+                        <input type="number" class="settings-input" id="setting-focus-minutes" value="25" min="1">
+                    </div>
+                    <div class="form-group flex-1">
+                        <label>短休息 (分鐘)</label>
+                        <input type="number" class="settings-input" id="setting-short-break-minutes" value="5" min="1">
+                    </div>
+                    <div class="form-group flex-1">
+                        <label>長休息 (分鐘)</label>
+                        <input type="number" class="settings-input" id="setting-long-break-minutes" value="15" min="1">
+                    </div>
+                </div>
+
+                <div class="form-group" style="width: 32%; padding-top: 16px;">
+                    <label>每日目標 (番茄鐘數)</label>
+                    <input type="number" class="settings-input" id="setting-daily-target" value="8" min="1">
+                </div>
+
+                <div class="settings-toggle-row divider-top mt-24 pt-24">
+                    <div class="toggle-info">
+                        <h4>自動開始下一個番茄鐘</h4>
+                        <p>休息結束後自動開始計時</p>
+                    </div>
+                    <label class="toggle-switch"><input type="checkbox" checked><span
+                            class="toggle-slider"></span></label>
+                </div>
+
+                <div class="settings-toggle-row pt-16">
+                    <div class="toggle-info">
+                        <h4>啟用聲音提示</h4>
+                        <p>番茄鐘結束時播放提示音</p>
+                    </div>
+                    <label class="toggle-switch"><input type="checkbox" checked><span
+                            class="toggle-slider"></span></label>
+                </div>
+
+                <button class="settings-btn-save mt-24" id="save-pomodoro-btn">儲存番茄鐘設定</button>
+            </div>
+
+            <!-- Notification -->
+            <div class="card settings-card mb-24">
+                <h3 class="settings-card-title"><i class="fa-regular fa-bell"
+                        style="color:#6b7280; margin-right:8px;"></i> 通知設定</h3>
+                <div class="settings-toggle-row pt-16">
+                    <div class="toggle-info">
+                        <h4>桌面通知</h4>
+                        <p>顯示瀏覽器通知</p>
+                    </div>
+                    <label class="toggle-switch"><input type="checkbox" checked><span
+                            class="toggle-slider"></span></label>
+                </div>
+                <div class="settings-toggle-row pt-16">
+                    <div class="toggle-info">
+                        <h4>裝置通知</h4>
+                        <p>透過連接的裝置發送提醒</p>
+                    </div>
+                    <label class="toggle-switch"><input type="checkbox" checked><span
+                            class="toggle-slider"></span></label>
+                </div>
+                <div class="settings-toggle-row pt-16">
+                    <div class="toggle-info">
+                        <h4>每日總結</h4>
+                        <p>每天晚上發送專注總結</p>
+                    </div>
+                    <label class="toggle-switch"><input type="checkbox"><span class="toggle-slider"></span></label>
+                </div>
+            </div>
+
+            <!-- Appearance -->
+            <div class="card settings-card mb-24">
+                <h3 class="settings-card-title"><i class="fa-solid fa-palette"
+                        style="color:#6b7280; margin-right:8px;"></i> 外觀設定</h3>
+                <div class="form-group mt-16 mb-16">
+                    <label>主題</label>
+                    <select class="settings-input" id="theme-select">
+                        <option value="light">淺色模式</option>
+                        <option value="dark">深色模式</option>
+                        <option value="auto">跟隨系統</option>
+                    </select>
+                </div>
+                <div class="form-group">
+                    <label>語言</label>
+                    <select class="settings-input">
+                        <option>繁體中文</option>
+                        <option>English</option>
+                    </select>
+                </div>
+            </div>
+
+            <!-- Privacy -->
+            <div class="card settings-card mb-32">
+                <h3 class="settings-card-title"><i class="fa-solid fa-lock"
+                        style="color:#6b7280; margin-right:8px;"></i> 隱私與安全</h3>
+                <div class="settings-toggle-row pt-16">
+                    <div class="toggle-info">
+                        <h4>數據同步</h4>
+                        <p>在多個裝置間同步數據</p>
+                    </div>
+                    <label class="toggle-switch"><input type="checkbox" checked><span
+                            class="toggle-slider"></span></label>
+                </div>
+
+                <button class="settings-btn-action mt-24"><i class="fa-solid fa-globe" style="margin-right:8px;"></i>
+                    匯出我的數據</button>
+                <button class="settings-btn-action action-danger mt-8"><i class="fa-solid fa-lock"
+                        style="margin-right:8px;"></i> 刪除帳號</button>
+            </div>
+
+            <!-- Floating Help Button -->
+            <button class="btn-floating-help">
+                <i class="fa-solid fa-question"></i>
+            </button>
+        </main>
+    </div>
+    <script src="./scripts/global.js"></script>
+    <script src="./scripts/settings.js"></script>
+</body>
+
+</html>
\ No newline at end of file
        ```
        </details>
    </details>
    <details style='margin-left: 20px; margin-bottom: 5px; border-left: 2px solid #ddd; padding-left: 10px;'>
    <summary>📁 frontend/demo/styles/</summary>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 auth.css</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/styles/auth.css frontend/demo/styles/auth.css
new file mode 100644
index 0000000..5752919
--- /dev/null
+++ frontend/demo/styles/auth.css
@@ -0,0 +1,223 @@
+.auth-page {
+    min-height: 100vh;
+    display: grid;
+    grid-template-columns: minmax(280px, 0.85fr) minmax(420px, 1.15fr);
+    align-items: center;
+    gap: 48px;
+    padding: 56px;
+    background:
+        linear-gradient(135deg, rgba(16, 185, 129, 0.12), rgba(59, 130, 246, 0.08)),
+        var(--bg-main);
+}
+
+.auth-intro {
+    max-width: 440px;
+}
+
+.auth-logo {
+    margin-bottom: 24px;
+}
+
+.auth-kicker {
+    color: var(--primary-color);
+    font-size: 14px;
+    font-weight: 700;
+    letter-spacing: 0;
+    margin-bottom: 14px;
+}
+
+.auth-intro h1 {
+    color: var(--text-main);
+    font-size: 44px;
+    line-height: 1.15;
+    margin-bottom: 18px;
+}
+
+.auth-intro p {
+    color: var(--text-secondary);
+    font-size: 16px;
+    line-height: 1.7;
+}
+
+.auth-link-button {
+    display: inline-flex;
+    align-items: center;
+    gap: 8px;
+    margin-top: 28px;
+    padding: 13px 18px;
+    color: var(--primary-color);
+    background: var(--bg-card);
+    border: 1px solid var(--border-muted);
+    border-radius: 8px;
+    text-decoration: none;
+    font-weight: 700;
+    box-shadow: var(--shadow-sm);
+}
+
+.auth-forms {
+    display: grid;
+    grid-template-columns: minmax(320px, 480px);
+    gap: 20px;
+}
+
+.auth-form {
+    display: flex;
+    flex-direction: column;
+    gap: 16px;
+    padding: 28px;
+    background-color: var(--bg-card);
+    border: 1px solid var(--border-color);
+    border-radius: 8px;
+    box-shadow: var(--shadow-md);
+}
+
+.auth-login-card {
+    min-width: 0;
+}
+
+.auth-form-header h2 {
+    font-size: 24px;
+    margin-bottom: 8px;
+}
+
+.auth-form-header p {
+    color: var(--text-secondary);
+    font-size: 14px;
+    line-height: 1.5;
+}
+
+.auth-form label {
+    display: flex;
+    flex-direction: column;
+    gap: 8px;
+    color: var(--text-main);
+    font-size: 14px;
+    font-weight: 600;
+}
+
+.auth-form input {
+    width: 100%;
+    padding: 13px 14px;
+    border: 1px solid var(--border-muted);
+    border-radius: 8px;
+    background-color: var(--bg-input);
+    color: var(--text-main);
+    font: inherit;
+    outline: none;
+}
+
+.auth-form input:focus {
+    border-color: var(--primary-color);
+    box-shadow: 0 0 0 2px rgba(16, 185, 129, 0.12);
+}
+
+.auth-secondary-actions {
+    display: flex;
+    justify-content: flex-end;
+    gap: 16px;
+}
+
+.auth-text-button {
+    border: none;
+    padding: 0;
+    background: transparent;
+    color: var(--primary-color);
+    cursor: pointer;
+    font: inherit;
+    font-size: 14px;
+    font-weight: 700;
+    text-decoration: none;
+}
+
+.auth-text-button:hover {
+    text-decoration: underline;
+}
+
+.auth-message {
+    min-height: 20px;
+    color: var(--text-secondary);
+    font-size: 13px;
+    line-height: 1.5;
+}
+
+.auth-message.is-error {
+    color: #dc2626;
+}
+
+.auth-message.is-success {
+    color: var(--primary-color);
+}
+
+.auth-submit {
+    justify-content: center;
+    margin-top: 8px;
+}
+
+.auth-modal {
+    position: fixed;
+    inset: 0;
+    z-index: 100;
+    display: none;
+    align-items: center;
+    justify-content: center;
+    padding: 24px;
+}
+
+.auth-modal.is-open {
+    display: flex;
+}
+
+.auth-modal-backdrop {
+    position: absolute;
+    inset: 0;
+    background: rgba(17, 24, 39, 0.48);
+}
+
+.auth-modal-panel {
+    position: relative;
+    z-index: 1;
+    width: min(100%, 480px);
+}
+
+.auth-modal-close {
+    position: absolute;
+    top: 14px;
+    right: 14px;
+    z-index: 2;
+    width: 36px;
+    height: 36px;
+    border: 1px solid var(--border-muted);
+    border-radius: 8px;
+    background: var(--bg-card);
+    color: var(--text-secondary);
+    cursor: pointer;
+}
+
+.auth-modal-form {
+    display: none;
+}
+
+.auth-modal-form.is-active {
+    display: flex;
+}
+
+@media (max-width: 960px) {
+    .auth-page {
+        grid-template-columns: 1fr;
+        padding: 40px 24px;
+    }
+
+    .auth-intro {
+        max-width: 100%;
+    }
+}
+
+@media (max-width: 680px) {
+    .auth-intro h1 {
+        font-size: 34px;
+    }
+
+    .auth-forms {
+        grid-template-columns: 1fr;
+    }
+}
        ```
        </details>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 console.css</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/styles/console.css frontend/demo/styles/console.css
new file mode 100644
index 0000000..5e253cf
--- /dev/null
+++ frontend/demo/styles/console.css
@@ -0,0 +1,275 @@
+/* Additional Styles for Console Page */
+.text-center { text-align: center; }
+.mt-4 { margin-top: 16px; }
+
+/* Timer */
+.timer-container {
+    display: flex;
+    justify-content: center;
+    margin-bottom: 40px;
+    margin-top: 16px;
+}
+
+.timer-circle {
+    position: relative;
+    width: 340px;
+    height: 340px;
+    display: flex;
+    align-items: center;
+    justify-content: center;
+    background: transparent;
+}
+
+.progress-ring {
+    position: absolute;
+    top: 0;
+    left: 0;
+    transform: rotate(-90deg); /* Start at 12 o'clock */
+}
+
+/* Base ring with soft shadow to mimic physical device slightly */
+.progress-ring__bg {
+    filter: drop-shadow(0 4px 6px rgba(0,0,0,0.02));
+}
+
+.progress-ring__circle {
+    transition: stroke-dashoffset 1s linear;
+}
+
+.timer-text {
+    position: relative;
+    z-index: 10;
+    text-align: center;
+    display: flex;
+    flex-direction: column;
+    align-items: center;
+}
+
+.timer-text h1 {
+    font-size: 80px;
+    font-weight: 700;
+    color: var(--text-main);
+    letter-spacing: -2px;
+    margin-bottom: 4px;
+}
+
+.timer-text p {
+    color: var(--text-secondary);
+    font-size: 16px;
+    font-weight: 500;
+}
+
+/* Controls */
+.timer-controls {
+    display: flex;
+    justify-content: center;
+    align-items: center;
+    gap: 24px;
+    margin-bottom: 56px;
+}
+
+.btn-icon {
+    width: 56px;
+    height: 56px;
+    border-radius: 50%;
+    border: none;
+    display: flex;
+    align-items: center;
+    justify-content: center;
+    font-size: 20px;
+    cursor: pointer;
+    transition: all 0.2s ease;
+    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
+}
+
+.btn-icon:hover {
+    transform: scale(1.05);
+}
+
+.btn-icon:active {
+    transform: scale(0.95);
+}
+
+.bg-white { background-color: var(--bg-card); color: var(--text-main); }
+.outline-muted { border: 1px solid var(--border-muted); box-shadow: none; }
+.outline-muted:hover { border-color: var(--text-secondary); box-shadow: var(--shadow-md); }
+
+.bg-blue { background-color: #2563eb; color: white; }
+.bg-blue:hover { background-color: #1d4ed8; box-shadow: 0 4px 12px rgba(37, 99, 235, 0.3); }
+
+.btn-large {
+    padding: 18px 48px;
+    font-size: 18px;
+    border-radius: 40px; /* Pill shape */
+}
+
+/* Settings Cards Area */
+.settings-cards {
+    max-width: 750px;
+    margin: 0 auto;
+    display: flex;
+    flex-direction: column;
+    gap: 16px;
+}
+
+.setting-card {
+    padding: 24px 28px;
+}
+
+.device-status-grid {
+    display: grid;
+    grid-template-columns: repeat(2, minmax(0, 1fr));
+    gap: 16px;
+}
+
+.device-status-card {
+    height: 100%;
+}
+
+.setting-layout {
+    display: flex;
+    align-items: center; /* 改為置中對齊看起來更現代 */
+    gap: 12px; /* 縮小間隙，給文字更多空間 */
+}
+
+.setting-icon {
+    width: 28px;
+    height: 28px;
+    display: flex;
+    align-items: center;
+    justify-content: center;
+    font-size: 24px;
+    margin-top: 2px;
+}
+
+.setting-content {
+    flex: 1;
+}
+
+.setting-status {
+    flex-shrink: 0;
+}
+
+.device-status-name {
+    font-size: 17px; /* 稍微縮小 1px 以適應長名稱 */
+    font-weight: 600;
+    color: var(--text-main);
+    margin-bottom: 2px;
+    white-space: nowrap; /* 強制不折行 */
+    overflow: hidden;
+    text-overflow: ellipsis; /* 如果真的太長則顯示省略號 */
+}
+
+.device-status-meta {
+    color: var(--text-secondary);
+    font-size: 13px;
+    line-height: 1.4;
+}
+
+.w-full {
+    width: 100%;
+}
+
+.setting-label {
+    font-size: 14px;
+    color: var(--text-secondary);
+    font-weight: 500;
+    margin-bottom: 12px;
+}
+
+.form-select {
+    width: 100%;
+    padding: 12px 16px;
+    border: 1px solid var(--border-muted);
+    border-radius: 8px;
+    background-color: var(--bg-main);
+    color: var(--text-main);
+    font-family: inherit;
+    font-size: 15px;
+    font-weight: 500;
+    appearance: none;
+    outline: none;
+    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' viewBox='0 0 24 24' stroke='%236b7280'%3E%3Cpath stroke-linecap='round' stroke-linejoin='round' stroke-width='2' d='M19 9l-7 7-7-7'%3E%3C/path%3E%3C/svg%3E");
+    background-repeat: no-repeat;
+    background-position: right 14px center;
+    background-size: 18px;
+    transition: all 0.2s ease;
+}
+
+.form-select:focus {
+    border-color: var(--primary-color);
+    box-shadow: 0 0 0 2px rgba(16, 185, 129, 0.1);
+}
+
+.badge {
+    display: inline-block;
+    padding: 6px 14px;
+    border-radius: 16px;
+    font-size: 13px;
+    font-weight: 600;
+}
+
+.badge-green {
+    background-color: var(--primary-color);
+    color: white;
+}
+
+.badge-gray {
+    background-color: var(--border-muted);
+    color: var(--text-secondary);
+}
+
+/* specific tweaks for AI card */
+.progress-row {
+    display: flex;
+    justify-content: space-between;
+    align-items: center;
+    margin-bottom: 12px;
+}
+.pl-label { font-size: 15px; font-weight: 600; }
+.text-sm { font-size: 15px; }
+.text-xs { font-size: 13px; }
+.mt-2 { margin-top: 12px; }
+.inline-dot { display: inline-block; margin-right: 6px; vertical-align: middle; }
+.font-bold { font-weight: 700; }
+
+/* Stats Row Card */
+.p-0 { padding: 0 !important; }
+.stats-row {
+    display: flex;
+    justify-content: space-between;
+    padding: 24px;
+}
+
+.stat-col {
+    flex: 1;
+    text-align: center;
+    border-right: 1px solid var(--border-color);
+}
+
+.stat-col:last-child {
+    border-right: none;
+}
+
+.stat-col h4 {
+    font-size: 28px;
+    font-weight: 700;
+    color: var(--text-main);
+    margin-bottom: 6px;
+}
+
+.stat-col p {
+    font-size: 14px;
+    color: var(--text-secondary);
+    font-weight: 500;
+}
+
+@media (max-width: 768px) {
+    .device-status-grid {
+        grid-template-columns: 1fr;
+    }
+
+    .device-status-card .setting-layout {
+        align-items: flex-start;
+    }
+}
        ```
        </details>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 devices.css</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/styles/devices.css frontend/demo/styles/devices.css
new file mode 100644
index 0000000..08006f4
--- /dev/null
+++ frontend/demo/styles/devices.css
@@ -0,0 +1,192 @@
+/* Device Stat Cards */
+.device-stats {
+    display: grid;
+    grid-template-columns: repeat(3, 1fr);
+    gap: 24px;
+    margin-bottom: 40px;
+}
+.device-stat-card {
+    display: flex;
+    justify-content: space-between;
+    align-items: center;
+    padding: 24px;
+}
+.stat-info p {
+    font-size: 14px;
+    color: var(--text-secondary);
+    margin-bottom: 8px;
+    font-weight: 500;
+}
+.stat-info h3 {
+    font-size: 32px;
+    font-weight: 700;
+    color: var(--text-main);
+}
+.stat-icon {
+    width: 48px;
+    height: 48px;
+    border-radius: 12px;
+    display: flex;
+    align-items: center;
+    justify-content: center;
+    font-size: 20px;
+}
+.icon-green-bg { background-color: var(--primary-light); color: var(--primary-color); }
+.icon-blue-bg { background-color: rgba(59, 130, 246, 0.1); color: var(--blue-color); }
+.icon-gray-bg { background-color: var(--border-color); color: var(--text-secondary); }
+.text-blue { color: var(--blue-color) !important; }
+
+/* Sections */
+.section-title {
+    margin-bottom: 20px;
+}
+.section-title h3 {
+    font-size: 20px;
+    font-weight: 600;
+    margin-bottom: 4px;
+    color: var(--text-main);
+}
+.section-title p {
+    font-size: 13px;
+    color: var(--text-secondary);
+}
+.search-status-badge {
+    display: inline-flex;
+    margin-top: 12px;
+}
+.mt-8 { margin-top: 40px; }
+
+/* Devices Grid */
+.devices-grid {
+    display: grid;
+    grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
+    gap: 24px;
+}
+
+.device-card {
+    background: var(--bg-card);
+    border-radius: 12px;
+    padding: 24px;
+    border: 2px solid transparent; 
+    box-shadow: 0 1px 3px rgba(0,0,0,0.05);
+    transition: all 0.2s ease;
+}
+
+.device-card:hover {
+    box-shadow: 0 6px 12px rgba(0,0,0,0.05);
+    transform: translateY(-2px);
+}
+
+.card-blue { border-color: rgba(59, 130, 246, 0.2); }
+.card-green { border-color: var(--primary-light); }
+
+.device-header {
+    margin-bottom: 20px;
+    border-bottom: 1px solid var(--border-color);
+    padding-bottom: 16px;
+}
+.device-header h4 {
+    font-size: 16px;
+    font-weight: 600;
+    margin-bottom: 6px;
+    color: var(--text-main);
+    display: flex;
+    align-items: center;
+    justify-content: space-between;
+}
+.device-header p {
+    font-size: 13px;
+    color: var(--text-secondary);
+}
+
+.btn-edit {
+    background: none;
+    border: none;
+    color: #9ca3af;
+    cursor: pointer;
+    font-size: 14px;
+    padding: 4px;
+    transition: color 0.2s;
+}
+.btn-edit:hover { color: #4b5563; }
+
+.device-body {
+    display: flex;
+    flex-direction: column;
+    gap: 16px;
+    margin-bottom: 20px; 
+}
+.device-row {
+    display: flex;
+    justify-content: space-between;
+    align-items: center;
+    font-size: 14px;
+}
+.device-row .label { color: var(--text-secondary); }
+.device-row .value { font-family: monospace; font-weight: 600; color: var(--text-main); }
+.device-card .badge {
+    display: flex;
+    align-items: center;
+    gap: 8px;
+    padding: 6px 12px;
+    border-radius: 16px;
+    font-weight: 600;
+    font-size: 12px;
+}
+.bg-blue { background-color: var(--blue-color); color: white; }
+.bg-green { background-color: var(--primary-color); color: white; }
+.bg-gray { background-color: var(--text-secondary); color: white; }
+
+.btn-pair {
+    border: none;
+    border-radius: 8px;
+    padding: 12px;
+    font-weight: 600;
+    font-size: 14px;
+    cursor: pointer;
+    color: white;
+    transition: all 0.2s ease;
+}
+.btn-pair:hover { background-color: #2563eb; }
+.btn-pair:disabled {
+    cursor: not-allowed;
+    opacity: 0.7;
+}
+.w-full { width: 100%; }
+
+/* 📱 Responsive Adjustments */
+@media (max-width: 1024px) {
+    .device-stats {
+        grid-template-columns: repeat(2, 1fr);
+        gap: 16px;
+    }
+}
+
+@media (max-width: 768px) {
+    .device-stats {
+        grid-template-columns: 1fr;
+    }
+    
+    .devices-grid {
+        grid-template-columns: 1fr;
+    }
+
+    .device-stat-card {
+        padding: 16px;
+    }
+
+    .stat-info h3 {
+        font-size: 24px;
+    }
+
+    .section-title h3 {
+        font-size: 18px;
+    }
+}
+
+/* 🖥️ Large Display Optimization */
+@media (min-width: 1600px) {
+    .devices-grid {
+        grid-template-columns: repeat(4, 1fr);
+    }
+}
        ```
        </details>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 history.css</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/styles/history.css frontend/demo/styles/history.css
new file mode 100644
index 0000000..cc616bb
--- /dev/null
+++ frontend/demo/styles/history.css
@@ -0,0 +1,126 @@
+/* History Stats */
+.history-stats {
+    display: grid;
+    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
+    gap: 16px;
+    margin-bottom: 24px;
+}
+.stat-card-simple {
+    padding: 24px 28px;
+}
+.stat-card-simple p {
+    font-size: 14px;
+    color: var(--text-secondary);
+    margin-bottom: 8px;
+    font-weight: 500;
+}
+.stat-card-simple h3 {
+    font-size: 28px;
+    font-weight: 700;
+    color: var(--text-main);
+}
+.text-green { color: var(--primary-color) !important; }
+
+/* General spacing & flex */
+.mb-24 { margin-bottom: 24px; }
+.mt-3 { margin-top: 12px; }
+.pb-4 { padding-bottom: 16px; }
+
+.card-header-flex {
+    display: flex;
+    justify-content: space-between;
+    align-items: flex-start;
+    margin-bottom: 24px;
+}
+.card-header-flex h3 {
+    font-size: 16px;
+    font-weight: 600;
+    margin-bottom: 4px;
+    color: var(--text-main);
+}
+.card-header-flex p {
+    font-size: 13px;
+    color: var(--text-secondary);
+}
+.text-gray { color: #9ca3af; font-size: 18px; }
+
+/* Heatmap */
+.heatmap-container {
+    display: flex;
+    justify-content: center; /* 讓格子群組置中 */
+    gap: 5px;
+    overflow-x: auto;
+    padding: 0 10px 8px 10px; /* 增加左右邊距緩衝 */
+}
+.heatmap-col {
+    display: flex;
+    flex-direction: column;
+    gap: 5px;
+}
+.heatmap-cell {
+    width: 14px;
+    height: 14px;
+    border-radius: 4px;
+    background-color: var(--border-color); /* 淺灰色背景 */
+    cursor: pointer;
+    transition: transform 0.1s;
+}
+.heatmap-cell:hover {
+    transform: scale(1.3);
+    box-shadow: 0 0 6px rgba(0,0,0,0.2);
+    z-index: 10;
+}
+
+.heatmap-legend {
+    display: flex;
+    align-items: center;
+    gap: 8px;
+    font-size: 12px;
+    color: var(--text-secondary);
+}
+.legend-color {
+    width: 14px;
+    height: 14px;
+    border-radius: 50%;
+}
+
+/* Charts */
+.chart-wrapper {
+    width: 100%;
+    height: 320px;
+    position: relative;
+}
+.radar-wrapper {
+    height: 380px; 
+    display: flex;
+    justify-content: center;
+}
+
+/* History range toggle */
+.history-range-toggle {
+    display: flex;
+    gap: 12px;
+    justify-content: flex-start;
+    align-items: center;
+}
+
+.range-btn {
+    padding: 10px 18px;
+    border-radius: 999px;
+    border: 1px solid var(--border-muted);
+    background-color: var(--bg-card);
+    color: var(--text-main);
+    font-weight: 700;
+    cursor: pointer;
+    transition: all 0.15s ease;
+}
+
+.range-btn:hover {
+    border-color: var(--primary-color);
+}
+
+.range-btn.active {
+    background-color: var(--primary-color);
+    color: #fff;
+    border-color: var(--primary-color);
+}
        ```
        </details>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 index.css</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/styles/index.css frontend/demo/styles/index.css
new file mode 100644
index 0000000..b3b1cda
--- /dev/null
+++ frontend/demo/styles/index.css
@@ -0,0 +1,371 @@
+:root {
+    /* 主要品牌色 */
+    --primary-color: #10b981; /* 原 #059669，稍微調亮一點提升活力感 */
+    --primary-light: rgba(16, 185, 129, 0.1);
+    --primary-active: rgba(16, 185, 129, 0.15);
+    
+    /* 淺色模式變數 */
+    --bg-main: #f9fafb;
+    --bg-sidebar: #ffffff;
+    --bg-card: #ffffff;
+    --bg-input: #f9fafb;
+    --text-main: #1f2937;
+    --text-secondary: #6b7280;
+    --border-color: #f3f4f6;
+    --border-muted: #e5e7eb;
+    --shadow-sm: 0 1px 3px rgba(0,0,0,0.05);
+    --shadow-md: 0 4px 6px rgba(0,0,0,0.05);
+    
+    --blue-color: #3b82f6;
+    --font-family: 'Inter', sans-serif;
+}
+
+/* 深色模式變數覆寫 */
+.dark-theme {
+    --bg-main: #0f172a; /* Slate 900 */
+    --bg-sidebar: #1e293b; /* Slate 800 */
+    --bg-card: #1e293b;
+    --bg-input: #334155; /* Slate 700 */
+    --text-main: #f1f5f9; /* Slate 100 */
+    --text-secondary: #94a3b8; /* Slate 400 */
+    --border-color: #334155;
+    --border-muted: #475569;
+    --shadow-sm: 0 1px 3px rgba(0,0,0,0.3);
+    --shadow-md: 0 4px 6px rgba(0,0,0,0.4);
+    
+    --primary-active: rgba(16, 185, 129, 0.2);
+}
+
+* {
+    margin: 0;
+    padding: 0;
+    box-sizing: border-box;
+}
+
+body {
+    font-family: var(--font-family);
+    background-color: var(--bg-main);
+    color: var(--text-main);
+    -webkit-font-smoothing: antialiased;
+}
+
+.app-wrapper {
+    display: flex;
+    min-height: 100vh;
+}
+
+/* Sidebar */
+.sidebar {
+    width: 260px;
+    height: 100vh; /* 固定高度為視窗高度 */
+    position: fixed; /* 凍結位準 */
+    top: 0;
+    left: 0;
+    background-color: var(--bg-sidebar);
+    border-right: 1px solid var(--border-color);
+    display: flex;
+    flex-direction: column;
+    padding: 24px 0;
+    z-index: 1000; /* 確保在最上層 */
+    overflow-y: auto; /* 若選單太長可自行捲動 */
+}
+
+.sidebar-header {
+    display: flex;
+    align-items: center;
+    padding: 0 24px 32px;
+    gap: 12px;
+}
+
+.logo-icon {
+    width: 36px;
+    height: 36px;
+    background-color: var(--primary-color);
+    color: white;
+    border-radius: 8px;
+    display: flex;
+    align-items: center;
+    justify-content: center;
+    font-size: 18px;
+}
+
+.logo-text h1 {
+    font-size: 16px;
+    font-weight: 600;
+}
+
+.logo-text p {
+    font-size: 12px;
+    color: var(--text-secondary);
+}
+
+.user-profile-link {
+    text-decoration: none;
+    color: inherit;
+    display: block;
+    transition: background-color 0.2s ease;
+    border-radius: 12px;
+}
+
+.user-profile-link:hover .user-profile {
+    background-color: rgba(16, 185, 129, 0.05);
+}
+
+.user-profile {
+    display: flex;
+    align-items: center;
+    padding: 0 24px 32px;
+    gap: 16px;
+}
+
+.avatar {
+    width: 48px;
+    height: 48px;
+    border-radius: 50%;
+    object-fit: cover;
+}
+.avatar-placeholder {
+    display: grid;
+    place-items: center;
+    background: var(--bg-input);
+    color: var(--text-secondary);
+    font-size: 20px;
+}
+
+.user-info p.user-name {
+    font-weight: 600;
+    font-size: 15px;
+}
+
+.user-info p.user-status {
+    font-size: 12px;
+    color: var(--primary-color);
+    display: flex;
+    align-items: center;
+    gap: 4px;
+    margin-top: 4px;
+}
+
+.status-dot {
+    width: 8px;
+    height: 8px;
+    background-color: var(--primary-color);
+    border-radius: 50%;
+    display: inline-block;
+}
+
+.sidebar-nav {
+    flex: 1;
+    display: flex;
+    flex-direction: column;
+    gap: 4px;
+    padding: 0 12px;
+}
+
+.nav-item {
+    display: flex;
+    align-items: center;
+    padding: 12px 16px;
+    text-decoration: none;
+    color: var(--text-main);
+    border-radius: 8px;
+    gap: 12px;
+    transition: all 0.2s ease;
+    font-weight: 500;
+}
+
+.nav-item:hover {
+    background-color: var(--border-color);
+}
+
+.nav-item.active {
+    background-color: var(--primary-active);
+    color: var(--primary-color);
+}
+
+.sidebar-footer {
+    padding: 24px;
+    font-size: 12px;
+    color: var(--text-secondary);
+    border-top: 1px solid var(--border-color);
+    margin-top: auto;
+}
+
+/* Main Content */
+.main-content {
+    flex: 1;
+    margin-left: 260px; /* 推開與固定側邊欄相等的寬度 */
+    padding: 40px 48px;
+    position: relative;
+    max-width: 1200px;
+    /* margin: 0 auto;  移除置中，因為我們已經用了 fixed sidebar */
+}
+
+.page-header {
+    margin-bottom: 32px;
+}
+
+.page-header h2 {
+    font-size: 24px;
+    font-weight: 700;
+    margin-bottom: 8px;
+}
+
+.page-header p {
+    color: var(--text-secondary);
+    font-size: 15px;
+}
+
+.stat-cards {
+    display: grid;
+    grid-template-columns: repeat(3, 1fr);
+    gap: 24px;
+    margin-bottom: 24px;
+}
+
+.card {
+    background-color: var(--bg-card);
+    border: 1px solid var(--border-color);
+    border-radius: 12px;
+    padding: 24px;
+    box-shadow: var(--shadow-sm);
+    transition: transform 0.2s ease, box-shadow 0.2s ease;
+}
+
+.card:hover {
+    transform: translateY(-2px);
+    box-shadow: var(--shadow-md);
+}
+
+.card-header {
+    display: flex;
+    justify-content: space-between;
+    align-items: center;
+    margin-bottom: 16px;
+}
+
+.card-header h3 {
+    font-size: 14px;
+    font-weight: 500;
+    color: var(--text-secondary);
+}
+
+.card-value {
+    font-size: 32px;
+    font-weight: 700;
+    margin-bottom: 16px;
+}
+
+.card-footer {
+    font-size: 13px;
+    font-weight: 500;
+}
+
+.text-green { color: var(--primary-color); }
+.text-blue { color: var(--blue-color); }
+.text-gray { color: var(--text-secondary); }
+.icon-green { color: var(--primary-color); font-size: 18px; }
+.icon-blue { color: var(--blue-color); font-size: 18px; }
+
+.dot-indicator {
+    width: 12px;
+    height: 12px;
+    border-radius: 50%;
+}
+.dot-indicator.green { background-color: var(--primary-color); }
+
+.progress-bar-container {
+    height: 6px;
+    background-color: var(--border-color);
+    border-radius: 3px;
+    margin-bottom: 12px;
+    overflow: hidden;
+}
+
+.progress-bar {
+    height: 100%;
+    background-color: var(--text-main);
+    border-radius: 3px;
+}
+
+/* Chart */
+.chart-section {
+    padding: 24px;
+    margin-bottom: 40px;
+}
+
+.chart-header {
+    margin-bottom: 24px;
+}
+
+.chart-header h3 {
+    font-size: 16px;
+    font-weight: 600;
+    margin-bottom: 4px;
+}
+
+.chart-header p {
+    font-size: 13px;
+    color: var(--text-secondary);
+}
+
+.chart-container {
+    height: 300px;
+    width: 100%;
+}
+
+/* Action Button */
+.action-container {
+    display: flex;
+    justify-content: center;
+}
+
+.btn-primary {
+    background-color: var(--primary-color);
+    color: white;
+    border: none;
+    border-radius: 8px;
+    padding: 14px 28px;
+    font-size: 16px;
+    font-weight: 600;
+    cursor: pointer;
+    display: flex;
+    align-items: center;
+    gap: 8px;
+    transition: all 0.2s ease;
+    box-shadow: 0 4px 6px rgba(5, 150, 105, 0.2);
+}
+
+.btn-primary:hover {
+    background-color: #047857;
+    transform: translateY(-2px);
+    box-shadow: 0 6px 8px rgba(5, 150, 105, 0.3);
+}
+
+.btn-primary:active {
+    transform: translateY(0);
+}
+
+/* Floating Help Button */
+.btn-floating-help {
+    position: fixed;
+    bottom: 32px;
+    right: 32px;
+    width: 40px;
+    height: 40px;
+    border-radius: 50%;
+    background-color: var(--bg-card);
+    border: 1px solid var(--border-muted);
+    display: flex;
+    align-items: center;
+    justify-content: center;
+    cursor: pointer;
+    color: var(--text-secondary);
+    box-shadow: var(--shadow-sm);
+    transition: all 0.2s ease;
+}
+
+.btn-floating-help:hover {
+    color: var(--text-main);
+    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
+}
        ```
        </details>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 report.css</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/styles/report.css frontend/demo/styles/report.css
new file mode 100644
index 0000000..f1d62b1
--- /dev/null
+++ frontend/demo/styles/report.css
@@ -0,0 +1,207 @@
+/* Basic Layout Modifiers */
+.flex-between {
+    display: flex;
+    justify-content: space-between;
+    align-items: center;
+}
+.mb-24 { margin-bottom: 24px; }
+.mb-16 { margin-bottom: 16px; }
+.mb-8 { margin-bottom: 8px; }
+.mt-16 { margin-top: 16px; }
+.mt-4 { margin-top: 4px; }
+.p-24 { padding: 24px; }
+.p-32 { padding: 32px; }
+
+.card-title {
+    font-size: 18px;
+    font-weight: 600;
+    color: var(--text-main);
+    display: flex;
+    align-items: center;
+    gap: 8px;
+}
+
+/* Custom Colors */
+.text-purple { color: #a855f7 !important; }
+.text-orange { color: #ea580c !important; }
+.text-gray { color: #6b7280; }
+.text-green { color: #10b981; }
+.text-blue { color: #3b82f6; }
+.font-bold { font-weight: 700; }
+.text-sm { font-size: 14px; }
+.text-xs { font-size: 13px; }
+.text-2xl { font-size: 28px; }
+
+/* Hero */
+.report-hero {
+    background-color: var(--primary-light); 
+    border: 1px solid var(--border-color);
+    display: flex;
+    flex-direction: column;
+    align-items: center;
+    justify-content: center;
+    padding: 48px;
+    text-align: center;
+    border-radius: 12px;
+}
+.score-circle {
+    width: 140px;
+    height: 140px;
+    background-color: #a855f7;
+    color: white;
+    border-radius: 50%;
+    display: flex;
+    flex-direction: column;
+    align-items: center;
+    justify-content: center;
+    font-size: 52px;
+    font-weight: 700;
+    margin-bottom: 24px;
+    box-shadow: 0 8px 16px rgba(168, 85, 247, 0.3);
+}
+.score-unit {
+    font-size: 14px;
+    font-weight: 500;
+    margin-top: 4px;
+}
+.report-hero h3 { font-size: 24px; margin-bottom: 8px; color: var(--text-main); }
+.report-hero p { color: var(--text-secondary); font-size: 15px; }
+
+/* 4 Stats Grid */
+.report-stats-grid {
+    display: grid;
+    grid-template-columns: repeat(4, 1fr);
+    gap: 16px;
+}
+
+/* Radar & Bars */
+.radar-bar-container {
+    display: flex;
+    flex-direction: column;
+    gap: 16px;
+}
+.radar-section { 
+    height: 380px; 
+    display: flex; 
+    justify-content: center; 
+}
+.bars-section { 
+    display: flex; 
+    flex-direction: column; 
+    gap: 16px; 
+    padding: 0 24px;
+}
+
+.report-bar-row { margin-bottom: 8px; }
+.bar-labels {
+    display: flex;
+    justify-content: space-between;
+    margin-bottom: 8px;
+    font-size: 14px;
+    font-weight: 600;
+}
+.report-bar-bg {
+    width: 100%;
+    height: 8px;
+    background-color: var(--border-color);
+    border-radius: 4px;
+    overflow: hidden;
+}
+.report-bar-fill {
+    height: 100%;
+    background-color: var(--text-main); 
+    border-radius: 4px;
+}
+
+/* Chart Wrappers */
+.chart-wrapper {
+    width: 100%;
+    height: 300px;
+}
+
+/* Alert boxes */
+.alert-box {
+    padding: 16px 24px;
+    border-radius: 8px;
+    font-size: 14px;
+    font-weight: 500;
+    display: flex;
+    align-items: center;
+    gap: 12px;
+}
+.alert-blue { background-color: rgba(59, 130, 246, 0.1); color: #3b82f6; border: 1px solid rgba(59, 130, 246, 0.2); }
+.alert-orange { background-color: rgba(234, 88, 12, 0.1); color: #ea580c; border: 1px solid rgba(234, 88, 12, 0.2); }
+
+/* Suggestions Grid */
+.suggestions-grid {
+    display: grid;
+    grid-template-columns: repeat(2, 1fr);
+    gap: 16px;
+}
+.suggestion-card {
+    display: flex;
+    align-items: flex-start;
+    gap: 20px;
+    padding: 24px;
+}
+.sugg-icon {
+    width: 48px; 
+    height: 48px; 
+    border-radius: 12px; 
+    display: flex; 
+    align-items: center; 
+    justify-content: center; 
+    font-size: 24px; 
+    flex-shrink: 0;
+}
+.icon-orange { background: rgba(234, 88, 12, 0.1); color: #ea580c; }
+.icon-blue { background: rgba(59, 130, 246, 0.1); color: #3b82f6; }
+.icon-green { background: rgba(16, 185, 129, 0.1); color: #10b981; }
+.icon-purple { background: rgba(168, 85, 247, 0.1); color: #a855f7; }
+
+.suggestion-card h4 { 
+    font-size: 16px; 
+    font-weight: 600; 
+    margin-bottom: 8px; 
+    display: flex; 
+    align-items: center; 
+    gap: 12px; 
+    color: var(--text-main);
+}
+.suggestion-card p { 
+    font-size: 14px; 
+    color: #6b7280; 
+    line-height: 1.5; 
+}
+.badge-red { 
+    background: #fef2f2; 
+    color: #ef4444; 
+    border: 1px solid #fecaca; 
+    padding: 2px 8px; 
+    border-radius: 12px; 
+    font-size: 11px; 
+}
+
+/* Summary */
+.report-summary {
+    padding-top: 32px;
+}
+.border-top-divider {
+    border-top: 1px solid var(--border-color);
+    padding-top: 32px;
+    margin-top: 16px;
+    padding-bottom: 16px;
+}
+.summary-grid {
+    display: flex;
+}
+.summary-item {
+    flex: 1;
+    text-align: center;
+}
+.center-border {
+    border-left: 1px solid var(--border-color);
+    border-right: 1px solid var(--border-color);
+}
+.summary-item h2 { font-size: 48px; font-weight: 700; margin-bottom: 8px; }
+.summary-item p { color: #6b7280; font-size: 15px; font-weight: 500; }
        ```
        </details>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 settings.css</summary>

        ```diff
commit 0d7be55b1d2711fc4e5b314c74519cea98286d4b
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:22:47 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git frontend/demo/styles/settings.css frontend/demo/styles/settings.css
new file mode 100644
index 0000000..598cfa8
--- /dev/null
+++ frontend/demo/styles/settings.css
@@ -0,0 +1,202 @@
+/* Utility margins & padding */
+.mb-24 { margin-bottom: 24px; }
+.mb-32 { margin-bottom: 32px; }
+.mb-16 { margin-bottom: 16px; }
+.mt-24 { margin-top: 24px; }
+.mt-16 { margin-top: 16px; }
+.mt-8 { margin-top: 8px; }
+.pt-16 { padding-top: 16px; }
+.pt-24 { padding-top: 24px; }
+
+/* Settings Card Component */
+.settings-card {
+    padding: 32px;
+}
+.settings-card-title {
+    font-size: 18px;
+    font-weight: 600;
+    color: var(--text-main);
+    display: flex;
+    align-items: center;
+    border-bottom: 1px solid var(--border-color);
+    padding-bottom: 24px;
+    margin-bottom: 24px;
+}
+
+/* Profile specific */
+.settings-profile-row {
+    display: flex;
+    align-items: center;
+    gap: 24px;
+    margin-bottom: 32px;
+}
+.settings-avatar {
+    width: 80px;
+    height: 80px;
+    border-radius: 50%;
+    object-fit: cover;
+    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
+}
+.settings-avatar-placeholder {
+    display: grid;
+    place-items: center;
+    background: var(--bg-input);
+    color: var(--text-secondary);
+    font-size: 28px;
+}
+.settings-hint {
+    font-size: 13px;
+    color: var(--text-secondary);
+    margin-top: 12px;
+}
+.settings-btn-outline {
+    background: transparent;
+    border: 1px solid var(--border-muted);
+    padding: 8px 16px;
+    border-radius: 6px;
+    font-size: 14px;
+    font-weight: 500;
+    cursor: pointer;
+    transition: all 0.2s;
+    color: var(--text-main);
+}
+.settings-btn-outline:hover {
+    background: var(--bg-input);
+    border-color: var(--text-secondary);
+}
+
+/* Forms */
+.settings-form-row {
+    display: flex;
+    gap: 24px;
+    margin-bottom: 24px;
+}
+.flex-1 { flex: 1; }
+
+.form-group {
+    display: flex;
+    flex-direction: column;
+}
+.form-group label {
+    font-size: 14px;
+    font-weight: 500;
+    color: var(--text-secondary);
+    margin-bottom: 8px;
+}
+.settings-input {
+    width: 100%;
+    padding: 12px 16px;
+    border: 1px solid var(--border-muted);
+    border-radius: 8px;
+    background-color: var(--bg-input);
+    font-family: inherit;
+    font-size: 15px;
+    color: var(--text-main);
+    transition: all 0.2s;
+}
+.settings-input:focus {
+    outline: none;
+    border-color: var(--primary-color);
+    background-color: var(--bg-card);
+    box-shadow: 0 0 0 3px var(--primary-light);
+}
+
+.settings-btn-save {
+    background-color: var(--primary-color);
+    color: white;
+    border: none;
+    padding: 12px 24px;
+    border-radius: 8px;
+    font-weight: 600;
+    font-size: 14px;
+    cursor: pointer;
+    transition: all 0.2s;
+}
+.settings-btn-save:hover {
+    background-color: #0d9488;
+}
+
+/* Toggles & Switch */
+.divider-top {
+    border-top: 1px solid var(--border-color);
+}
+.settings-toggle-row {
+    display: flex;
+    justify-content: space-between;
+    align-items: center;
+}
+.toggle-info h4 {
+    font-size: 15px;
+    font-weight: 600;
+    margin-bottom: 4px;
+    color: var(--text-main);
+}
+.toggle-info p {
+    font-size: 13px;
+    color: var(--text-secondary);
+}
+
+.toggle-switch {
+    position: relative;
+    display: inline-block;
+    width: 44px;
+    height: 24px;
+}
+.toggle-switch input {
+    opacity: 0;
+    width: 0;
+    height: 0;
+}
+.toggle-slider {
+    position: absolute;
+    cursor: pointer;
+    top: 0; left: 0; right: 0; bottom: 0;
+    background-color: var(--border-muted);
+    transition: .3s;
+    border-radius: 24px;
+}
+.toggle-slider:before {
+    position: absolute;
+    content: "";
+    height: 20px;
+    width: 20px;
+    left: 2px;
+    bottom: 2px;
+    background-color: white;
+    transition: .3s;
+    border-radius: 50%;
+    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
+}
+input:checked + .toggle-slider {
+    background-color: var(--primary-color); 
+}
+input:checked + .toggle-slider:before {
+    transform: translateX(20px);
+}
+
+/* Action Buttons (Bottom) */
+.settings-btn-action {
+    display: block;
+    width: 100%;
+    padding: 16px;
+    background: transparent;
+    border: 1px solid var(--border-muted);
+    border-radius: 12px;
+    font-size: 15px;
+    font-weight: 600;
+    color: var(--text-main);
+    text-align: left;
+    cursor: pointer;
+    transition: all 0.2s;
+}
+.settings-btn-action:hover {
+    background-color: var(--bg-input);
+    border-color: var(--text-secondary);
+}
+.action-danger {
+    color: #ef4444;
+}
+.action-danger:hover {
+    background-color: #fef2f2;
+    border-color: #fecaca;
+}
        ```
        </details>
    </details>
</details>

---

## 📅 2026-04-23 09:23:03 +0800
- **訊息**: feat: 同步 frontend/demo 至俞沛辰分支
- **Commit ID**: `acdb707`
<details>
<summary>📂 查看變動目錄結構 (點擊展開內容)</summary>

    <details style='margin-left: 20px; margin-bottom: 5px; border-left: 2px solid #ddd; padding-left: 10px;'>
    <summary>📁 docs/dev_logs/</summary>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 20260423_092226_sync_demo_to_yu_pei_chen.md</summary>

        ```diff
commit acdb7072c1dba6dbfe52b707d528ff990a49537c
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:23:03 2026 +0800

    feat: 同步 frontend/demo 至俞沛辰分支
    
    本次提交來自 Agent:Antigravity

diff --git docs/dev_logs/20260423_092226_sync_demo_to_yu_pei_chen.md docs/dev_logs/20260423_092226_sync_demo_to_yu_pei_chen.md
new file mode 100644
index 0000000..aec0fed
--- /dev/null
+++ docs/dev_logs/20260423_092226_sync_demo_to_yu_pei_chen.md
@@ -0,0 +1,18 @@
+# feat: 同步前端 Demo 靜態頁面至俞沛辰分支
+
+- **時間**: 2026-04-23 09:22:26 (UTC+8)
+
+## 修改原因
+
+應用戶要求，將 `陳芷渝` 分支中開發完善的 `frontend/demo` 完整靜態原型頁面同步至 `俞沛辰` 分支，以便進行後續的功能開發與展示。
+
+## 技術決策
+
+1. 使用 `git checkout 陳芷渝 -- frontend/demo` 指令精確地從源分支複製目錄內容。
+2. 同步內容包含完整的 HTML 結構、CSS 樣式以及 JS 邏輯腳本（Console, Dashboard, Devices, History 等模塊）。
+3. 確保 `俞沛辰` 分支擁有最新的 UI 介面設計與交互邏輯。
+
+## 影響範圍
+
+- `frontend/demo/`: 新增或更新了 24 個相關文件。
+- 本地開發環境：前端 Demo 路徑內容已更新為與 `陳芷渝` 分支一致。
        ```
        </details>
    </details>
</details>

---

## 📅 2026-04-23 09:40:45 +0800
- **訊息**: 修復
- **Commit ID**: `4a3cb7f`
<details>
<summary>📂 查看變動目錄結構 (點擊展開內容)</summary>

    <details style='margin-left: 20px; margin-bottom: 5px; border-left: 2px solid #ddd; padding-left: 10px;'>
    <summary>📁 "\345\211\215\347\253\257\346\236\266\346\247/</summary>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 213.md"</summary>

        ```diff

        ```
        </details>
    </details>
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

## 📅 2026-04-23 09:43:45 +0800
- **訊息**: 修復
- **Commit ID**: `57ecf18`
<details>
<summary>📂 查看變動目錄結構 (點擊展開內容)</summary>

    <details style='margin-left: 20px; margin-bottom: 5px; border-left: 2px solid #ddd; padding-left: 10px;'>
    <summary>📁 ./</summary>
        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>
        <summary>📄 .gitignore</summary>

        ```diff
commit 57ecf183655f8100402834552d7e3c460db32605
Author: pm-td <pm-td@goodatchat.xyz>
Date:   Thu Apr 23 09:43:45 2026 +0800

    修復

diff --git .gitignore .gitignore
index 4d7643e..4eb929d 100644
--- .gitignore
+++ .gitignore
@@ -235,5 +235,6 @@ __marimo__/
 # nodejs
 node_modules/
 frontend/node_modules/
+frontend/dev_commit_tracker.md
 
 
        ```
        </details>
    </details>
</details>

---
