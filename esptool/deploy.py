import os
import shutil
import subprocess
import tempfile

# --- 設定區 ---
SRC_DIR = "../firmware_esp"  # 你的程式碼來源資料夾
EXCLUDE_EXTS = {".md"}  # 要過濾掉的副檔名
IGNORE_PATTERNS = [".git", "__pycache__", ".vscode", ".DS_Store"]
# --------------


def deploy():
    if not os.path.exists(SRC_DIR):
        print(f"❌ 錯誤: 找不到來源目錄 {SRC_DIR}")
        return

    with tempfile.TemporaryDirectory() as tmpdir:
        print("🔍 正在過濾檔案並準備上傳...")

        def ignore_files(dir, files):
            return [
                f
                for f in files
                if any(f.endswith(ext) for ext in EXCLUDE_EXTS) or f in IGNORE_PATTERNS
            ]

        dst_path = os.path.join(tmpdir, "to_upload")
        shutil.copytree(SRC_DIR, dst_path, ignore=ignore_files)

        print("🚀 正在同步並進入 REPL (按 Ctrl+] 退出)...")

        # --- 關鍵修正處 ---
        # 移除 capture_output=True, text=True
        # 讓 subprocess 直接使用系統的 stdin/stdout
        cmd = ["mpremote", "cp", "-r", f"{dst_path}/.", ":", "+", "soft-reset", "+", "repl"]

        try:
            # 直接執行，不攔截輸出
            subprocess.run(cmd)
        except KeyboardInterrupt:
            print("\n👋 已手動中斷。")
        except Exception as e:
            print(f"❌ 發生錯誤: {e}")


if __name__ == "__main__":
    deploy()
