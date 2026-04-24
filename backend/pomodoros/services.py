import logging
import time
from datetime import date
from typing import Any

from asgiref.sync import sync_to_async
from django.db import OperationalError

from .models import Pomodoro
from .serializers import PomodoroCreateSerializer, PomodoroSerializer

logger = logging.getLogger(__name__)


def _retry_on_db_locked(func, *args, max_retries: int = 3, base_delay: float = 0.5, **kwargs):
    """在 SQLite database is locked 時自動重試的輔助函式。

    SQLite 在 ASGI 多執行緒環境下容易發生鎖競爭，
    設定了 timeout=30 後通常已經足夠，此函式作為額外保障。

    Args:
        func: 要執行的函式。
        *args: 傳給 func 的位置參數。
        max_retries (int): 最大重試次數，預設 3 次。
        base_delay (float): 首次重試前等待秒數，每次倍増。
        **kwargs: 傳給 func 的命名參數。

    Returns:
        func 的回傳値。

    Raises:
        OperationalError: 若重試超達 max_retries 次後仍失敗，則拋出最後一次的異常。
    """
    for attempt in range(max_retries + 1):
        try:
            return func(*args, **kwargs)
        except OperationalError as exc:
            if "database is locked" not in str(exc) or attempt == max_retries:
                raise
            delay = base_delay * (2 ** attempt)
            logger.warning(
                "SQLite 被鎖定，第 %d 次重試，等待 %.1f 秒…", attempt + 1, delay
            )
            time.sleep(delay)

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


# ── 使用者生涯統計維護 ───────────────────────────────────────────


def update_user_stats(user_id: str, added_focus_minutes: float) -> None:
    """更新使用者的生涯統計欄位（同步版）。

    每當番茄鐘被成功完成（``is_completed=True``）時呼叫，負責維護：

    - ``total_focus_minutes``：累加本次的專注分鐘數
    - ``current_streak``：若今日（UTC+8）尚未完成過番茄鐘則 +1；若昨日無記錄則重置為 1
    - ``longest_streak``：若 current_streak 超過歷史最高則更新
    - ``last_completed_date``：更新為今日

    使用 ``select_for_update()`` 鎖定行記錄，避免並發時的競態條件。

    Args:
        user_id (str): 使用者的 user_id（主鍵）。
        added_focus_minutes (float): 本次要累加的專注分鐘數。
    """
    from django.db import transaction

    from accounts.models import User

    today = date.today()

    with transaction.atomic():
        user = User.objects.select_for_update().get(pk=user_id)

        # 累加總專注時長
        user.total_focus_minutes = round(user.total_focus_minutes + added_focus_minutes, 2)

        # 維護 streak
        last = user.last_completed_date
        if last is None or (today - last).days > 1:
            # 初次完成，或中斷超過一天 → 重置為 1
            user.current_streak = 1
        elif (today - last).days == 1:
            # 昨天有完成，今天繼續 → streak +1
            user.current_streak += 1
        # else: last == today，同一天重複完成，streak 不變

        # 更新歷史最高
        if user.current_streak > user.longest_streak:
            user.longest_streak = user.current_streak

        # 更新最後完成日期
        user.last_completed_date = today

        user.save(update_fields=[
            "total_focus_minutes",
            "current_streak",
            "longest_streak",
            "last_completed_date",
        ])
        logger.info(
            "使用者 [%s] 統計更新：+%.2f 分鐘，streak=%d，longest=%d",
            user_id, added_focus_minutes, user.current_streak, user.longest_streak,
        )


def rebuild_user_stats(user_id: str) -> dict:
    """從過往歷史資料重新計算並寫回使用者的全部生涯統計欄位。

    掃描該使用者所有 ``is_completed=True`` 的番茄鐘，從零重算：

    - ``total_focus_minutes``：所有完成番茄鐘的 ``focus_minutes`` 總和
    - ``last_completed_date``：最後一筆完成番茄鐘的日期
    - ``current_streak``：從今天往回數的連續有完成紀錄的天數
    - ``longest_streak``：歷史連續完成最高紀錄

    Args:
        user_id (str): 使用者的 user_id（主鍵）。

    Returns:
        dict: 重新計算後的統計結果，包含：
            - total_focus_minutes (float)
            - current_streak (int)
            - longest_streak (int)
            - last_completed_date (date | None)
            - rebuilt_count (int): 掃描的完成番茄鐘數量
    """
    from django.db import transaction

    from accounts.models import User

    from .history_utils import compute_stats

    completed_pomodoros = (
        Pomodoro.objects.filter(user_id=user_id, is_completed=True)
        .order_by("start_time")
    )

    total_focus = 0.0
    completed_dates: list[date] = []

    for p in completed_pomodoros:
        stats = compute_stats(p.history or [])
        total_focus += stats["focus_minutes"]
        if p.start_time:
            completed_dates.append(p.start_time.astimezone().date())

    # 去除重複日期並排序
    unique_dates = sorted(set(completed_dates))

    # 計算 longest_streak：掃描所有日期連續段
    longest = 0
    current = 0
    for i, d in enumerate(unique_dates):
        if i == 0 or (d - unique_dates[i - 1]).days == 1:
            current += 1
        else:
            current = 1
        longest = max(longest, current)

    # 計算 current_streak：從今天往回，找到連續的段
    today = date.today()
    current_streak = 0
    if unique_dates:
        last_date = unique_dates[-1]
        # 若最後一筆離今天超過一天，則 current_streak = 0
        if (today - last_date).days <= 1:
            # 從最後一筆向前數連續天
            current_streak = 1
            for i in range(len(unique_dates) - 1, 0, -1):
                if (unique_dates[i] - unique_dates[i - 1]).days == 1:
                    current_streak += 1
                else:
                    break

    last_completed_date = unique_dates[-1] if unique_dates else None

    def _write_to_db() -> None:
        with transaction.atomic():
            user = User.objects.select_for_update().get(pk=user_id)
            user.total_focus_minutes = round(total_focus, 2)
            user.current_streak = current_streak
            user.longest_streak = longest
            user.last_completed_date = last_completed_date
            user.save(update_fields=[
                "total_focus_minutes",
                "current_streak",
                "longest_streak",
                "last_completed_date",
            ])

    # NOTE: SQLite 在 ASGI 多執行緒下容易發生 database is locked，
    # 搭配 settings.py 的 timeout=30 後仍保留此 retry 作為額外保障
    _retry_on_db_locked(_write_to_db)

    result = {
        "total_focus_minutes": round(total_focus, 2),
        "current_streak": current_streak,
        "longest_streak": longest,
        "last_completed_date": last_completed_date.isoformat() if last_completed_date else None,
        "rebuilt_count": len(completed_pomodoros),
    }
    logger.info("使用者 [%s] 生涯統計重新計算完成：%s", user_id, result)
    return result
