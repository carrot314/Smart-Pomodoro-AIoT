# [feat] 實作設備狀態 WebSocket 同步與番茄鐘紀錄對接

- **時間**: 2026-03-30 09:45:05(UTC+8)

## 修改原因

為了讓邊緣設備（如 ESP32）能實時與後端同步狀態，並在番茄鐘開始/結束時自動建立紀錄，需要建立一個基於 WebSocket 的持久連線機制，並提供相應的服務層邏輯處理。

## 技術決策

1. **WebSocket 通訊 (Django Channels):**
   - 實作 `DeviceStatusConsumer` 處理 `ws://.../status/<device_id>/` 連線。
   - 支援 `ping/pong` 心跳、`pomodoro_started` 與 `pomodoro_updated` 訊息。
   - 連線建立時自動同步時間戳（MicroPython 格式列表）。
2. **模型擴展 (devices):**
   - 在 `Device` 模型新增 `is_online` 與 `last_seen` 欄位，記錄設備活躍狀態。
   - 透過 WebSocket `connect`/`disconnect` 自動更新狀態。
3. **服務層封裝 (pomodoros):**
   - 新增 `services.py` 提供 `acreate_pomodoro_from_device` 與 `aupdate_pomodoro_from_device` 異步橋接函式，解耦 Consumer 與 ORM 邏輯。
4. **序列化器優化:**
   - `PomodoroSerializer` 支援以標籤名稱列表 (String List) 進行讀寫，內部透過 `_process_tags` 自動處理 `get_or_create` 邏輯。
   - 嚴格驗證 `history` JSON 結構。
5. **OpenAPI 文檔:**
   - 在 `devices/docs.py` 使用 `drf-spectacular` 的 `inline_serializer` 定義 WebSocket 協議規範，方便前端對接。

## 影響範圍

- `backend/devices/`: 模型、消費者、序列化器、過濾器、路由與文檔。
- `backend/pomodoros/`: 消費者、序列化器、服務層。
- `backend/smart_pomodoro/settings.py`: 新增 Channel Layer 配置。
