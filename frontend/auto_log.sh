#!/bin/sh

# 自動記錄 Git Commit 細節到 dev_commit_tracker.md (資料夾分層摺疊版)
TRACKER_FILE="frontend/dev_commit_tracker.md"

# 獲取最新 Commit 資訊
COMMIT_ID=$(git rev-parse --short HEAD)
COMMIT_DATE=$(git log -1 --format=%ai)
COMMIT_MSG=$(git log -1 --format=%s)

# 寫入第一層：Commit 摘要 (設為摺疊標題)
echo "<details style='margin-bottom: 10px; border: 1px solid #eee; padding: 10px; border-radius: 8px;'>" >> "$TRACKER_FILE"
echo "<summary><b>📅 $COMMIT_DATE</b> | 📝 $COMMIT_MSG</summary>" >> "$TRACKER_FILE"
echo "" >> "$TRACKER_FILE"
echo "- **Commit ID**: \`$COMMIT_ID\`" >> "$TRACKER_FILE"
echo "<div style='margin-top: 10px;'>" >> "$TRACKER_FILE"
echo "" >> "$TRACKER_FILE"

# 獲取修改的檔案清單並按資料夾排序
CHANGED_FILES=$(git diff-tree --no-commit-id --name-only -r HEAD | sort)

CURRENT_DIR=""

for file in $CHANGED_FILES; do
    # 排除追蹤檔本身
    if [ "$file" = "$TRACKER_FILE" ] || [ "$file" = "frontend/auto_log.sh" ]; then
        continue
    fi

    # 提取資料夾路徑
    DIR_NAME=$(dirname "$file")
    BASE_NAME=$(basename "$file")

    # 如果進入新資料夾，關閉舊資料夾標籤並開啟新的
    if [ "$DIR_NAME" != "$CURRENT_DIR" ]; then
        if [ "$CURRENT_DIR" != "" ]; then
            echo "    </details>" >> "$TRACKER_FILE"
        fi
        CURRENT_DIR="$DIR_NAME"
        echo "    <details style='margin-left: 20px; margin-bottom: 5px; border-left: 2px solid #ddd; padding-left: 10px;'>" >> "$TRACKER_FILE"
        echo "    <summary>📁 $DIR_NAME/</summary>" >> "$TRACKER_FILE"
    fi

    # 寫入檔案變動細節
    FILE_DIFF=$(git show -p --no-prefix HEAD -- "$file")
    
    echo "        <details style='margin-left: 20px; border-left: 1px dashed #ccc; padding-left: 10px;'>" >> "$TRACKER_FILE"
    echo "        <summary>📄 $BASE_NAME</summary>" >> "$TRACKER_FILE"
    echo "" >> "$TRACKER_FILE"
    echo "        \`\`\`diff" >> "$TRACKER_FILE"
    echo "$FILE_DIFF" >> "$TRACKER_FILE"
    echo "        \`\`\`" >> "$TRACKER_FILE"
    echo "        </details>" >> "$TRACKER_FILE"
done

# 關閉最後一個資料夾標籤
if [ "$CURRENT_DIR" != "" ]; then
    echo "    </details>" >> "$TRACKER_FILE"
fi

echo "</div>" >> "$TRACKER_FILE"
echo "</details>" >> "$TRACKER_FILE"
echo "" >> "$TRACKER_FILE"

echo "✅ 已自動記錄分層變動細節至 dev_commit_tracker.md"
