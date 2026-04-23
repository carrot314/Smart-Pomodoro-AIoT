"""番茄鐘 WebSocket 消費者模組

提供前端透過 WebSocket 即時操控番茄鐘的功能，
包含啟動、暫停、恢復、停止等操作，並定期回傳最新狀態。
"""

import asyncio
import logging
from typing import Any

from channels.generic.websocket import AsyncJsonWebsocketConsumer
from django.core.exceptions import ValidationError

from pomodoro import PomodoroSignal, PomodoroState, PomodoroTimer

from .action_codes import ActionCode
from .models import EndReason, Pomodoro
from .services import acreate_pomodoro, astop_vision_processing, aupdate_pomodoro

logger = logging.getLogger(__name__)

# 前端→後端的動作類型與對應的 PomodoroSignal 映射
_ACTION_SIGNAL_MAP: dict[str, int] = {
    "pause": PomodoroSignal.INTERRUPT,
    "resume": PomodoroSignal.START,
    "stop": PomodoroSignal.STOP,
}



# 狀態更新推送間隔 (秒)
UPDATE_INTERVAL: float = 1.0


class PomodoroConsumer(AsyncJsonWebsocketConsumer):
    """番茄鐘 WebSocket 消費者

    處理前端發起的 WebSocket 連線，支援以下操作：

    **前端 → 後端 (receive_json):**
    - ``start``: 啟動番茄鐘，附帶 context 設定 (target_count, learning_t 等)
    - ``pause``: 暫停當前番茄鐘
    - ``resume``: 從暫停恢復
    - ``stop``: 強制停止番茄鐘

    **後端 → 前端 (send_json):**
    - ``status``: 定期推送番茄鐘最新狀態快照
    - ``started``: 確認番茄鐘已啟動
    - ``completed``: 番茄鐘正常完成
    - ``stopped``: 番茄鐘被手動停止
    - ``error``: 錯誤訊息
    """

    timer: PomodoroTimer | None
    _update_task: asyncio.Task[None] | None
    pomodoro: Pomodoro | None
    _active_camera_id: str | None  # 當前番茄鐘綁定的相機 ID

    async def connect(self) -> None:
        """處理 WebSocket 連線建立

        接受連線但不立即啟動番茄鐘，等待前端發送 start 指令。
        """
        self.timer = None
        self._update_task = None
        self.pomodoro = None
        self._active_camera_id = None

        await self.accept()

        user = self.scope.get("user")
        # 改用更 Django-native 的寫法檢查登入狀態
        if user and user.is_authenticated:
            self.user_group_name = f"pomodoro_{user.user_id}"
            await self.channel_layer.group_add(self.user_group_name, self.channel_name)

        logger.info("番茄鐘 WebSocket 連線已建立")

    async def disconnect(self, code: int) -> None:
        """處理 WebSocket 連線關閉

        安全地停止背景更新任務並清理資源。
        若番茄鐘仍在運行中，將其停止並儲存紀錄。

        Args:
            code (int): WebSocket 關閉代碼。
        """
        await self._stop_update_loop()

        # 若斷線時番茄鐘仍在運行，嘗試保存最終狀態
        if self.timer is not None and self.timer.state != PomodoroState.IDLE:
            self.timer.update(signal=PomodoroSignal.STOP, msg="WebSocket 連線斷開")
            await self._save_pomodoro_record(
                is_completed=False, end_reason=EndReason.DISCONNECTED
            )

        # 番茄鐘因任何原因結束，停止對應的 Vision Worker
        await self._stop_vision_if_active()

        if hasattr(self, "user_group_name"):
            await self.channel_layer.group_discard(
                self.user_group_name, self.channel_name
            )

        logger.info("番茄鐘 WebSocket 連線已關閉 (code=%s)", code)

    async def receive_json(self, content: dict[str, Any], **kwargs: Any) -> None:  # type: ignore[override]
        """接收並處理來自前端的 JSON 訊息

        根據 ``action`` 欄位分派至對應的處理邏輯。

        Args:
            content (dict[str, Any]): 解碼後的 JSON 訊息，
                必須包含 ``action`` 欄位。
            **kwargs (Any): 額外關鍵字參數。
        """
        action = content.get("action")

        if action == "start":
            await self._handle_start(content)
        elif action in _ACTION_SIGNAL_MAP:
            await self._handle_signal(action, content)
        else:
            await self.send_json({"type": "error", "message": f"未知的操作: {action}"})

    # ── 內部處理方法 ──────────────────────────────────────────────

    async def _handle_start(self, content: dict[str, Any]) -> None:
        """處理啟動番茄鐘的請求

        從前端接收的 context 中提取番茄鐘設定並建立 PomodoroTimer 實例。

        預期前端傳入格式::

            {
                "action": "start",
                "device": "device_id" | None,
                "camera": "camera_id" | None,
                "context": {
                    "target_count": 4,
                    "learning_t": 25,
                    "short_rest_t": 5,
                    "long_rest_t": 15,
                    "long_rest_interval": 4
                }
            }

        Args:
            content (dict[str, Any]): 含有 context 設定的訊息。
        """
        # 防止重複啟動
        if self.timer is not None and self.timer.state != PomodoroState.IDLE:
            await self.send_json(
                {"type": "error", "message": "番茄鐘已在運行中，請先停止再重新啟動"}
            )
            return

        # 從前端取得設定，若未提供則使用預設值
        user_context = content.get("context", {})
        context = _build_timer_context(user_context)

        # 建立並啟動番茄鐘
        self.timer = PomodoroTimer(context=context)
        self.timer.start()

        # 建立資料庫紀錄
        await self._create_pomodoro_record(content)

        # 如果有傳入攝影機設備，嘗試通知 Manager 啟動串流解析
        camera_id = content.get("camera")
        if camera_id:
            from devices.models import Device

            from .services import astart_vision_processing

            try:
                camera_device = await Device.objects.aget(id=camera_id)
                task_data = await astart_vision_processing(camera_device)
                if task_data:
                    # 成功啟動後，記錄 camera_id 以便後續生命週期管理
                    self._active_camera_id = camera_id
                    logger.info("已發送相機解析註冊請求給 Vision Manager")
                else:
                    logger.warning("攝影機未送出串流資訊或未連線")
            # 增加 ValidationError, ValueError 防護，避免前端傳入無效 UUID 格式導致崩潰
            except (Device.DoesNotExist, ValidationError, ValueError):
                logger.warning(f"找不到指定的攝影機或 ID 格式錯誤: {camera_id}")

        # 回傳確認訊息與初始狀態
        await self.send_json(
            {
                "type": "started",
                "message": "番茄鐘已啟動",
                "pomodoro_id": self.pomodoro.id if self.pomodoro else None,
                "status": _serialize_timer_state(self.timer),
            }
        )

        # 啟動背景更新迴圈
        self._update_task = asyncio.create_task(self._update_loop())
        logger.info("番茄鐘已啟動，設定: %s", context)

    async def _handle_signal(self, action: str, content: dict[str, Any]) -> None:
        """處理暫停、恢復、停止等訊號

        Args:
            action (str): 前端傳來的動作名稱 (pause/resume/stop)。
            content (dict[str, Any]): 原始訊息內容。
        """
        if self.timer is None or self.timer.state == PomodoroState.IDLE:
            await self.send_json({"type": "error", "message": "番茄鐘尚未啟動"})
            return

        signal = _ACTION_SIGNAL_MAP[action]

        # 將用戶操作對應至 ActionCode，並以 [代號]說明 格式寫入歷史紀錄
        _action_code_map: dict[str, int] = {
            "pause": ActionCode.USER_PAUSE,
            "resume": ActionCode.USER_RESUME,
            "stop": ActionCode.USER_STOP,
        }
        code = _action_code_map[action]
        msg = ActionCode.build_msg(code)

        try:
            self.timer.update(signal=signal, msg=msg)
        except ValueError as e:
            await self.send_json({"type": "error", "message": str(e)})
            return

        # 處理停止信號的後續邏輯
        if action == "stop":
            await self._stop_update_loop()
            await self._save_pomodoro_record(
                is_completed=False, end_reason=EndReason.USER_STOP
            )
            # 番茄鐘手動停止，停止對應的 Vision Worker
            await self._stop_vision_if_active()
            await self.send_json(
                {
                    "type": "stopped",
                    "message": msg,
                    "status": _serialize_timer_state(self.timer),
                }
            )
            logger.info("番茄鐘已手動停止 (%s)", msg)
        else:
            # 暫停或恢復：立即推送一次最新狀態並保存紀錄
            await self._save_pomodoro_record(is_completed=False)
            await self.send_json(
                {
                    "type": "status",
                    "status": _serialize_timer_state(self.timer),
                }
            )
            logger.info("番茄鐘收到 %s 訊號 (%s)", action, msg)

    # TODO: 覆蓋全範圍
    async def cam_result(self, event: dict[str, Any]) -> None:
        """事件處理：直接接收來自 AI Worker (FatigueDetector) 發布的相機分析結果。

        AI Worker 透過 group_send 至 ``pomodoro_{user_id}`` 頻道觸發此方法。
        依據偵測代碼與番茄鐘當前狀態決定是否觸發暫停或恢復。

        事件代碼對應邏輯：

        - **10 (Normal)**：人回來了。若當前為 AI 自動暫停狀態，則自動恢復計時。
        - **20 (No_Face)**：畫面無人。學習中則自動暫停；休息中忽略。
        - **21 (Sleeping)**：偵測到閉眼。學習中則自動暫停；休息中忽略。
        - **22 (Yawning)**：打哈欠。目前僅記錄 log，不中斷。

        Args:
            event (dict[str, Any]): Channel Layer 傳送過來的事件封包，
                其中 ``data`` 欄位包含 AI 分析結果（event_type、confidence 等）。
        """
        # 若番茄鐘尚未啟動或已結束，忽略所有 AI 事件
        if self.timer is None or self.timer.state == PomodoroState.IDLE:
            return

        data = event.get("data", {})
        event_code = data.get("event_type")
        confidence = data.get("confidence", 0.0)

        # 取得當前子狀態，判斷是否在休息中
        snapshot = self.timer.now()
        sub_state = snapshot.get("sub_state")
        is_resting = sub_state == PomodoroState.REST

        match event_code:
            case 21 | 20:
                # Sleeping (21) / No_Face (20)：學習中才需要處理，休息中忽略
                if is_resting:
                    logger.debug(
                        "AI 偵測到 %s (code=%d)，目前為休息階段，忽略。",
                        data.get("event_name", ""),
                        event_code,
                    )
                    return

                if self.timer.state == PomodoroState.WORK:
                    ai_code = ActionCode.SLEEP if event_code == 21 else ActionCode.NOFACE
                    ai_msg = ActionCode.build_msg(ai_code)
                    logger.info(
                        "AI 偵測到 %s (confidence=%.2f)，自動暫停番茄鐘。",
                        ai_msg,
                        confidence,
                    )
                    try:
                        self.timer.update(
                            signal=PomodoroSignal.INTERRUPT,
                            msg=ai_msg,
                        )
                        await self._save_pomodoro_record(is_completed=False)
                        await self.send_json(
                            {
                                "type": "status",
                                "status": _serialize_timer_state(self.timer),
                                "ai_event": data.get("event_name"),
                            }
                        )
                    except ValueError as e:
                        logger.warning("AI 觸發暫停失敗: %s", e)

            case 10:
                # Normal：人回來了，若番茄鐘因 AI 而暫停，則自動恢復
                if self.timer.state == PomodoroState.PAUSE:
                    ai_msg = ActionCode.build_msg(ActionCode.AI_RESUME)
                    logger.info("AI 偵測到使用者回來 (Normal)，自動恢復番茄鐘。")
                    try:
                        self.timer.update(
                            signal=PomodoroSignal.START,
                            msg=ai_msg,
                        )
                        await self._save_pomodoro_record(is_completed=False)
                        await self.send_json(
                            {
                                "type": "status",
                                "status": _serialize_timer_state(self.timer),
                                "ai_event": data.get("event_name"),
                            }
                        )
                    except ValueError as e:
                        logger.warning("AI 觸發恢復失敗: %s", e)

            case 22:
                # Yawning：記錄即可，不中斷
                logger.debug("AI 偵測到打哈欠 (confidence=%.2f)，僅記錄。", confidence)

            case _:
                logger.debug("收到未知的 AI 事件代碼: %s", event_code)

    # ── 背景更新迴圈 ─────────────────────────────────────────────

    async def _update_loop(self) -> None:
        """背景定期推送狀態更新的異步迴圈

        每隔 UPDATE_INTERVAL 秒呼叫 timer.update() 推進狀態，
        並將最新快照透過 WebSocket 發送給前端。
        當狀態切換時（history 長度增加），自動將最新紀錄保存至資料庫。
        當番茄鐘進入 IDLE 狀態（表示正常完成）時自動結束迴圈。
        """
        try:
            # 記錄上一次的 history 長度，用於偵測狀態切換
            prev_history_len = (
                len(self.timer.context.get("history", [])) if self.timer else 0
            )

            while self.timer is not None and self.timer.state != PomodoroState.IDLE:
                # 推進時間（僅在非暫停狀態下才有實際效果）
                # 註：此處呼叫純同步方法修改狀態在 asyncio 中是安全的 (無 race condition)
                self.timer.update()

                # 偵測狀態切換：history 長度增加代表有新的狀態轉換
                curr_history_len = len(self.timer.context.get("history", []))
                if curr_history_len > prev_history_len:
                    prev_history_len = curr_history_len
                    # 狀態切換時保存紀錄至資料庫
                    is_completed = self.timer.state == PomodoroState.IDLE
                    await self._save_pomodoro_record(
                        is_completed=is_completed,
                        end_reason=EndReason.COMPLETED if is_completed else EndReason.IN_PROGRESS,
                    )

                # 推送最新狀態給前端
                await self.send_json(
                    {
                        "type": "status",
                        "status": _serialize_timer_state(self.timer),
                    }
                )

                # 檢查是否自然結束（目標次數達成）
                if self.timer.state == PomodoroState.IDLE:
                    await self._save_pomodoro_record(
                        is_completed=True, end_reason=EndReason.COMPLETED
                    )
                    # 番茄鐘正常完成，停止對應的 Vision Worker
                    await self._stop_vision_if_active()
                    await self.send_json(
                        {
                            "type": "completed",
                            "message": "番茄鐘已完成所有輪次！",
                            "status": _serialize_timer_state(self.timer),
                        }
                    )
                    logger.info("番茄鐘已正常完成")
                    break

                await asyncio.sleep(UPDATE_INTERVAL)

        except asyncio.CancelledError:
            logger.debug("背景更新迴圈已被取消")
        except Exception:
            logger.exception("背景更新迴圈發生未預期錯誤")
            await self.send_json(
                {
                    "type": "error",
                    "message": "番茄鐘內部錯誤，已停止運行",
                }
            )

    async def _stop_update_loop(self) -> None:
        """安全地停止背景更新任務"""
        if self._update_task is not None and not self._update_task.done():
            self._update_task.cancel()
            try:
                await self._update_task
            except asyncio.CancelledError:
                pass
            self._update_task = None

    async def _stop_vision_if_active(self) -> None:
        """若當前番茄鐘有綁定 Vision Worker，通知 Manager 停止分析。

        此方法為冪等操作：呼叫後會清除 _active_camera_id，
        重複呼叫不會發送多餘的 unregister 事件。
        """
        if self._active_camera_id is not None:
            cam_id = self._active_camera_id
            self._active_camera_id = None  # 先清除，防止 disconnect 時重複觸發
            await astop_vision_processing(cam_id)

    # ── 資料庫操作 ────────────────────────────────────────────────

    async def _create_pomodoro_record(
        self, content: dict[str, Any] | None = None
    ) -> None:
        """建立番茄鐘資料庫紀錄

        從當前使用者、前端所指定的設備與 timer 上下文建立一筆新的 Pomodoro 紀錄。
        依賴 DRF Serializer 在背景處理所有關聯。
        """
        if self.timer is None:
            return

        user = self.scope.get("user")
        if user is None or not user.is_authenticated:
            logger.warning("無法建立番茄鐘紀錄：使用者未登入")
            return

        data: dict[str, Any] = {
            "history": [],
            "is_completed": False,
        }

        if content:
            if content.get("device"):
                data["device"] = content["device"]
            if content.get("camera"):
                data["camera"] = content["camera"]

        is_success, result = await acreate_pomodoro(
            data=data,
            user_instance=user,
        )

        if is_success:
            self.pomodoro = result
            if self.pomodoro is not None:
                logger.info("番茄鐘紀錄已建立，ID: %s", self.pomodoro.id)
        else:
            logger.error("番茄鐘紀錄建立失敗: %s", result)

    async def _save_pomodoro_record(
        self,
        *,
        is_completed: bool,
        end_reason: str = EndReason.IN_PROGRESS,
    ) -> None:
        """儲存番茄鐘最終狀態至資料庫

        Args:
            is_completed (bool): 番茄鐘是否完成全部目標次數。
            end_reason (str): 結束原因代號，預設為 IN_PROGRESS（心跳更新時使用）。
        """
        if self.pomodoro is None or self.timer is None:
            return

        user = self.scope.get("user")
        if user is None or not user.is_authenticated:
            return

        snapshot = self.timer.now()
        update_data: dict[str, Any] = {
            "history": snapshot.get("history", []),
            "is_completed": is_completed,
            "end_reason": end_reason,
        }

        # 將原本傳 Instance 改為傳遞 ID，防止多執行緒下操作 ORM
        is_success, result = await aupdate_pomodoro(
            pomodoro_id=self.pomodoro.id,
            data=update_data,
        )

        if is_success:
            self.pomodoro = result
            if self.pomodoro is not None:
                logger.info(
                    "番茄鐘紀錄已更新，ID: %s, 完成: %s, 原因: %s",
                    self.pomodoro.id,
                    is_completed,
                    end_reason,
                )
        else:
            logger.error("番茄鐘紀錄更新失敗: %s", result)


