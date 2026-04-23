# Smart Pomodoro 前端開發任務文檔

本文件基於 API 規範 (@frontend/docs/Smart Pomodoro API.yaml) 整理，旨在定義 React 前端項目的實作路徑。

---

## 🟢 當前開發進度 (Current Progress)
- [x] **第一階段：基礎設施與認證** (Axios 封裝、Knox Token 驗證、登入/註冊頁面)
- [x] **第二階段：設備管理** (設備清單、PATCH 更新、UDP 廣播控制、WebSocket 配對精靈)
- [x] **第三階段：番茄鐘核心** (WebSocket 狀態同步、AI 視覺事件連動、時長自定義、UI 鎖定機制)
- [x] **第四階段：數據分析基礎** (生涯統計、月度熱力圖、分頁/篩選歷史紀錄清單)
- [x] **第五階段：紀錄詳情編輯** (獨立編輯頁面、時間軸筆記、標籤建議系統)

---

## 🚀 下一階段：專注星系 (Focus Galaxy)
本階段目標是實作一個基於無限畫布的探索式標籤分析系統。

### 1. 畫布基礎 (Canvas Foundation)
- [ ] **無限畫布引擎**
  - 支援 `Wheel` 縮放與右側滑動條控制。
  - 實作「右鍵長按 + 移動」的平移 (Pan) 交互。
  - 移除傳統捲動條，確保沈浸式體驗。
- [ ] **力導向佈局 (Force-Directed Layout)**
  - 使用標籤作為節點 (Nodes)，關聯性作為連線 (Links)。
  - 圓圈大小與 `occurrence_count` 成正比。
  - 文字大小根據圓圈半徑與名稱長度動態計算。

### 2. 星系連結 (The Constellations)
- [ ] **動態連線邏輯**
  - 讀取 `top_cooccurrences` 數據繪製連線。
  - 實作「四擋位」連線顏色，根據關聯強度呈現視覺層次。
  - 僅顯示次數在閾值以上的核心關聯，避免視覺過載。

### 3. 空間變換 (Spatial Interaction)
- [ ] **聚焦縮放 (Zoom-to-Focus)**
  - 點擊標籤後，鏡頭平滑過渡至該節點。
  - 標籤佔據主視野後，淡入「內部儀表板」。
- [ ] **標籤透視鏡 (Tag Inspector)**
  - 顯示成功率 (Success Rate) 環形圖。
  - 顯示該標籤在總專注時間中的貢獻度。
  - 懸浮顯示關聯標籤排行與最近 5 筆紀錄。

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
