import os
import shutil
import subprocess
import tempfile

# --- 設定區 ---
SRC_DIR = "../firmware_esp"  # 你的程式碼來源資料夾
EXCLUDE_EXTS = {".md"}  # 完全不過濾、不上傳的副檔名
IGNORE_PATTERNS = [".git", "__pycache__", ".vscode", ".DS_Store"]

# ⚠️ 保持為純文字 .py 的檔案與資料夾 (不上傳 .mpy)
DO_NOT_COMPILE_FILES = ["boot.py", "main.py"]
DO_NOT_COMPILE_DIRS = ["async_websocket_client"]
# DO_NOT_COMPILE_DIRS = []
# --------------


def compile_to_mpy(target_dir):
    """走訪目錄，將 .py 檔案編譯為 .mpy，並刪除原始 .py 檔案"""
    print("⚙️ 正在編譯 .py 檔案為 .mpy...")

    for root, dirs, files in os.walk(target_dir):
        # 關鍵修改：排除特定的資料夾，不要進入編譯
        for ignored_dir in DO_NOT_COMPILE_DIRS:
            if ignored_dir in dirs:
                dirs.remove(ignored_dir)  # 將其從走訪清單移除
                print(f"  ⏭️ 跳過編譯 (保留 .py): 資料夾 [{ignored_dir}]")

        for file in files:
            if file.endswith(".py") and file not in DO_NOT_COMPILE_FILES:
                py_path = os.path.join(root, file)

                try:
                    # 執行 mpy-cross 進行編譯
                    result = subprocess.run(
                        ["mpy-cross", py_path],
                        check=True,
                        capture_output=True,
                        text=True,
                    )

                    # 編譯成功後，刪除原本的 .py 檔案，避免重複上傳
                    os.remove(py_path)
                    print(f"  ✅ 已編譯: {file} -> {file.replace('.py', '.mpy')}")

                except subprocess.CalledProcessError as e:
                    print(f"  ❌ 編譯失敗 ({file}):\n{e.stderr}")
                    return False
                except FileNotFoundError:
                    print("\n  ❌ 錯誤: 系統找不到 `mpy-cross` 指令！")
                    print("  👉 請確保已在 uv 環境中安裝: uv pip install mpy-cross")
                    return False
    return True


def deploy():
    if not os.path.exists(SRC_DIR):
        print(f"❌ 錯誤: 找不到來源目錄 {SRC_DIR}")
        return

    with tempfile.TemporaryDirectory() as tmpdir:
        print("🔍 正在過濾檔案並準備...")

        def ignore_files(dir, files):
            return [
                f
                for f in files
                if any(f.endswith(ext) for ext in EXCLUDE_EXTS) or f in IGNORE_PATTERNS
            ]

        dst_path = os.path.join(tmpdir, "to_upload")
        # 1. 將程式碼複製到暫存區
        shutil.copytree(SRC_DIR, dst_path, ignore=ignore_files)

        # 2. 在暫存區內進行 mpy 轉換
        if not compile_to_mpy(dst_path):
            print("⚠️ 編譯步驟發生錯誤，已終止上傳程序。")
            return

        # 3. 執行 mpremote 同步
        print("\n🚀 正在同步至開發板並進入 REPL (按 Ctrl+] 退出)...")
        cmd = [
            "mpremote",
            "cp",
            "-r",
            f"{dst_path}/.",
            ":",
            "+",
            "soft-reset",
            "+",
            "repl",
        ]

        try:
            subprocess.run(cmd)
        except KeyboardInterrupt:
            print("\n👋 已手動中斷。")
        except Exception as e:
            print(f"❌ 發生錯誤: {e}")


if __name__ == "__main__":
    deploy()
