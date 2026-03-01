# 核心指令與語言規範

1. **語言：** 你的所有回答必須全程使用**中文（Chinese）**,對於任務通知,任務計劃(task,implementation_plan,walkthrough)等會讓用戶閲讀的文件在内容上也要全程使用中文編寫內容。
2. **亂碼處理：** 遇到文件亂碼或讀取錯誤時，**禁止**直接略過或判斷文件損壞。應優先嘗試使用 utf-8, big5, gbk 等多種編碼進行解讀。
3. **時間獲取標準 (Timezone & Timestamp Protocol)**：
   - 原則：嚴禁依賴宿主機（Host Machine）的默認系統時區（System Time），必須通過指令強制獲取 UTC+8 (Asia/Taipei) 時間。
   - 執行策略：當需要生成文件名或日誌時間戳時，根據當前操作系統執行以下指定指令獲取字符串：
     - Linux / macOS (Bash): TZ='Asia/Taipei' date +'%Y%m%d_%H%M%S'
     - Windows (PowerShell): $t=[TimeZoneInfo]::FindSystemTimeZoneById("Taipei Standard Time"); [TimeZoneInfo]::ConvertTimeFromUtc([DateTime]::UtcNow, $t).ToString("yyyyMMdd_HHmmss")
     - Windows (CMD - 若無法調用 PowerShell): (由於 CMD 處理時區極難，優先嘗試調用 python 一行指令): python -c "from datetime import datetime, timezone, timedelta; print(datetime.now(timezone(timedelta(hours=8))).strftime('%Y%m%d_%H%M%S'))"
   - 格式校驗：獲取結果必須符合 YYYYMMDD_HHmmss 格式。
