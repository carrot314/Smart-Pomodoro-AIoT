# Common 應用 (通用基礎工具集)

`common` 應用是整個專案的**基礎工具庫**。它的設計理念是「無狀態、高通用、零耦合」。該應用不包含任何數據庫模型 (Models)，專注於提供 Django REST Framework (DRF) 的全局擴展和開發工具。

通過整合 `common`，您可以快速實現全站 API 響應格式的標準化，並以極低的代碼成本生成專業級的 OpenAPI (Swagger) 交互式文檔。

---

## 1. 核心組件詳解

### 1.1 標準化 JSON 渲染器 (`renderers.py`)

在前後端分離的開發模式中，統一的響應格式是通訊的基礎。`CustomJSONRenderer` 解決了傳統 DRF 響應中狀態碼分散在 Header 中的問題。

*   **組件名**: `CustomJSONRenderer`
*   **核心邏輯**:
    *   攔截 DRF 的渲染流程。
    *   從 `renderer_context` 提取當前響應的 `status_code`。
    *   **數據安全**: 使用 `dict(data)` 創建數據副本，防止直接修改原始數據對象引發的副作用。
    *   **自動注入**: 如果返回數據是字典且不包含 `code` 鍵，自動注入 `code` 字段。
*   **輸出示例**:
    ```json
    {
        "id": 1,
        "name": "example",
        "code": 200
    }
    ```

### 1.2 文檔自動化工具鏈 (`my_extend_schema.py`)

基於 `drf-spectacular` 封裝的高級裝飾器，旨在解決 `extend_schema` 重複代碼過多的問題，實現「一行代碼定義文檔」。

#### 關鍵裝飾器清單：

1.  **`get_list_extend_schema`**:
    *   **用途**: 用於分頁列表接口。
    *   **特性**: 自動注入 `page`、`page_size` 和 `ordering` 查詢參數；封裝標準分頁結構（`count`, `next`, `previous`, `results`）。
2.  **`create_object_extend_schema`**:
    *   **用途**: 用於 POST 創建接口。
    *   **特性**: 支援 `upload=True`（自動切換為 `multipart/form-data` 模式），預定義 201 成功和 400/403 錯誤範例。
3.  **`get_details_extend_schema`**:
    *   **用途**: 用於獲取單一對象詳細信息。
    *   **特性**: 自動定義路徑參數（如 `user_id` 或 `pk`）及其類型。
4.  **`update_object_extend_schema`**:
    *   **用途**: 用於 PUT/PATCH 更新接口。
5.  **`delete_object_extend_schema`**:
    *   **用途**: 用於單一物件的刪除/註銷接口（支持軟刪除描述）。
6.  **`delete_list_extend_schema`**:
    *   **用途**: 用於批次刪除接口。
    *   **特性**: 定義權限校驗與批次操作的響應範例。
7.  **`check_is_active_extend_schema`**:
    *   **用途**: 用於檢查資源可用性或啟用狀態（如檢查特定 ID 是否處於活躍狀態）。

---

## 2. 整合指南

### 第一步：環境準備
確保您的專案已安裝必要套件：
```bash
uv add djangorestframework drf-spectacular
```

### 第二步：註冊應用
在 `settings.py` 中添加：
```python
INSTALLED_APPS = [
    # ...
    'common.apps.CommonConfig',
]
```

### 第三步：全局響應格式化
配置 DRF 渲染器。**注意：`CustomJSONRenderer` 必須位於首位。**
```python
REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": [
        'common.renderers.CustomJSONRenderer',
        'rest_framework.renderers.JSONRenderer',
    ],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
}
```

### 第四步：自動化文檔配置
配置 `drf-spectacular` 以識別封裝的 Schema：
```python
SPECTACULAR_SETTINGS = {
    "TITLE": "您的專案 API",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}
```

---

## 3. 代碼範例

### 在 Views 中使用文檔裝飾器

```python
from rest_framework.views import APIView
from common.my_extend_schema import get_list_extend_schema, create_object_extend_schema
from .serializers import MySerializer

class MyAPIView(APIView):
    # 定義列表文檔
    @get_list_extend_schema(
        view_obj="資產項", 
        response_serializer=MySerializer(many=True),
        ordering_fields=["created_at", "id"]
    )
    def get(self, request):
        # 您的邏輯...
        pass

    # 定義創建文檔（含文件上傳）
    @create_object_extend_schema(
        view_obj="資產項",
        request_serializer=MySerializer,
        response_serializer=MySerializer,
        upload=True
    )
    def post(self, request):
        # 您的邏輯...
        pass
```

---

## 4. 注意事項

*   **無遷移需求**: 本應用不含任何數據模型，`models.py` 為空，無需執行 `makemigrations` 或 `migrate`。
*   **Schema 類型**: 使用 `get_details_extend_schema` 等裝飾器時，請確保 `key` 參數的類型（如 `str` 或 `int`）與路由配置一致。
