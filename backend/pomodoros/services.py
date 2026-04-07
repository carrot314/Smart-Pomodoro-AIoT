from typing import Any

from asgiref.sync import sync_to_async

from .models import Pomodoro
from .serializers import PomodoroCreateSerializer, PomodoroSerializer


# 1. 建立用的橋樑 (對應 ESP32 剛開始倒數)
def create_pomodoro_from_device(
    data: dict, user_instance, device_instance
) -> tuple[bool, dict[str, Any]]:
    """從裝置端建立番茄鐘紀錄。

    Args:
        data (dict): 番茄鐘資料。
        user_instance: 使用者實例。
        device_instance: 裝置實例。

    Returns:
        tuple[bool, dict[str, Any]]: (是否成功, 序列化資料或錯誤訊息)。
    """
    serializer = PomodoroCreateSerializer(data=data)
    if serializer.is_valid():
        serializer.save(user=user_instance, device=device_instance)
        return True, dict(serializer.data)
    return False, dict(serializer.errors)


# 2. 更新用的橋樑 (對應 ESP32 切換狀態，例如學習 -> 休息)
def update_pomodoro_from_device(
    pomodoro_id: int, data: dict, user_instance
) -> tuple[bool, dict[str, Any]]:
    """從裝置端更新番茄鐘紀錄。

    先確認該筆紀錄存在且歸屬於該用戶（防呆與安全機制），
    再以 partial=True 方式局部更新欄位。

    Args:
        pomodoro_id (int): 番茄鐘紀錄 ID。
        data (dict): 要更新的資料。
        user_instance: 使用者實例。

    Returns:
        tuple[bool, dict[str, Any]]: (是否成功, 序列化資料或錯誤訊息)。
    """
    try:
        instance = Pomodoro.objects.get(id=pomodoro_id, user=user_instance)
    except Pomodoro.DoesNotExist:
        return False, {"detail": "找不到該番茄鐘紀錄或無權限修改"}

    serializer = PomodoroSerializer(instance, data=data, partial=True)

    if serializer.is_valid():
        serializer.save()
        return True, dict(serializer.data)
    return False, dict(serializer.errors)


# ── Async 包裝（供 WebSocket Consumer 使用）──────────────────────


async def acreate_pomodoro_from_device(
    data: dict, user_instance, device_instance
) -> tuple[bool, dict[str, Any]]:
    """建立番茄鐘紀錄的異步包裝。

    將同步的 ``create_pomodoro_from_device`` 包裝為異步函式，
    供 WebSocket Consumer 直接 await 呼叫。

    Args:
        data (dict): 番茄鐘資料。
        user_instance: 使用者實例。
        device_instance: 裝置實例。

    Returns:
        tuple[bool, dict[str, Any]]: (是否成功, 序列化資料或錯誤訊息)。
    """
    return await sync_to_async(create_pomodoro_from_device)(
        data=data, user_instance=user_instance, device_instance=device_instance
    )


async def aupdate_pomodoro_from_device(
    pomodoro_id: int, data: dict, user_instance
) -> tuple[bool, dict[str, Any]]:
    """更新番茄鐘紀錄的異步包裝。

    將同步的 ``update_pomodoro_from_device`` 包裝為異步函式，
    供 WebSocket Consumer 直接 await 呼叫。

    Args:
        pomodoro_id (int): 番茄鐘紀錄 ID。
        data (dict): 要更新的資料。
        user_instance: 使用者實例。

    Returns:
        tuple[bool, dict[str, Any]]: (是否成功, 序列化資料或錯誤訊息)。
    """
    return await sync_to_async(update_pomodoro_from_device)(
        pomodoro_id=pomodoro_id, data=data, user_instance=user_instance
    )


# ── AI Vision Worker 橋樑 ─────────────────────────────────────


async def aregister_camera_stream(device_instance, content: dict[str, Any]) -> dict[str, Any]:
    """解析 ESP32 回傳的串流位址並通知 Vision Manager 啟動視訊處理。

    Args:
        device_instance: 註冊該相機的設備實例。
        content (dict[str, Any]): 從裝置收到的 WebSocket JSON 內容。

    Returns:
        dict[str, Any]: 組裝完畢並將交由 Manager 使用的任務資料 (task_data)。
    """
    from channels.layers import get_channel_layer

    ip = content.get("ip")
    port = content.get("port", 80)
    path = str(content.get("path", "")).lstrip("/")
    stream_url = f"http://{ip}:{port}/{path}"

    cam_id = str(device_instance.id)
    # TODO: 未來若允許自定義推播的目標 ESP32，在這裡查詢 Models 中關連的設備
    target_esp32_id = cam_id

    task_data = {
        "user_id": str(device_instance.owner_id),
        "cam_id": cam_id,
        "target_esp32_id": target_esp32_id,
        "stream_url": stream_url,
        "task_id": f"task_{cam_id}",
    }

    channel_layer = get_channel_layer()
    if channel_layer:
        await channel_layer.group_send(
            "vision_manager_events",
            {
                "type": "vision_manager_event",
                "action": "register",
                "cam_id": cam_id,
                "data": task_data,
            },
        )

    return task_data


async def aunregister_camera_stream(cam_id: str) -> None:
    """通知 Vision Manager 收回不再連線的相機資源。"""
    from channels.layers import get_channel_layer

    channel_layer = get_channel_layer()
    if channel_layer:
        await channel_layer.group_send(
            "vision_manager_events",
            {
                "type": "vision_manager_event",
                "action": "unregister",
                "cam_id": cam_id,
            },
        )


async def aprocess_camera_event(device_instance, event_data: dict[str, Any]) -> None:
    """依據 AI 傳回的狀態結果，執行相關的二次業務邏輯處理。

    Args:
        device_instance: 觸發此事件關聯的設備實例。
        event_data (dict[str, Any]): AI 解析出的結果數據。
    """
    event_code = event_data.get("event_type")

    # 二次邏輯實作區塊 (例如：寫入資料庫、扣減點數、中斷狀態)
    if event_code == 21:  # Sleeping
        # TODO: 新增一筆睡覺紀錄至番茄鐘的 interruption 中
        pass
    elif event_code == 22:  # Yawning
        pass
    elif event_code == 20:  # No Face
        pass
