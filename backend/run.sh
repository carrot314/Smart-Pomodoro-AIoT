#!/bin/bash

# 定義一個清理函數，當收到關閉訊號時執行
cleanup() {
    echo "收到關閉訊號，正在關閉所有服務..."
    kill $REDIS_PID
    # kill $SCRIPT_PID
    echo "所有服務已關閉！"
    exit
}

# 攔截 Ctrl+C (SIGINT) 和終止訊號 (SIGTERM)，並觸發 cleanup 函數
trap cleanup EXIT SIGINT SIGTERM

echo "正在啟動 Redis..."
# 在背景執行 Redis，並記錄它的 Process ID (PID)
redis-server --port 6379 &
REDIS_PID=$!

# echo "正在啟動獨立數據流腳本..."
# # 在背景執行腳本，並記錄 PID
# python your_independent_script.py &
# SCRIPT_PID=$!

echo "正在啟動 Django Channels (Daphne)..."
# 在前景執行 Django，這樣我們才能在終端機看到 log 並使用 Ctrl+C
uv run python manage.py runserver 0.0.0.0:8080