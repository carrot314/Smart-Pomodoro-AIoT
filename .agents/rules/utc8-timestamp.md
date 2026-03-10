---
trigger: model_decision
description: 強制獲取 UTC+8 (Asia/Taipei) 時間。當需要生成包含時間戳的文件名、日誌或任何需要精確時間的任務時使用。請優先使用 Python 腳本獲取。
---

# UTC+8 Timestamp (Asia/Taipei)

## 概述
本技能提供獲取精確時間的指令，確保返回的時間始終符合 UTC+8 (Asia/Taipei) 時區，避免受宿主機預設時區干擾。

## 獲取指令 (優先使用)

無論當前是何種操作系統，請**優先嘗試**在終端機執行以下 Python 指令。這是最穩定的跨平台方法：

```bash
python -c "from datetime import datetime, timezone, timedelta; print(datetime.now(timezone(timedelta(hours=8))).strftime('%Y%m%d_%H%M%S'))"
```

## 備用指令 (當 Python 無法執行時)

若系統環境中未安裝 Python 或執行失敗，請根據當前操作系統，選擇以下對應的備用指令：

### Linux / macOS (Bash)

```bash
TZ='Asia/Taipei' date +'%Y%m%d_%H%M%S'
```

### Windows (PowerShell)

```powershell
$t=[TimeZoneInfo]::FindSystemTimeZoneById("Taipei Standard Time"); [TimeZoneInfo]::ConvertTimeFromUtc([DateTime]::UtcNow, $t).ToString("yyyyMMdd_HHmmss")
```

## 格式規範

* **格式校驗**：獲取結果必須嚴格符合 `YYYYMMDD_HHmmss` 格式（例如：20231027_153045）。
* **時區強制**：嚴禁在不指定時區的狀況下，直接使用系統預設的 `date` 或 `DateTime.Now`。