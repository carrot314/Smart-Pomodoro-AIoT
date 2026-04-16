import logging
from typing import Any

from asgiref.sync import sync_to_async

from .models import Pomodoro
from .serializers import PomodoroCreateSerializer, PomodoroSerializer

logger = logging.getLogger(__name__)

# ── Async 操作橋樑（供 WebSocket Consumer 使用）──────────────────────


@sync_to_async
def acreate_pomodoro(data: dict, user_instance) -> tuple[bool, Any]:
    """建立番茄鐘紀錄的異步函式。

    將資料驗證與關聯直接交由 PomodoroCreateSerializer 處理，
    避免在此處及外層進行多餘的手動資料庫檢索。

    Args:
        data (dict): 要建立的資料內容 (包含前端傳入的 device/camera ID)。
        user_instance: 使用者實例。

    Returns:
        tuple[bool, Any]: (是否成功, 若成功則為番茄鐘實例，否則為錯誤訊息字典)。
    """
    serializer = PomodoroCreateSerializer(data=data)
    if serializer.is_valid():
        instance = serializer.save(user=user_instance)
        return True, instance
    return False, dict(serializer.errors)


@sync_to_async
def aupdate_pomodoro(pomodoro_id: int, data: dict) -> tuple[bool, Any]:
    """更新番茄鐘紀錄的異步函式。

    【優化】：為了避免將 Django Model Instance 跨執行緒丟給背景的 Thread Pool
    導致 Lazy Loading 拋出 SynchronousOnlyOperation 錯誤，
    這裡改為接收 pomodoro_id，在同一個 Sync Thread 中完成查詢與更新。

    Args:
        pomodoro_id (int): 要更新的番茄鐘紀錄 ID。
        data (dict): 要更新的資料內容。

    Returns:
        tuple[bool, Any]: (是否成功, 若成功則為更新後的番茄鐘實例，否則為錯誤訊息字典)。
    """
    try:
        instance = Pomodoro.objects.get(id=pomodoro_id)
    except Pomodoro.DoesNotExist:
        return False, {"error": "找不到指定的番茄鐘紀錄"}

    serializer = PomodoroSerializer(instance, data=data, partial=True)
    if serializer.is_valid():
        updated_instance = serializer.save()
        return True, updated_instance
    return False, dict(serializer.errors)


# ── AI Vision Worker 橋樑 ─────────────────────────────────────


async def astart_vision_processing(device_instance) -> dict[str, Any] | None:
    """嘗試從快取讀取相機串流位址並通知 Vision Manager 啟動視訊處理。

    Args:
        device_instance: 註冊該相機的設備實例。

    Returns:
        dict[str, Any] | None: 若成功啟動則返回任務資料，若無快取資料則返回 None。
    """
    from channels.layers import get_channel_layer
    from django.core.cache import cache
    print(f"DEBUG: 啟動影像解析，設備: {device_instance}")
    cam_id = str(device_instance.id)
    cache_key = f"cam_stream_{cam_id}"

    # 從 Cache 讀取 devices 模組所註冊的相機資訊
    task_data = await cache.aget(cache_key)

    if not task_data:
        print(f"DEBUG: 無法為設備 {cam_id} 啟動影像解析，找不到對應的串流網址快取")
        return None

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


async def astop_vision_processing(cam_id: str) -> None:
    """通知 Vision Manager 停止指定相機的視訊分析。

    向 ``vision_manager_events`` 群組發送 ``unregister`` 事件，
    Vision Manager 收到後將終止對應的分析子程序。

    AI 分析的生命週期應與啟動它的番茄鐘任務綁定，
    因此在番茄鐘正常完成、手動停止或 WebSocket 斷線時均需呼叫此函式。

    Args:
        cam_id (str): 要停止分析的相機裝置 UUID 字串。
    """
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
        logger.info("已發送相機 [%s] 停止解析請求給 Vision Manager", cam_id)


async def aprocess_camera_event(device_instance, event_data: dict[str, Any]) -> None:
    """依據 AI 傳回的狀態結果，執行相關的二次業務邏輯處理。

    Args:
        device_instance: 觸發此事件關聯的設備實例。
        event_data (dict[str, Any]): AI 解析出的結果數據。
    """
    event_code = event_data.get("event_type")

    # 二次邏輯實作區塊 (例如：寫入資料庫全域統計、扣減點數等)
    if event_code == 21:  # Sleeping
        pass
    elif event_code == 22:  # Yawning
        pass
    elif event_code == 20:  # No Face
        pass
