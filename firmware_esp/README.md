# ESP32 Pomodoro 韌體說明 (MicroPython)

本目錄包含運行於 ESP32 上的 MicroPython 原始碼。系統採用了類 OS 的模組化架構，支持多應用切換與後台服務維護。

## 📂 目錄結構

- `boot.py`: ESP32 硬體開機預設腳本，負責配置自檢、修復，並重置網路狀態 (Neutralize AP & STA)。
- `main.py`: 系統入口，優先攔截檢查 `web_config.flag` 狀態以決定啟動配網模式或正式載入 `app.main()` 主程序。
- `standalone_web.py`: 極簡、無主系統依賴的單檔 AP Web 配網伺服器，解決高資源佔用引發的 OOM。(透過 Captive Portal 攔截自動彈窗)
- `app.py`: 系統主程式，實例化 `AppManager` 並管理全域事件與渲染循環。
- `device_manager.py`: 硬體抽象層 (HAL) 與資源調度器，管理 LED、數碼管與蜂鳴器的使用權 (Claim/Release)。
- `base.json`: 系統配置檔案的預設範本。
- `config.json`: 使用者實際系統配置檔案（通常不進入版控）。
- `apps/`: 存放所有功能應用。
  - `__init__.py`: 應用暴露清單，決定菜單顯示順序。
  - `wifi_app.py`: Wi-Fi 管理服務，整合 NTP 時間同步。
  - `ws_app.py`: WebSocket 通訊服務，負責即時狀態更新與 AI 協同。
  - `pomodoro_app.py`: 番茄鐘主應用，整合 RGB LED 視覺回饋與本地佇列。
  - `register_app.py`: 設備註冊與 Key 領取服務。
  - `settings_app.py`: 系統設定應用。
  - `sync_app.py`: 資料同步應用，處理離線積壓紀錄。
  - `web_app.py`: 本地 Web 配置入口。啟動時會寫入 flag 並強制重啟硬體，把控制權交接給 `standalone_web.py`。
- `lib/`: 核心支持庫。
  - `base_app.py`: 應用程式基類，定義生命週期。
  - `common.py`: 通用輔助工具，包含 `RGBLed`、`Display` (TM1637 封裝) 類別、配置讀寫與全局日誌。
  - `display_manager.py`: 核心畫面渲染管理器，包裝並調度 0.96 吋 OLED 繪圖。
  - `gui_utils.py`: 繪圖與狀態欄輔助工具（向下相容用）。
  - `ssd1306.py`: OLED 基礎驅動。
  - `tm1637.py`: 4 位元數碼管驅動。
  - `wlan_manager.py`: 封裝 Wi-Fi 底層連線與重連機制。
  - `async_websocket_client/`: 提供非同步 WebSocket 網路通訊。
  - `abc.py`, `typing.py`: 提供基礎型別輔助。
  - `pomodoro/`: 番茄鐘狀態機核心邏輯（內含專屬 `README.md`，詳情請入內查閱）。
- `test/`: 測試腳本與實驗代碼目錄。

## 🏗 核心架構：AppManager & DeviceManager

系統採用雙核心管理機制，確保資源競爭安全：

1. **AppManager (應用調度)**:
   - **背景任務**: 開機時根據 `config.json` 啟動 `on_background_loop` 的背景協程。
   - **輸入路由**: 監聽 GPIO 16/17，透過非同步輪詢識別「短按」與「長按」。
   - **渲染調度**: 透過 `DisplayManager` 統一繪製 OLED 頂部狀態欄（Wi-Fi, WS, 時間, 電量），並切換各應用的前台畫面。
   - **電源管理**: 使用雙層防抖（EMA 平滑 + 遲滯區間）穩定讀取板載電池電壓。

2. **DeviceManager (資源調度)**:
   - **權限接管**: 應用程式需透過 `claim(owner, resources)` 申請硬體權限，避免 OLED、LED 或數碼管輸出衝突。
   - **自動守護**: 當資源無人接管時，自動啟動背景行為（如數碼管顯示系統時鐘、關閉 LED）。

## 🔌 硬體映射 (Pins Mapping)

| 組件 | 腳位 (GPIO) | 說明 |
| :--- | :--- | :--- |
| **OLED (I2C)** | SCL=22, SDA=21 | 128x64 SSD1306 (系統主顯示屏) |
| **數碼管 (TM1637)** | CLK=13, DIO=4 | 4 位元數字屏 (由 DeviceManager 派發) |
| **按鍵 (Input)** | Left=16, Right=17 | 內建上拉，低電位觸發 |
| **RGB LED** | R=25, G=26, B=27 | PWM 控制顏色與動畫 (呼吸、閃爍) |
| **電池檢測** | Pin 35 | LOLIN D32 板載分壓器 (ADC1_CH7) |

每個應用程式都必須繼承 `BaseApp` 並實作以下介面：

- `on_start()`: 進入前台時的初始化（通常在此 `claim` 硬體資源）。
- `on_loop()`: 前台主循環（UI 渲染）。
- `on_background_loop()`: 後台持續任務。
- `on_stop()`: 退出前台或銷毀前的清理（通常在此 `release` 資源）。
- `handle_input(btn, is_long)`: 按鍵處理。
- `handle_ws_event(data)`: 處理來自 WebSocket 路由分發的遠端指令。

## 🚀 如何開發新應用

1. 在 `apps/` 下建立新的 `.py` 文件，繼承 `BaseApp`。
2. 在類別中定義 `icon` (24x24 或 16x16 bytearray) 與 `name`。
3. 實作 `on_loop` 以繪製介面，若需要使用數碼管，請透過 `manager.device` 請求。
4. 在 `apps/__init__.py` 的 `ENABLED_APPS` 清單中匯入並加入該類別。

## 🔧 配置說明 (`config.json` / `base.json`)

系統開機時會優先讀取 `config.json`，若無則依賴代碼預設。開發時可參考 `base.json` 的結構：

```json
{
  "wifi": {
    "ssid": "您的_WIFI_SSID",
    "password": "您的_WIFI_密碼"
  },
  "server": {
    "url": "smart-pomodoro.com",
    "port": null,
    "timeout": 5
  },
  "info": {
    "type": "pomodoro",
    "key": "設備認證用_KEY"
  },
  "boot": {
    "debug": true,
    "background_apps": [
      "wifiapp"
    ]
  },
  "pomodoro": {
    "learning_t": 25,
    "short_rest_t": 5,
    "long_rest_t": 15,
    "long_rest_interval": 2,
    "target_count": 4,
    "max_offline_records": 10
  }
}
```
