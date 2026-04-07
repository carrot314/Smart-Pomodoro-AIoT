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
