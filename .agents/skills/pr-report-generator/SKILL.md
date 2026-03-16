---
name: pr-report-generator
description: 當用戶要求「發起 PR」或「總結 PR 報告」時，Agent 需結合「代碼差異」與「歷史日誌」生成高質量的描述文檔。
---

# 分支與 Pull Request (PR) 規範

當用戶要求「發起 PR」或「總結 PR 報告」時，Agent 需結合「代碼差異」與「歷史日誌」生成高質量的描述文檔。

1. **分支命名規範：** `<類型>/<簡短描述>` (全小寫，連字符分隔)。

2. **Pull Request 準備流程 (智能生成模式)：**
   - **第一步：數據採集 (Data Collection)**
     - **讀取日誌:** 讀取 `docs/dev_logs/` 中屬於本次開發週期（即該 Feature 分支創建後，或上次 PR 後）的所有 Markdown 日誌。
     - **讀取差異:** 執行 `git diff main...HEAD` (或 `master...HEAD`) 獲取具體代碼變更。
     
   - **第二步：交叉比對 (Synthesis)**
     - 將「日誌中的思考過程」與「Diff 中的代碼實現」結合。
     - _例如：日誌中提到"修復登入 Bug"，Diff 中應確認有對應的 Auth 模組修改。_
     
   - **第三步：生成 PR 描述文檔**
     - 路徑規則: docs/dev_logs/YYYYMMDD_HHmmss_PR.md
       - 注意：文件名必須包含 `PR` 關鍵字，以便與普通開發日誌區分。
     - **獲取時間:** 必須激活並使用 utc8-timestamp 技能獲取 YYYYMMDD_HHmmss 字串。
     - 文案內容模板：
     
     ```markdown
     ## 標題 (Title)
     
     [<類型>] <標題>
     
     ## 開發背景與思路 (Context & Logs Summary)
     
     _(由 Agent 總結 dev_logs，說明這段時間的開發歷程與技術決策)_
     
     ## 詳細變更說明 (Technical Changes)
     
     _(結合 git diff 與日誌，列出具體修改點)_
     
     - [文件/模組]: 說明
     
     ## 相關 Issue
     
     - Fixes #<ID>
     
     ## 檢查清單
     
     - [x] 代碼已通過測試
     - [x] 相關開發日誌已歸檔 (docs/dev_logs/)
     ```
     
   - **第四步：** 保存上述文件並提示用戶審閱。
