import os

import django

# 初始化 Django 環境
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "smart_pomodoro.settings")
django.setup()

import asyncio

from accounts.models import User
from channels.db import database_sync_to_async
from channels.testing import WebsocketCommunicator
from devices.models import Device

# from django.contrib.auth import get_user_model
from smart_pomodoro.asgi import application

# User = get_user_model()


@database_sync_to_async
def setup_test_data():
    """建立測試所需的使用者與設備，因為 ORM 的 get_or_create 若用到關聯模型，最好在 sync 函式內執行"""
    user, created = User.objects.get_or_create(
        username="ws_test_user", defaults={"email": "test@example.com"}
    )
    if created:
        user.set_password("password")
        user.save()

    device, _ = Device.objects.get_or_create(
        id="ws_test_001",
        defaults={
            "device_name": "測試用番茄鐘",
            "device_type": "pomodoro",
            "owner": user,
        },
    )
    return user, device


async def test_status():
    print("🚀 準備測試資料...")
    user, device = await setup_test_data()
    print(f"✅ 測試用戶已準備: {user.username}")
    print(f"✅ 測試設備已準備: {device.id} - {device.device_name}")

    # ===== 開始測試 WebSocket =====
    uri = f"/devices/ws/status/{device.id}/"
    print(f"\n🚀 開始測試 WebSocket 連線: {uri}")

    # 建立模擬連線客體
    communicator = WebsocketCommunicator(application, uri)

    # 等待連線
    connected, subprotocol = await communicator.connect()
    assert connected, "WebSocket 連線失敗！"
    print("✅ 連線成功！")

    try:
        # 1. 驗證連線第一時間主動下發的時間同步訊息
        response = await communicator.receive_json_from()
        print("\n📩 收到初始時間同步訊息:", response)
        assert response.get("status") == "alive", "未收到 alive 狀態"
        assert "datetime" in response, "未收到 datetime"

        # 2. 測試 ping/pong
        print("\n🚀 測試發送 Ping...")
        await communicator.send_json_to({"type": "ping"})
        response = await communicator.receive_json_from()
        print("📩 收到 Ping 回應:", response)
        assert response.get("type") == "pong", "Ping 未收到正常的 Pong 回應"

        # 3. 測試 pomodoro_started
        print("\n🚀 測試發送 pomodoro_started (設備要求建立番茄鐘紀錄)...")
        start_data = {
            "type": "pomodoro_started",
            "data": {
                "start_time": "2026-03-23T16:00:00+08:00",
                "summary": "專注測試任務",
                "tags": ["測試標籤1", "WS2"],
                "history": [{"time": 1710000000, "change": [0, 1], "msg": "Start"}],
            },
        }
        await communicator.send_json_to(start_data)
        response = await communicator.receive_json_from()
        print("📩 收到 started 回應:", response)
        assert (
            response.get("type") == "pomodoro_started_ack"
        ), "啟動失敗，回傳類型不是 ack"
        pomodoro_id = response.get("pomodoro_id")
        assert pomodoro_id is not None, "未回傳 pomodoro_id"
        print(f"✅ 成功建立番茄鐘紀錄，資料庫取得 ID: {pomodoro_id}")

        # 4. 測試 pomodoro_updated
        print("\n🚀 測試發送 pomodoro_updated (設備更新剛剛建立的番茄鐘)...")
        update_data = {
            "type": "pomodoro_updated",
            "pomodoro_id": pomodoro_id,
            "data": {
                "history": [
                    {"time": 1710000000, "change": [0, 1], "msg": "Start"},
                    {"time": 1710001500, "change": [1, 2], "msg": "Rest"},
                ],
                "is_completed": False,
            },
        }
        await communicator.send_json_to(update_data)
        response = await communicator.receive_json_from()
        print("📩 收到 updated 回應:", response)
        assert (
            response.get("type") == "pomodoro_updated_ack"
        ), "更新失敗，回傳類型不是 ack"
        assert response.get("status") == "success", "更新狀態不為 success"
        print("✅ 更新功能正常！")

        # 斷開連線
        await communicator.disconnect()
        print("\n🎉 所有 WebSocket 端點功能測試順利完成！連線已關閉。")

    except AssertionError as e:
        print(f"\n❌ 測試失敗: {e}")
    except Exception as e:
        print(f"\n❌ 發生未預期錯誤: {e}")
    finally:
        # 強制清理如果發生錯誤未斷開的連線
        try:
            await communicator.disconnect()
        except:
            pass


if __name__ == "__main__":
    asyncio.run(test_status())