# ── 輔助函數 ──────────────────────────────────────────────────────


def _build_timer_context(user_context: dict[str, Any]) -> dict[str, Any]:
    """將前端傳入的設定合併為 PomodoroTimer 所需的 context

    僅接受允許的欄位，防止前端覆蓋內部管理欄位。

    Args:
        user_context (dict[str, Any]): 前端傳入的設定。

    Returns:
        dict[str, Any]: 合併後的 context 字典。
    """
    allowed_keys = {
        "target_count",
        "learning_t",
        "short_rest_t",
        "long_rest_t",
        "long_rest_interval",
    }

    context: dict[str, Any] = {}
    for key in allowed_keys:
        if key in user_context:
            context[key] = user_context[key]

    return context


def _serialize_timer_state(timer: PomodoroTimer) -> dict[str, Any]:
    """將 PomodoroTimer 的狀態快照序列化為可 JSON 傳輸的格式

    主要處理：
    1. 將整數型的 state / sub_state / rest_type 轉為可讀的字串名稱
    2. 將 history 中的 change tuple 保持為 list 格式

    Args:
        timer (PomodoroTimer): 番茄鐘 Timer 實例。

    Returns:
        dict[str, Any]: 可直接 JSON 序列化的狀態字典。
    """
    snapshot = timer.now()

    # 將狀態 ID 轉換為名稱字串
    state_id = snapshot.get("state")
    if isinstance(state_id, int):
        snapshot["state"] = PomodoroState.get_name(state_id)

    sub_state_id = snapshot.get("sub_state")
    if isinstance(sub_state_id, int):
        snapshot["sub_state"] = PomodoroState.get_name(sub_state_id)

    rest_type_id = snapshot.get("rest_type")
    if isinstance(rest_type_id, int):
        snapshot["rest_type"] = PomodoroState.get_name(rest_type_id)

    # 確保 history 中的 change 是 list（tuple 無法 JSON 序列化）
    history = snapshot.get("history", [])
    for entry in history:
        if isinstance(entry.get("change"), tuple):
            entry["change"] = list(entry["change"])

    return snapshot
