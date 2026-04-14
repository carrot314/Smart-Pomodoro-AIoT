---
name: git-commit
description: 當用戶要求執行 git commit、提交代碼或記錄開發日誌時調用此技能。
---
# Commit Message 規範

1. **Git 提交策略**
   在執行 `git commit` 前，必須強制執行「日誌歸檔」流程，確保每次變更皆有跡可循。
   - **提交觸發 (Trigger):** 僅在用戶明確要求提交 Git 時執行。
   - **安全檢查 (Pre-check):**
     - 檢查當前分支。若為 `main` 或 `master`，必須警告用戶並建議創建新分支（除非用戶強制要求）。
   - **語言規範:** 提交信息 (Commit Message) 與開發日誌均使用**中文**。
   - **強制前置流程：開發日誌 (Mandatory Dev Logs):**
     - 在執行 commit 前，Agent 需分析當前變更（若代碼非 Agent 生成，則分析 `git diff`），並在 `docs/dev_logs/` 下生成日誌。
     - **文件路徑:** `docs/dev_logs/YYYYMMDD_HHmmss_<簡短描述>.md`(注意：此為普通提交日誌,YYYYMMDD_HHmmss 必須由 `時間獲取標準` 中指定的指令獲得)
     - **獲取時間:** 必須激活並使用 utc8-timestamp 技能獲取 YYYYMMDD_HHmmss 字串。
     - **內容模板:**
     
       ```markdown
       # [Type] <Commit標題>
       
       - **時間**: YYYY-MM-DD HH:mm:ss(UTC+8)
       
       ## 修改原因
       
       (解決了什麼問題？業務背景為何？)
       
       ## 技術決策
       
       (如何實現的？若是人工代碼則總結 Diff 內容)
       
       ## 影響範圍
       
       (修改了哪些模組？)
       ```
     
   - **執行流程 (三階段模式):**
     - **階段一：日誌與暫存 (Log & Stage)**
       - 生成上述日誌文件。
       - 執行 `git add <目標文件>` 或 `git add .`。(**注意:** 日志文件是否提交到git需要根據專案的`.gitignore`進行判斷)
   
     - **階段二：計劃 (Plan)**
       - 撰寫 Commit Message (格式遵循下方「提交信息格式規範」)。
       - 確保日誌文件與代碼變更在同一次 Commit 中提交（原子性）。
   
     - **階段三：執行 (Execute)**
       - 執行 `git commit`。
       - 嘗試 `git push origin <branch>`。
       - **回報:** 向用戶報告 Commit Hash、分支、以及**生成的日誌文件名**。
   
   - **指令規範:** 每個 git 指令單獨執行，嚴禁使用 `&&`。
   
2. **Git 提交信息格式規範**
   **格式**:

   ```text
   <類型>: <主旨>
   
   <本文內容>
   
   本次提交來自 Agent:<當前人格名>
   ```

   _類型參考：feat, fix, docs, style, refactor, test, chore, WIP_