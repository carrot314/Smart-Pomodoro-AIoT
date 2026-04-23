# Smart Pomodoro 前端開發任務文檔

本文件基於 API 規範 (@frontend/docs/Smart Pomodoro API.yaml) 整理，旨在定義 React 前端項目的實作路徑。

---

## 🟢 當前開發進度 (Current Progress)
- [x] **第一階段：基礎設施與認證** (Axios 封裝、Knox Token 驗證、登入/註冊頁面)
- [x] **第二階段：設備管理** (設備清單、PATCH 更新、UDP 廣播控制、WebSocket 配對精靈)
- [x] **第三階段：番茄鐘核心** (WebSocket 狀態同步、AI 視覺事件連動、時長自定義、UI 鎖定機制)
- [x] **第四階段：數據分析基礎** (生涯統計、月度熱力圖、分頁/篩選歷史紀錄清單)
- [x] **第五階段：紀錄詳情編輯** (獨立編輯頁面、時間軸筆記、標籤建議系統)
- [x] **第六階段：專注星系 - 基礎實作** (D3 力導向佈局、沈浸式 HUD、縮放聚焦交互、環形指標)

---

## 🚀 下一階段：專注星系 (Focus Galaxy) - 優化與擴展
本階段目標是精煉探索體驗，並強化數據與實體硬體的連動。

### 1. 空間交互優化 (Spatial Experience)
- [ ] **視覺降噪與閾值**
  - 根據標籤活躍度過濾微弱連線，確保星系結構清晰。
- [ ] **物理引擎微調**
  - 優化力導向參數，防止節點在縮放時劇烈跳動。

### 2. 深度數據挖掘 (Data Inspector)
- [ ] **標籤時長貢獻度**
  - 若 API 支持，在數據面板顯示標籤在總專注時間中的百分比。
- [ ] **近期專注矩陣**
  - 在面板中加入該標籤的微型趨勢圖或最近活動時間軸。

### 3. 硬體星系連動 (Hardware Integration)
- [ ] **硬體星球高亮**
  - 當特定設備（Pomodoro Device）正在運行某個標籤時，星系中對應星球發出脈衝動畫。


---

## 四、 路由規劃更新
- `/login` - 登入
- `/register` - 註冊
- `/` - 儀表板 (Dashboard)
- `/timer` - 計時器
- `/stats` - 數據統計 (熱力圖與歷史)
- `/stats/:id` - 紀錄詳情編輯
- `/galaxy` - **專注星系 (進階標籤分析)** 🆕
- `/devices` - 設備管理
- `/profile` - 個人設定

---

## 五、 安全與架構檢查報告 (Security & Architecture Review)

在完成「專注星系」等核心階段性功能後，已對專案進行了整體的安全檢查，確認以下狀態：

1. **依賴套件安全 (Dependency Audit)**
   - 已執行 `npm audit`，目前沒有發現任何已知漏洞 (0 vulnerabilities)，第三方依賴包處於安全狀態。
2. **機密資料保護 (Secrets & Credentials)**
   - 經全面檢查原始碼，未發現任何硬編碼（Hardcoded）的 API Keys、密碼或其他敏感憑證。前端配置皆透過環境變數管理，符合安全規範。
3. **認證機制 (Authentication Security)**
   - 目前採用 Knox Token 機制，Token 會儲存在瀏覽器的 `localStorage` (透過 Zustand persist)。
   - **潛在風險與建議**：由於 `localStorage` 可能遭受 XSS（跨站指令碼）攻擊，因此專案在渲染用戶輸入時，需保持嚴格的 React 自動跳脫（Escape）機制防範注入。若未來資安要求提高，可考慮將 Token 轉為 `HttpOnly Cookie` 的方式存放。但對於當前階段的 Web 應用來說，此方案屬於常規的權衡做法。
4. **程式碼體質 (Code Quality)**
   - **Linting & TypeScript**：專案目前具有部分 `eslint` 警告（主要集中於 `useEffect` 中呼叫了晚於它宣告的 `async const` 函數，導致「Cannot access variable before it is declared」的提示，以及部分 `any` 型別的使用）。這屬於 Technical Debt（技術債），雖不影響編譯或目前的正常運行（因為 JS 在執行時函數已被初始化），但建議在下一個重構階段（Refactor Phase）將這些 `const foo = async () => {}` 改寫為 `async function foo() {}` 以提升嚴謹度。
5. **網頁標籤修正**
   - 已將專案預設的 `temp-app` 徹底從 `index.html` 的 `<title>`、`package.json` 的專案名稱等處移除，並全面更名為 `Smart Pomodoro`。

目前前端專案的階段性功能皆已開發並交付完成，系統具備穩定性且無明顯資安破口，可進入實際測試或部署階段。
