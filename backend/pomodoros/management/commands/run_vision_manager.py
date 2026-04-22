import asyncio
import logging
import multiprocessing
import os
import signal
from pathlib import Path
from typing import Any

import redis.exceptions
import yaml
from channels.layers import get_channel_layer
from django.core.management.base import BaseCommand

from vision_utils.fatigue_detector import run_worker_process

# 專案根目錄，供下方讀取 yaml 與載入模型路徑使用
BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent.parent


logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger(__name__)


class Command(BaseCommand):
    """Vision Worker Manager 核心管理指令類別。

    改寫為全異步 Channels 事件驅動的伺服器。
    動態傾聽 vision_manager_events 群組以啟動相應的疲勞分析器 (FatigueDetector)。
    """

    help = (
        "Starts the Vision Worker Manager to dynamically spawn OpenCV processes "
        "via Django Channels."
    )

    def handle(self, *args: Any, **options: Any) -> None:
        """進入點：啟動異步主迴圈。

        使用新的進程群組 (setsid) 確保子孫進程都在同一個群組內，
        以便在關閉時可以用 os.killpg 一次清除全部孫進程。
        """
        # 讓本進程成為一個全新的進程群組 Leader，
        # 這樣 run.sh 就能用 kill -- -PGID 殺掉所有孫進程
        if os.name != "nt":
            try:
                os.setsid()
            except OSError:
                pass  # 若已是 group leader 則忽略

        self.stdout.write(self.style.SUCCESS("Starting Async Vision Worker Manager..."))
        try:
            asyncio.run(self.run_async())
        except (KeyboardInterrupt, asyncio.CancelledError):
            self.stdout.write(
                self.style.WARNING("\nManager correctly shut down via Graceful Exit.")
            )
        except redis.exceptions.ConnectionError as e:
            self.stdout.write(
                self.style.WARNING(f"\nManager shut down (Redis connection closed: {e}).")
            )

    async def run_async(self) -> None:
        """非同步的主事件迴圈。

        在 asyncio 事件迴圈內註冊 SIGTERM handler，將 SIGTERM 轉換為
        取消目前 Task 的操作，確保 finally 子進程清理邏輯一定被執行。
        """
        channel_layer = get_channel_layer()
        if channel_layer is None:
            self.stdout.write(self.style.ERROR("Django Channels Layer is not configured properly."))
            return

        # 在 asyncio event loop 中掛載 SIGTERM handler (僅限非 Windows)
        # 當 run.sh 對此進程發 SIGTERM 時，取消目前的 asyncio Task
        if os.name != "nt":
            loop = asyncio.get_running_loop()
            current_task = asyncio.current_task()

            def _handle_sigterm() -> None:
                logger.info("Vision Manager: received SIGTERM, initiating graceful shutdown...")
                if current_task and not current_task.done():
                    current_task.cancel()

            try:
                loop.add_signal_handler(signal.SIGTERM, _handle_sigterm)
            except NotImplementedError:
                # Windows 的 ProactorEventLoop 或部分環境不支援
                pass

        manager_channel_name = await channel_layer.new_channel()
        await channel_layer.group_add("vision_manager_events", manager_channel_name)

        self.stdout.write(self.style.SUCCESS("Listening to vision_manager_events..."))

        # Broadcast to all connected devices to resend their stream info if valid
        await channel_layer.group_send("device_status_clients", {"type": "vision_manager_started"})

        active_workers: dict[str, dict[str, Any]] = {}

        try:
            while True:
                # 採用等候超時機制，以便有空檔確認 MultiProcessing 的健康狀態
                try:
                    message = await asyncio.wait_for(
                        channel_layer.receive(manager_channel_name), timeout=3.0
                    )
                except TimeoutError:
                    message = None

                if message and message.get("type") == "vision_manager_event":
                    action = message.get("action")
                    cam_id = message.get("cam_id")

                    if action == "register" and cam_id:
                        task_data = message.get("data", {})
                        if stream_url := task_data.get("stream_url"):
                            self._process_register(active_workers, cam_id, stream_url, task_data)

                    elif action == "unregister" and cam_id:
                        self.stdout.write(
                            self.style.WARNING(
                                f"[{cam_id}] Received unregister event. Stopping worker."
                            )
                        )
                        self._stop_worker(active_workers, cam_id)

                # Health Check: 重啟崩潰的子程序
                for cam_id, worker_info in list(active_workers.items()):
                    p = worker_info["process"]
                    if not p.is_alive():
                        self.stdout.write(
                            self.style.WARNING(
                                f"[{cam_id}] Worker died unexpectedly. Restarting..."
                            )
                        )
                        self._stop_worker(active_workers, cam_id)
                        # Re-register using saved state
                        self._process_register(
                            active_workers,
                            cam_id,
                            worker_info["stream_url"],
                            worker_info["task_data"],
                        )

        finally:
            self.stdout.write(self.style.WARNING("Shutting down workers..."))
            for cam_id in list(active_workers.keys()):
                self._stop_worker(active_workers, cam_id)

    def _process_register(
        self,
        active_workers: dict[str, dict[str, Any]],
        cam_id: str,
        stream_url: str,
        task_data: dict[str, Any],
    ) -> None:
        """啟動或重啟單一攝影機的分析器。"""
        if cam_id in active_workers:
            if active_workers[cam_id]["stream_url"] == stream_url:
                # Duplicate event, ignore
                return
            else:
                self.stdout.write(f"[{cam_id}] Stream URL changed. Restarting worker.")
                self._stop_worker(active_workers, cam_id)

        self.stdout.write(
            self.style.SUCCESS(f"[{cam_id}] Starting new worker for URL: {stream_url}")
        )

        config = {}
        config_path = BASE_DIR / "backend" / "vision_config.yaml"
        try:
            if config_path.exists():
                with open(config_path, encoding="utf-8") as f:
                    config = yaml.safe_load(f)
                    print(config)
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Failed to load vision_config.yaml: {e}"))
            print(f"Failed to load vision_config.yaml: {e}")

        m_path = config.get("model_asset_path", "models/face_landmarker.task")

        kwargs_dict = {
            "task_id": task_data.get("task_id", f"task_{cam_id}"),
            "stream_url": stream_url,
            "user_id": task_data.get("user_id", "default_user"),
            "cam_id": cam_id,
            "target_esp32_id": task_data.get("target_esp32_id", ""),
            "model_asset_path": str(BASE_DIR / m_path),
            "config": config,
        }

        p = multiprocessing.Process(
            target=run_worker_process,
            args=(kwargs_dict,),
            name=f"Worker_{cam_id}",
        )
        p.start()
        active_workers[cam_id] = {
            "process": p,
            "stream_url": stream_url,
            "task_data": task_data,
        }

    def _stop_worker(self, active_workers: dict[str, dict[str, Any]], cam_id: str) -> None:
        """安全終止子程序。"""
        worker_info = active_workers.get(cam_id)
        if worker_info:
            p = worker_info["process"]
            if p.is_alive():
                p.terminate()
                p.join(timeout=2)
                if p.is_alive():
                    p.kill()
            del active_workers[cam_id]
