import gc
import sys

import uasyncio as asyncio
import ubinascii
import ujson
import uos
from camera import Camera, FrameSize, PixelFormat
from libs.base_app import BaseApp


class MjpegApp(BaseApp):
    """MJPEG 串流伺服器

    負責管理相機硬體、啟動 HTTP MJPEG 伺服器，
    並透過隨機路徑提供安全的影像串流。
    """

    def __init__(self, manager):
        super().__init__(manager)
        self.name = "MJPEG"
        self.cam = Camera()

        # 串流安全路徑：生成 8 碼隨機 Hex 字串
        self.stream_path = ubinascii.hexlify(uos.urandom(4)).decode()
        self.stream_port = 80
        self.stream_delay_ms = 100  # 將根據設定檔動態調整

    async def on_background_loop(self):
        """初始化相機並啟動 MJPEG HTTP 伺服器"""
        self.log("背景任務啟動")

        # 讀取相機設定
        try:
            with open("config.json", "r") as f:
                config = ujson.load(f)
        except Exception:
            config = {}

        cam_config = config.get("camera", {})
        framesize_str = cam_config.get("framesize", "VGA")
        fb_count = cam_config.get("fb_count", 2)
        target_fps = cam_config.get("fps", 10)

        self.stream_delay_ms = int(1000 / target_fps) if target_fps > 0 else 100

        # 初始化相機
        try:
            f_value = getattr(FrameSize, framesize_str)
            self.cam.reconfigure(
                frame_size=f_value,
                fb_count=fb_count,
                pixel_format=PixelFormat.JPEG,
            )
            self.log(f"相機就緒 -> 解析度: {framesize_str}, 安全路徑: {self.stream_path}")
        except Exception as e:
            self.log(f"相機初始化失敗: {e}")
            return

        # 啟動 HTTP 伺服器
        server = await asyncio.start_server(
            self._mjpeg_handler, "0.0.0.0", self.stream_port
        )
        self.log(f"MJPEG 伺服器已啟動於 Port {self.stream_port}")

        # 常駐
        while True:
            await asyncio.sleep(3600)

    async def _mjpeg_handler(self, reader, writer):
        """處理 HTTP 連線，推播 MJPEG 影像串流

        Args:
            reader: asyncio StreamReader
            writer: asyncio StreamWriter
        """
        try:
            req = await reader.readline()
            if not req:
                await writer.aclose()
                return

            req_str = req.decode("utf-8").strip()

            # 安全防護：只回應隨機路徑
            if self.stream_path not in req_str:
                writer.write(b"HTTP/1.1 404 Not Found\r\n\r\n")
                await writer.drain()
                await writer.aclose()
                return

            self.log("接受連線，開始推送串流")

            # MJPEG 專用 HTTP 標頭
            writer.write(b"HTTP/1.1 200 OK\r\n")
            writer.write(b"Content-Type: multipart/x-mixed-replace; boundary=frame\r\n")
            writer.write(b"Connection: close\r\n\r\n")
            await writer.drain()

            # 核心迴圈：不斷拍照並推送
            while True:
                raw_img = self.cam.capture()
                if raw_img:
                    img_bytes = bytes(raw_img)
                    writer.write(b"--frame\r\n")
                    writer.write(b"Content-Type: image/jpeg\r\n")
                    writer.write(f"Content-Length: {len(img_bytes)}\r\n\r\n".encode())
                    await writer.drain()

                    writer.write(img_bytes)
                    writer.write(b"\r\n")
                    await writer.drain()

                await asyncio.sleep_ms(self.stream_delay_ms)
                gc.collect()

        except OSError:
            self.log("串流結束 (前端關閉連線)")
        except Exception as e:
            self.log(f"串流異常: {e}")
            sys.print_exception(e)
        finally:
            await writer.aclose()

    async def on_stop(self):
        """停止時釋放相機資源"""
        try:
            self.cam.deinit()
            self.log("相機資源已釋放")
        except Exception:
            pass
