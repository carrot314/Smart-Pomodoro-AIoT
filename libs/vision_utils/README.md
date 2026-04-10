# Vision Utils (視訊處理與疲勞分析模組)

`vision_utils` 是專案中負責獨立執行 **MediaPipe AI 疲勞偵測** 的核心服務元件。該模組主要處理大量 OpenCV 影像張量運算與人臉五官追蹤，為避免高計算負載阻塞或拖慢 Django 負責通訊的主進程，本模組被設計為高度解耦的多進程 Worker 腳本。

## 🧠 核心技術與功能

1. **多進程影像處理 (Multiprocessing Video Capture)**
   - 使用 OpenCV (`cv2.VideoCapture`) 即時讀取網絡攝影機或 HTTP MJPEG 連續串流影像（例如來自於 ESP32-CAM 傳送的串流通道）。
   - 整合 TensorFlow Lite 與 Google MediaPipe 的 `FaceLandmarker` 獲取高精度的面部地標與微表情資料集 (`face_blendshapes`)。
2. **即時疲勞防呆判定 (Fatigue Tracker)**
   - **狀態數字代碼轉接**: 
     - **`10`**: 正常 (Normal)
     - **`20`**: 找不到人臉或偏離鏡頭 (No Face)
     - **`21`**: 睡覺或長期閉眼 (Sleeping) - *雙眼平均閉合分數超過閾值*
     - **`22`**: 打哈欠 (Yawning) - *張開下巴分數超過閾值*
   - **超時計時防呆機制**: 為了防止使用者因為眨眨眼而被誤判為「睡覺」，Worker 利用了連續計時器機制。狀態必須穩穩滿足持續一定以上的「超時觸發時間 (`timeout`)」才會確認轉換並外傳代碼，若在途中重新張開眼睛，計時器則歸零重算。
3. **異步無縫通訊 (Redis Pub/Sub)**
   - Worker 不涉入任何繁重複雜的封包對接，僅將 JSON 結果直接推播至 Redis 的獨佔頻道 `cam_result_<user_id>` 完成交接，達成徹底元件解構。

## ⚙️ 參數設定與調整

所有模組運行與判定相關的細節已經完全配置化。請至 `backend/vision_config.yaml` 根目錄檔案中去調整：
- MediaPipe 模型檔案加載位置 (`model_asset_path`)
- 各項異常超時的倒數秒數 (`timeouts`)
- 各項表情動作的靈敏度門檻 (`thresholds`)

## 📦 模組調用方式

可藉由引用打包好的封裝模組，把字典帶入使用 Python 子進程機制：
```python
from libs.vision_utils.src.vision_utils.fatigue_detector import run_worker_process

kwargs_dict = {
    # ...各項參數
    "config": config_dict # yaml 內的資料
}

multiprocessing.Process(target=run_worker_process, args=(kwargs_dict,))
```
> 目前主專案皆由 `backend/devices/management/commands/run_vision_manager.py` 作為 Manager 來動態分配與調用。
