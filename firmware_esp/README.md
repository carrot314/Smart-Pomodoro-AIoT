# ESP32 Pomodoro 韌體說明 (MicroPython)

本目錄包含運行於 ESP32 上的 MicroPython 原始碼。系統採用了類 OS 的模組化架構，支持多應用切換與後台服務維護。

## 📂 目錄結構

- `main.py`: 系統入口，實例化 `AppManager` 並管理全域事件循環。
- `apps/`: 存放所有功能應用。
  - `__init__.py`: 應用暴露清單，決定菜單顯示順序。
  - `wifi_app.py`: Wi-Fi 管理服務。
  - `ws_app.py`: WebSocket 通訊服務與時間同步。
  - `pomodoro_app.py`: 番茄鐘主應用。
- `libs/`: 核心支持庫。
  - `base_app.py`: 應用程式基類，定義生命週期。
  - `gui_utils.py`: 繪圖與狀態欄工具。
  - `ssd1306.py`: OLED 驅動（已增強支持代理繪圖）。
  - `pomodoro/`: 番茄鐘狀態機核心邏輯。
- `config.json`: 系統配置文件。

## 🏗 核心架構：AppManager & BaseApp

系統的核心是一個 **協程調度器 (`AppManager`)**，它負責：

1. **背景任務**: 開機時根據 `config.json` 啟動 `on_background_loop`。
2. **輸入路由**: 監聽 Pin 13/4，並識別「短按」與「3秒長按」。
3. **渲染調度**: 統一繪製頂部狀態欄（Wi-Fi, WS, RTC 時間），並切換各應用的前台畫面。

每個應用程式都必須繼承 `BaseApp` 並實作以下介面：

- `on_start()`: 進入前台時的初始化。
- `on_loop()`: 前台主循環（UI 渲染）。
- `on_background_loop()`: 後台持續任務。
- `handle_input(btn, is_long)`: 按鍵處理。

## 🚀 如何開發新應用

1. 在 `apps/` 下建立新的 `.py` 文件，繼承 `BaseApp`。
2. 在類別中定義 `icon` (16x16 bytearray) 與 `name`。
3. 實作 `on_loop` 以繪製介面。
4. 在 `apps/__init__.py` 的 `ENABLED_APPS` 清單中匯入並加入該類別。

## 🔧 配置說明 (`config.json`)

```json
{
    "boot": {
        "debug": true,           // 是否輸出調試日誌
        "background_apps": [     // 開機自動啟動的後台 App ID
            "wifi_app", 
            "ws_app"
        ]
    }
}
```
