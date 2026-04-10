from __future__ import annotations

import logging
import time
from typing import TYPE_CHECKING, Any

import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

if TYPE_CHECKING:
    from channels.layers import BaseChannelLayer

# logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


class FatigueDetector:
    """封裝 MediaPipe 視訊處理與疲勞檢測邏輯的 Worker。

    支援藉由傳入 stream_url (例如 ESP32-CAM 網址) 來進行視訊流獲取，
    並使用 Redis 將偵測結果 (如打哈欠、閉眼睡覺等狀態變化) 發布。
    """

    def __init__(
        self,
        task_id: str,
        stream_url: str,
        user_id: str,
        cam_id: str,
        target_esp32_id: str,
        model_asset_path: str = "face_landmarker.task",
        config: dict[str, Any] | None = None,
    ) -> None:
        """初始化疲勞檢測 Worker。

        Args:
            task_id (str): 追蹤此分析任務的唯一標識符。
            stream_url (str): 網路攝影機或串流的 URL 位址 (如 HTTP MJPEG)。
            user_id (str): 觸發設備之擁有者 ID，用來組成 Redis 專屬廣播頻道。
            cam_id (str): 對應的攝影機或網頁裝置 ID。
            target_esp32_id (str): 欲將推播結果傳送至的實體邊緣設備 ID。
            model_asset_path (str, optional): MediaPipe 面部任務模型的相對路徑。
            config (dict[str, Any] | None, optional): 系統整體設定檔，包括門檻與超時設定。
        """
        self.task_id = task_id
        self.stream_url = stream_url
        self.user_id = user_id
        self.cam_id = cam_id
        self.target_esp32_id = target_esp32_id

        # Django Channels Layer setup: 建立連線以廣播分析結果
        from asgiref.sync import async_to_sync
        from channels.layers import get_channel_layer

        channel_layer = get_channel_layer()
        if channel_layer is None:
            raise RuntimeError("Django Channel Layer is not configured properly.")
        self.channel_layer: BaseChannelLayer = channel_layer
        self.async_to_sync = async_to_sync
        self.pub_channel = f"pomodoro_{user_id}"

        # MediaPipe options
        self.model_asset_path = model_asset_path
        self.is_running = True

        # Load configuration
        self.config = config or {}
        self.max_read_errors = self.config.get("max_read_errors", 30)
        timeouts = self.config.get("timeouts", {})
        self.no_face_timeout = timeouts.get("no_face", 3.0)
        self.sleep_timeout = timeouts.get("sleeping", 2.0)
        self.yawn_timeout = timeouts.get("yawning", 1.5)
        self.normal_timeout = timeouts.get("normal", 2.0)

        thresholds = self.config.get("thresholds", {})
        self.BLINK_THRESHOLD = thresholds.get("blink", 0.4)
        self.JAW_THRESHOLD = thresholds.get("jaw", 0.4)
        self.WINK_THRESHOLD = thresholds.get("wink", 0.2)

        self.state_timers = {"no_face": 0.0, "sleeping": 0.0, "yawning": 0.0, "normal": 0.0}

        # NOTE: 連續偵測不到人臉的幀數緩衝，用於過濾 MediaPipe 在靜止場景下的追蹤失敗誤判。
        # 必須達到此幀數才開始啟動 no_face 計時，任一幀偵測到人臉即立刻歸零。
        self._no_face_frame_buffer: int = self.config.get("no_face_frame_buffer", 10)
        self._no_face_streak: int = 0

        self.status_mapping = {10: "Normal", 20: "No_Face", 21: "Sleeping", 22: "Yawning"}
        self.current_published_code = None
        self.last_publish_time = 0.0
        self.publish_interval = 2.0

        # Callbacks
        self.detection_result = None

    def _save_result(
        self,
        result: Any,
        unused_output_image: mp.Image,
        timestamp_ms: int,  # type: ignore[type-arg]
    ) -> None:
        """非同步地保存來自 MediaPipe 的即時面部地標運算結果。

        NOTE: 由於我們採用 RunningMode.LIVE_STREAM 模式，此回呼涵式由 MediaPipe 內部線程觸發。

        Args:
            result (vision.FaceLandmarkerResult): 面部分析的包裝物件。
            unused_output_image (mp.Image): 處理當下的圖格拷貝 (未使用)。
            timestamp_ms (int): 分析結果對應的時間戳與影格序號。
        """
        self.detection_result = result

    def run(self) -> None:
        """Worker 啟動方法，負責初始化鏡頭與模型並進入無窮迴圈讀取影像。

        進入迴圈後會即刻阻塞資源專注於截取 CV2 繪圖流，直到程式被 SIGTERM 中斷，
        或串流讀取錯誤超過設定的最大容忍次數。
        """
        logger.info(f"[{self.cam_id}] Starting FatigueDetector for URL: {self.stream_url}")

        # 1. 初始化模型設定與模型加載
        # 設定模型為即時影像流模式 (LIVE_STREAM)，並綁定非同步回呼函式 (_save_result)
        base_options = python.BaseOptions(model_asset_path=self.model_asset_path)
        options = vision.FaceLandmarkerOptions(
            base_options=base_options,
            running_mode=vision.RunningMode.LIVE_STREAM,
            num_faces=1,
            min_face_detection_confidence=0.5,
            min_face_presence_confidence=0.5,
            min_tracking_confidence=0.5,
            output_face_blendshapes=True,
            result_callback=self._save_result,
        )

        # 2. 連線至串流網址 (ESP32-CAM)
        cap = cv2.VideoCapture(self.stream_url)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        # Timeout error count
        error_count = 0
        frame_count = 0

        with vision.FaceLandmarker.create_from_options(options) as detector:
            while self.is_running and cap.isOpened():
                # 3. 讀取影格並檢查失敗狀態
                # 若連續讀取不到畫面，累計錯誤次數；一旦超過 yaml 設定的最大容忍值 (max_read_errors)，將主動跳出而結束這條 Worker。
                success, image = cap.read()
                if not success:
                    error_count += 1
                    logger.warning(
                        f"[{self.cam_id}] Cannot read frame. Errs: {error_count}/{self.max_read_errors}"
                    )
                    if error_count > self.max_read_errors:
                        logger.error(f"[{self.cam_id}] Lost video stream. Stopping worker.")
                        break
                    time.sleep(0.5)  # Wait a bit before retrying
                    continue

                error_count = 0  # reset on success
                frame_count += 1

                # if frame_count % 30 == 0:
                #     face_found = bool(
                #         self.detection_result and self.detection_result.face_blendshapes
                #     )
                # logger.debug(
                #     f"[{self.cam_id}] Processed {frame_count} frames. Face found: {face_found}"
                # )

                # 4. 前處理並分析封包
                # OpenCV 預設為 BGR，MediaPipe 需要 RGB。並建立時間戳 (timestamp_ms) 讓模型做為時間序參考。
                image = cv2.flip(image, 1)
                rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_image)

                # 計算時間戳傳送給 MediaPipe
                timestamp_ms = int(time.time_ns() / 1_000_000)
                try:
                    detector.detect_async(mp_image, timestamp_ms)
                except Exception as e:
                    logger.error(f"[{self.cam_id}] Detect error: {e}")
                    continue

                # 分析結果
                self._analyze_and_publish()

        logger.info(f"[{self.cam_id}] FatigueDetector stopped.")
        cap.release()
        cv2.destroyAllWindows()

    def _update_state(self, active_state: str, now: float, confidence: float = 1.0) -> None:
        """統一更新狀態計時器，並過濾推播頻率與門檻秒數機制。

        依據傳入的暫態狀態 (active_state)，決定是否持續加總時間，
        並比對我們在 config 中的 timeout 秒數來晉升為主狀態與觸發廣播。

        Args:
            active_state (str): 這一幀偵測到的最新暫態 (例如 normal, sleeping, yawning)。
            now (float): 當下的 UTC 時間戳 (秒)。
            confidence (float, optional): 此狀態的信心度分數或變量分數，預設 1.0。
        """
        for state in self.state_timers:
            if state != active_state:
                self.state_timers[state] = 0.0

        if self.state_timers[active_state] == 0.0:
            self.state_timers[active_state] = now

        elapsed = now - self.state_timers[active_state]

        target_code = 10  # 預設 Normal，但需達緩衝秒數才發布
        if active_state == "no_face" and elapsed >= self.no_face_timeout:
            target_code = 20
        elif active_state == "sleeping" and elapsed >= self.sleep_timeout:
            target_code = 21
        elif active_state == "yawning" and elapsed >= self.yawn_timeout:
            target_code = 22

        if active_state == "normal":
            # Normal 也需持續達到 normal_timeout 秒才正式發布，避免瞬間觸發恢復
            if elapsed < self.normal_timeout:
                return

        if (
            target_code != self.current_published_code
            or (now - self.last_publish_time) > self.publish_interval
        ):
            state_name = self.status_mapping.get(target_code, "Unknown")
            message = {
                "task_id": self.task_id,
                "cam_id": self.cam_id,
                "user_id": self.user_id,
                "target_device": self.target_esp32_id,
                "event_type": target_code,
                "event_name": state_name,
                "confidence": round(confidence, 3),
                "timestamp": now,
            }
            try:
                # 透過 Django Channels Layer，將當前疲勞狀態事件廣播至使用者的專屬頻道，
                # 供對應的 WebSocket 消費者取用即時推送給前端
                self.async_to_sync(self.channel_layer.group_send)(
                    self.pub_channel,
                    {
                        "type": "cam_result",
                        "data": message,
                    },
                )
                logger.debug(
                    f"[{self.cam_id}] Published {state_name} (Code: {target_code}) to {self.pub_channel}"
                )
                self.current_published_code = target_code
                self.last_publish_time = now
            except Exception as e:
                logger.error(f"[{self.cam_id}] Channels group_send error: {e}")

    def _analyze_and_publish(self) -> None:
        """比對暫存的偵測結果，萃取特徵數值並計算疲勞指標。

        將 face_blendshapes 轉換為兩眼閉合及嘴部的開合分數，
        完成計算後即時驅動 _update_state 來紀錄時間閥值。

        NOTE: 在靜止場景下，MediaPipe LIVE_STREAM 的追蹤可能短暫失敗並回傳空結果，
        因此設有 `_no_face_frame_buffer` 連續幀緩衝，避免立即進入 no_face 計時。
        """
        now = time.time()

        # 1. 找不到人臉或無法解析特徵
        if not self.detection_result or not self.detection_result.face_blendshapes:
            self._no_face_streak += 1

            # HACK: MediaPipe 在靜止場景下可能短暫失去追蹤，需連續達到緩衝幀數才視為真正「無人臉」
            if self._no_face_streak < self._no_face_frame_buffer:
                logger.debug(
                    "[%s] 連續第 %d 幀未偵測到人臉 (緩衝中 %d/%d)",
                    self.cam_id,
                    self._no_face_streak,
                    self._no_face_streak,
                    self._no_face_frame_buffer,
                )
                return

            self._update_state("no_face", now, confidence=0.0)
            return

        # 偵測到人臉，立即重置連續計數器
        self._no_face_streak = 0

        # 2. 轉換 MediaPipe 陣列為易於讀取的字典格式
        blendshapes = self.detection_result.face_blendshapes[0]
        shapes_dict = {cat.category_name: cat.score for cat in blendshapes}

        # 3. 擷取核心特徵指標 (雙眼閉合度與張嘴極限值)
        left_blink = shapes_dict.get("eyeBlinkLeft", 0.0)
        right_blink = shapes_dict.get("eyeBlinkRight", 0.0)
        jaw_open = shapes_dict.get("jawOpen", 0.0)

        # 取雙眼閉合平均值，以及兩眼張開度差值以判斷是否僅是「單眼眨眼 (Wink)」
        avg_blink = (left_blink + right_blink) / 2.0
        eye_diff = abs(left_blink - right_blink)

        # 4. 判定與分類演算法
        # 優先判定張嘴打哈欠，因為這個動作比較大且特徵鮮明。
        if jaw_open > self.JAW_THRESHOLD:
            self._update_state("yawning", now, confidence=jaw_open)
        # 若非打哈欠，且雙眼閉合度超越門檻，且排除了單眼眨眼的誤判，則判定為睡覺。
        elif avg_blink > self.BLINK_THRESHOLD and eye_diff < self.WINK_THRESHOLD:
            self._update_state("sleeping", now, confidence=avg_blink)
        # 不滿足上述任何異常條件，歸類為一般狀態
        else:
            self._update_state("normal", now, confidence=1.0)


def run_worker_process(kwargs_dict: dict[str, Any]) -> None:
    """輔助函式: 用作 multiprocessing.Process 的 target。

    用以打包傳入的變數，實例化 FatigueDetector 物件並進入執行。

    Args:
        kwargs_dict (dict[str, Any]): 包含各種組態設定與參數的整合字典。
    """
    try:
        import os

        import django
        from django.conf import settings

        # 確保子程序持有 Django 配置，以利 channel_layer 順利執行
        os.environ.setdefault("DJANGO_SETTINGS_MODULE", "smart_pomodoro.settings")
        if not settings.configured:
            django.setup()

        worker = FatigueDetector(**kwargs_dict)
        worker.run()
    except KeyboardInterrupt:
        pass
    except Exception as e:
        logger.exception(f"Worker process encountered error: {e}")
