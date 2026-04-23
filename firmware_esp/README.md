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

---

## 🔌 引腳接線詳解 (Wiring Guide)

> **目標開發板**：[LOLIN D32](https://www.wemos.cc/en/latest/d32/d32.html)（基於 ESP32，內建 LiPo 電量量測電路）

本章節根據當前代碼（`app.py` / `device_manager.py`）中的硬體初始化邏輯，詳細說明每個外設的接線方式。

---

### 1. OLED 顯示屏 (SSD1306, 128×64, I2C)

系統主顯示屏，用於渲染選單、應用 UI、狀態欄等所有畫面。

| OLED 腳位 | 連接至 ESP32 GPIO | 說明 |
| :--- | :--- | :--- |
| `VCC` | `3.3V` | 電源（部分模組也支援 5V，依模組規格確認）|
| `GND` | `GND` | 接地 |
| `SCL` | `GPIO 22` | I2C 時鐘線（ESP32 預設 I2C0 SCL）|
| `SDA` | `GPIO 21` | I2C 數據線（ESP32 預設 I2C0 SDA）|

**說明**：
- 初始化於 `app.py` 的 `AppManager.__init__`，使用 `machine.I2C(0, scl=Pin(22), sda=Pin(21))`。
- 多數 0.96 吋 OLED 模組內建上拉電阻，一般無需外加。
- I2C 預設地址為 `0x3C`（部分模組為 `0x3D`，依跳線或模組型號判斷）。

---

### 2. 四位數碼管 (TM1637)

由 `DeviceManager` 統一派發管理，在無人接管時自動顯示系統時鐘（HH:MM）。

| TM1637 腳位 | 連接至 ESP32 GPIO | 說明 |
| :--- | :--- | :--- |
| `VCC` | `3.3V` 或 `5V` | 電源（5V 亮度更高，3.3V 可直接使用）|
| `GND` | `GND` | 接地 |
| `CLK` | `GPIO 13` | 時鐘線 |
| `DIO` | `GPIO 4` | 數據線 |

**說明**：
- 初始化於 `device_manager.py` 的 `Display.__init__`：`tm1637.TM1637(clk=Pin(13), dio=Pin(4))`。
- TM1637 使用私有的雙線串行協議，**非標準 I2C**，不與 OLED 共用匯流排。
- 亮度可透過 `device.brightness(0~7)` 調整，預設值為 `3`。

---

### 3. 按鍵輸入 (Left / Right)

系統唯二的物理輸入，支援「短按」與「長按」兩種事件，由 `AppManager.input_monitor()` 以非同步輪詢方式偵測。

| 按鍵 | 連接至 ESP32 GPIO | 說明 |
| :--- | :--- | :--- |
| **左鍵（Left）** | `GPIO 16` | 短按：選單向左 / App 內自訂；長按：強制退出當前 App |
| **右鍵（Right）** | `GPIO 17` | 短按：選單向右；長按：進入所選 App |

**接線方式**（低電位觸發）：
```
ESP32 GPIO 16/17 ──┬── 按鍵 ── GND
                   │
                  (內建 PULL_UP，無需外接電阻)
```

**說明**：
- 初始化使用 `machine.Pin(16, machine.Pin.IN, machine.Pin.PULL_UP)`，開啟內建上拉電阻。
- 按鍵**按下**時引腳讀值為 `0`（低電位），**鬆開**時為 `1`（高電位）。
- 軟體防抖閾值：`DEBOUNCE_MS = 50ms`；長按判定閾值：`LONG_PRESS_MS = 1000ms`。
- **請勿接至 5V**，GPIO 僅支援 3.3V 電位。

---

### 4. RGB LED (PWM 控制)

透過 PWM 調色，用於番茄鐘的視覺回饋（如專注中的呼吸燈、完成時的閃爍）。由 `DeviceManager` 的 `claim/release` 機制管理使用權。

| LED 腳位 | 連接至 ESP32 GPIO | 說明 |
| :--- | :--- | :--- |
| **R（紅）** | `GPIO 25` | PWM 控制紅色分量 |
| **G（綠）** | `GPIO 26` | PWM 控制綠色分量 |
| **B（藍）** | `GPIO 27` | PWM 控制藍色分量 |
| **GND / 公共極** | `GND` | 共陰極接地（或共陽極接 3.3V）|

**接線方式**（以共陰極 RGB LED 為例）：
```
GPIO 25 ── [限流電阻 ~100Ω] ── LED R 腳
GPIO 26 ── [限流電阻 ~100Ω] ── LED G 腳
GPIO 27 ── [限流電阻 ~100Ω] ── LED B 腳
                               LED GND 腳 ── GND
```

**說明**：
- 初始化於 `device_manager.py`：`RGBLed(pins=(25, 26, 27))`，PWM 頻率預設 `1000 Hz`。
- 亮度控制採用 16 位 Duty Cycle：`duty_u16` 範圍 `0 ~ 65535`，對應 RGB 值 `0 ~ 255`。
- **務必串接限流電阻**（建議 100Ω），避免燒毀 LED 或 GPIO。
- 若使用共陽極 RGB LED，需將公共正極接 3.3V，且 GPIO 輸出邏輯需反相（PWM 值越大越暗）。
- 無人接管時，`DeviceManager` 的背景守護程式會自動將 LED 關閉（`set_color(0, 0, 0)`）。

---

### 5. 蜂鳴器 (Buzzer, PWM 控制)

支援非同步背景旋律播放，用於番茄鐘各階段的音效提示（開始、完成、休息等）。

| 蜂鳴器腳位 | 連接至 ESP32 GPIO | 說明 |
| :--- | :--- | :--- |
| 正極（`+`） | `GPIO 14` | PWM 信號輸出腳 |
| 負極（`-`）| `GND` | 接地 |

**接線方式**：
```
GPIO 14 ── [可選：NPN 三極管驅動] ── 蜂鳴器正極
                                      蜂鳴器負極 ── GND
```

**說明**：
- 初始化於 `device_manager.py`：`Buzzer(pin=14)`。
- 本系統使用**無源蜂鳴器（Passive Buzzer）**，需要 PWM 方波驅動才能發聲，不可使用有源蜂鳴器（Active）。
- 音階對應關係（`Buzzer.FREQS`）：`1=Do(262Hz)`, `2=Re(294Hz)`, `3=Mi(330Hz)`, `4=Fa(349Hz)`, `5=Sol(392Hz)`, `6=La(440Hz)`, `7=Si(494Hz)`, `0=休止符`。
- 播放時佔空比（Duty Cycle）固定為 50%（`32768/65535`），以確保音量適中。
- 播完後，代碼會主動將 GPIO 切換回輸入模式（`Pin.IN`），防止浮接電位造成開機時發出雜音。
- 若蜂鳴器電流需求較大（超過 12mA），建議透過 **NPN 三極管**（如 S8050）或 **N-MOSFET** 驅動，避免損傷 GPIO。

---

### 6. 電池電量檢測 (ADC)

LOLIN D32 開發板**板載**電池分壓電路，無需任何額外接線，接上 LiPo 電池後即可自動量測。

| 說明 | 詳情 |
| :--- | :--- |
| ADC 腳位 | `GPIO 35`（僅輸入，Input Only）|
| 板載分壓 | `100kΩ / 100kΩ` 電阻分壓器，電池電壓 ÷ 2 後進入 ADC |
| ADC 衰減 | `ATTN_11DB`（支援最高約 3.3V 輸入範圍）|
| LiPo 電壓範圍 | 空電：`3.0V`，滿電：`4.1V` |

**電壓還原計算公式**：
```
ADC_RAW (0~4095) → 電壓 = (ADC_RAW / 4095) × 3.3 × 2
電量百分比 = (電壓 - 3.0) / (4.1 - 3.0) × 100%
```

**說明**：
- 初始化於 `app.py`：`machine.ADC(machine.Pin(35))`，並設定 `ATTN_11DB`。
- 採用「**雙層防抖**」策略穩定讀值：
  - **第一層 — EMA 平滑**：對 ADC 原始值做指數移動平均（alpha = 1/16），有效降低量測噪聲。
  - **第二層 — 遲滯（Hysteresis）**：只有新舊百分比相差 ≥ 3% 才更新顯示，避免 UI 跳動。
- `GPIO 35` 在 ESP32 中為「僅輸入腳」，**無法作為輸出使用**，也**無法開啟內建上拉**。

---

### 📐 完整引腳速查表

| 外設 | 功能 | GPIO | 方向 | 電氣特性 |
| :--- | :--- | :---: | :---: | :--- |
| OLED SSD1306 | I2C SCL | `22` | Out | I2C，內建上拉 |
| OLED SSD1306 | I2C SDA | `21` | Out | I2C，內建上拉 |
| TM1637 數碼管 | CLK | `13` | Out | 數位輸出 |
| TM1637 數碼管 | DIO | `4` | Out | 數位輸出 |
| 左按鍵 | 輸入 | `16` | In | PULL_UP，低電位觸發 |
| 右按鍵 | 輸入 | `17` | In | PULL_UP，低電位觸發 |
| RGB LED (R) | PWM | `25` | Out | PWM 1kHz，需限流電阻 |
| RGB LED (G) | PWM | `26` | Out | PWM 1kHz，需限流電阻 |
| RGB LED (B) | PWM | `27` | Out | PWM 1kHz，需限流電阻 |
| 蜂鳴器 | PWM | `14` | Out | PWM，無源蜂鳴器 |
| 電池電量 | ADC | `35` | In | ADC1_CH7，僅輸入，ATTN_11DB |

---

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
