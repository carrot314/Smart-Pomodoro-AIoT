#!/bin/bash

# 防止 cleanup 被重複執行的旗標
CLEANED_UP=0

# 背景程序 PID (初始化為空)
REDIS_PID=""
MANAGER_PID=""
DJANGO_PID=""

# 安全終止單一程序的輔助函數
stop_process() {
    local pid=$1
    local name=$2
    if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
        echo "  正在終止 $name (PID: $pid)..."
        kill -TERM "$pid" 2>/dev/null
        # 等待最多 3 秒讓程序優雅關閉
        local count=0
        while kill -0 "$pid" 2>/dev/null && [ $count -lt 6 ]; do
            sleep 0.5
            count=$((count + 1))
        done
        # 如果還活著，強制殺掉
        if kill -0 "$pid" 2>/dev/null; then
            echo "  $name 未響應，強制終止..."
            kill -9 "$pid" 2>/dev/null
        fi
        wait "$pid" 2>/dev/null
    fi
}

# 定義一個清理函數，當收到關閉訊號時執行
cleanup() {
    # 防止重複執行 (SIGINT/SIGTERM 觸發一次 + EXIT 再觸發一次)
    if [ "$CLEANED_UP" -eq 1 ]; then
        return
    fi
    CLEANED_UP=1

    echo ""
    echo "收到關閉訊號，正在關閉所有服務..."

    # 按相依性反序關閉：Django -> Vision Manager (含孫進程) -> Redis
    stop_process "$DJANGO_PID" "Django Server"

    # Vision Manager 使用進程群組終止，確保所有 FatigueDetector 孫進程也被清除
    # Manager 在 Python 側呼叫了 os.setsid()，成為 PGID = MANAGER_PID 的群組 Leader
    if [ -n "$MANAGER_PID" ] && kill -0 "$MANAGER_PID" 2>/dev/null; then
        echo "  正在終止 Vision Worker Manager 與全部子進程 (PGID: $MANAGER_PID)..."
        # 先送 SIGTERM 讓 Manager 的 finally 區塊優雅清理
        kill -TERM "$MANAGER_PID" 2>/dev/null
        # 同時對整個進程群組發 SIGTERM，確保孫進程（FatigueDetector worker）也收到訊號
        kill -TERM -"$MANAGER_PID" 2>/dev/null
        # 等待最多 5 秒（OpenCV worker 需要較長的關閉時間）
        local count=0
        while kill -0 "$MANAGER_PID" 2>/dev/null && [ $count -lt 10 ]; do
            sleep 0.5
            count=$((count + 1))
        done
        # 如果還有殘留，對整個群組強制 SIGKILL
        if kill -0 "$MANAGER_PID" 2>/dev/null; then
            echo "  Vision Manager 群組未響應，強制終止整個進程群組..."
            kill -9 -"$MANAGER_PID" 2>/dev/null
        fi
        wait "$MANAGER_PID" 2>/dev/null
    fi

    stop_process "$REDIS_PID" "Redis Server"

    echo "所有服務已關閉！"
}

# 攔截 Ctrl+C (SIGINT) 和終止訊號 (SIGTERM)，以及腳本結束 (EXIT)
trap cleanup EXIT SIGINT SIGTERM

echo "正在啟動 Redis..."
# 在背景執行 Redis，並記錄它的 Process ID (PID)
redis-server --port 6379 &
REDIS_PID=$!

# echo "正在啟動 Vision Worker Manager (背景執行)..."
# uv run python manage.py run_vision_manager &
# MANAGER_PID=$!

echo "正在啟動 Django Channels (Daphne)..."
# 在背景執行 Django，使用 wait 等待讓 cleanup 能完整控制退出流程
uv run python manage.py runserver 0.0.0.0:8080 &
DJANGO_PID=$!

# 等待 Django 程序結束（Ctrl+C 會打斷 wait，並觸發 trap -> cleanup）
wait "$DJANGO_PID" 2>/dev/null