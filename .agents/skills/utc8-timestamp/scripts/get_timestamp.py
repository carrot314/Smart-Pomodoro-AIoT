from datetime import datetime, timedelta, timezone


def get_utc8_timestamp():
    """獲取 UTC+8 (Asia/Taipei) 時間戳，格式為 YYYYMMDD_HHmmss。"""
    tz = timezone(timedelta(hours=8))
    return datetime.now(tz).strftime("%Y%m%d_%H%M%S")


if __name__ == "__main__":
    print(get_utc8_timestamp())
