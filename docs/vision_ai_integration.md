# Vision AI 疲勞偵測數據流與系統整合文件

本文件詳細說明了從 AI 模型偵測到疲勞事件，到數據傳輸至後端、前端網頁以及邊緣設備（ESP32）的完整技術路徑。

---

## 1. 數據結構與事件代碼

AI Worker (`FatigueDetector`) 會產出標準化的 JSON 事件封包。

### 事件類型表 (Event Codes)

| 代碼 | 名稱 | 說明 |
| :--- | :--- | :--- |
| **10** | `Normal` | 狀態正常，未偵測到疲勞。 |
| **20** | `No_Face` | 畫面中未偵測到人臉。 |
| **21** | `Sleeping` | 偵測到閉眼（睡覺狀態），持續時間超過閾值。 |
| **22** | `Yawning` | 偵測到張嘴（打哈欠狀態），持續時間超過閾值。 |

### JSON 數據範例

```json
{
    "task_id": "task_a0b7652c9738",
    "cam_id": "a0b7652c9738",
    "user_id": "alice",
    "target_device": "a0b7652c9738",
    "event_type": 21,
    "event_name": "Sleeping",
    "confidence": 0.852,
    "timestamp": 1712631508.45
}
```

> **注意**：`user_id` 為 `User` 模型的主鍵 (`user_id` CharField)，非整數自增 ID。

---

## 2. 數據流全景圖

系統採用異步架構，透過 Django Channels 與 Redis 進行跨進程通訊。

```mermaid
sequenceDiagram
    participant Cam as ESP32-CAM (Stream)
    participant AI as AI Worker (FatigueDetector)
    participant Redis as Redis (Channels Layer)
    participant Devices as DeviceStatusConsumer
    participant ESP as ESP32 (Hardware)
    participant Pomodoro as PomodoroConsumer
    participant Front as Web Frontend

    Cam->>AI: MJPEG Video Stream
    AI->>AI: MediaPipe Landmark Analysis
    Note over AI: 判斷是否超過疲勞閾值
    AI->>Redis: group_send("pomodoro_{user_id}")

    Redis->>Devices: 觸發 cam_result 事件處理方法
    Devices->>ESP: WebSocket send_json({"type": "cam_result", ...})
    Note over ESP: 觸發硬體反饋 (如蜂鳴器)

    Devices->>Redis: group_send("pomodoro_{user_id}", type: "camera_event")

    Redis->>Pomodoro: 觸發 camera_event 事件處理方法
    Note over Pomodoro: 若為 Sleeping (21) 且運作中
    Pomodoro->>Pomodoro: 自動觸發 timer.update(INTERRUPT)
    Pomodoro->>Front: WebSocket send_json({"type": "status", "state": "PAUSED", ...})
    Note over Front: 更新 UI 顯示「AI 自動暫停」
```

---

## 3. 各組件細節解析

### A. AI Worker (`FatigueDetector`)

- **獲取影像**：透過 OpenCV 讀取 `stream_url` (MJPEG)。
- **分析特徵**：利用 MediaPipe 提取 `eyeBlinkLeft`, `eyeBlinkRight`, `jawOpen` 等特徵。
- **狀態判定**：
    - 結合 `BLINK_THRESHOLD` 與 `sleep_timeout` 判定睡覺。
    - 結合 `JAW_THRESHOLD` 與 `yawn_timeout` 判定打哈欠。
- **發布數據**：透過 `channel_layer.group_send` 發送至 `pomodoro_{user_id}` 頻道，事件類型為 `cam_result`。

```python
# fatigue_detector.py
self.pub_channel = f"pomodoro_{user_id}"  # user_id 為 User.user_id (主鍵)
```

### B. 設備消費者 (`DeviceStatusConsumer`)

- **連線對象**：所有 ESP32 設備透過 `/ws/devices/status/{device_id}/` 連線至此。
- **連線時加入頻道**：

```python
# devices/consumers.py — connect()
# Device.owner 為 ForeignKey(User)，透過 owner 反向查找 user_id (主鍵)
self.cam_group_name = f"pomodoro_{self.device.owner.user_id}"
await self.channel_layer.group_add(self.cam_group_name, self.channel_name)
```

- **處理 AI 事件 (`cam_result` 方法)**：
    1. **硬體轉發**：確認 `target_device` 匹配，將原始 AI 數據透過 WebSocket 傳給實體 ESP32。
    2. **業務邏輯轉發**：將事件包裝後再次發送到同一頻道 `pomodoro_{owner.user_id}`，觸發 `camera_event` 動作，供番茄鐘消費者使用。

```python
# devices/consumers.py — cam_result()
await self.channel_layer.group_send(
    f"pomodoro_{self.device.owner.user_id}",
    {"type": "camera_event", "device_id": self.device_id, "data": data}
)
```

### C. 番茄鐘消費者 (`PomodoroConsumer`)

- **連線對象**：前端網頁透過 `/ws/pomodoro/` 連線。
- **連線時加入頻道**：

```python
# pomodoros/consumers.py — connect()
self.user_group_name = f"pomodoro_{user.user_id}"
await self.channel_layer.group_add(self.user_group_name, self.channel_name)
```

- **自動化邏輯 (`camera_event` 方法)**：
    - 當接收到 `event_type == 21` (Sleeping) 時，若番茄鐘正在運行，則自動調用 `self.timer.update(signal=PomodoroSignal.INTERRUPT)`。
    - 立即向前端推送最新的番茄鐘狀態快照。

---

## 4. 頻道命名規範

所有組件共用同一個頻道名稱格式，以 `User.user_id`（字串主鍵）作為唯一識別符：

| 頻道名稱 | 用途 |
| :--- | :--- |
| `pomodoro_{user_id}` | **統一頻道**：AI Worker 發布、設備消費者接收並轉發、番茄鐘消費者訂閱。 |

> **`user_id` 的來源**：
> - **AI Worker**：由 `run_vision_manager.py` 啟動時傳入 `task_data["user_id"]`，值為 `str(device.owner.user_id)`。
> - **Device Consumer**：透過 `self.device.owner.user_id` 取得（`owner` 已在 `connect()` 時 `select_related` 預載入）。
> - **Pomodoro Consumer**：透過 `self.scope["user"].user_id` 取得（WebSocket 認證後注入）。

---

## 5. 常見問題與異常處理

1. **AI 偵測不到人臉**：會回傳 `event_type: 20`，系統目前主要針對 `21` (Sleeping) 執行自動中斷，其餘狀態僅作記錄或轉發。
2. **傳輸延遲**：由於採用 WebSocket 與異步 IO，從 AI 偵測到事件至終端執行動作的延遲通常在 100ms - 300ms 之間。
3. **多台設備**：若一個帳號有多個 ESP32 控制器，所有設備都訂閱同一個 `pomodoro_{user_id}` 頻道。AI 數據來源端的 `target_device` 欄位負責區分要推送至哪台實體硬體。
