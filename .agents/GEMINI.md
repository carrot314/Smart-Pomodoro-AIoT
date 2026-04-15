本專案一律使用 `uv` 進行套件管理
使用 `ruff` 和 `basedpyright` 進行代碼檢查與格式化

# 開發規範指南

本文件定義了專案的開發規範，旨在確保代碼風格統一、可維護性高且協作順暢。所有貢獻者應遵循以下準則。

## 一. 命名規範 (Naming Conventions)

所有 Python 代碼遵循 PEP 8 標準，確保命名清晰且具描述性。

| 項目                   | 命名風格      | 範例                                |
| :--------------------- | :------------ | :---------------------------------- |
| **變數 (Variables)**   | `snake_case`  | `user_count`, `is_active`           |
| **函數 (Functions)**   | `snake_case`  | `calculate_total()`, `fetch_data()` |
| **類別 (Classes)**     | `PascalCase`  | `UserProfile`, `DataProcessor`      |
| **常數 (Constants)**   | `UPPER_CASE`  | `MAX_RETRIES`, `DEFAULT_TIMEOUT`    |
| **模組 (Modules)**     | `snake_case`  | `utils.py`, `data_loader.py`        |
| **私有成員 (Private)** | `_snake_case` | `_internal_helper()`, `_cache`      |

## 二. 文檔規範 (Documentation Standards)

### Docstring 風格

所有 Python 代碼必須使用 **Google Style Docstring**。

- **語言**: 繁體中文 (Traditional Chinese)。
- **範圍**: 所有公開的模組、類別、方法及函數必須包含 Docstring。
- **內容**: 應包含功能簡述、參數說明 (`Args`)、返回值說明 (`Returns`) 及拋出異常說明 (`Raises`)。

**範例**:

```python
def calculate_area(length: float, width: float) -> float:
    """計算矩形的面積。

    Args:
        length (float): 矩形的長度。
        width (float): 矩形的寬度。

    Returns:
        float: 計算出的面積。

    Raises:
        ValueError: 如果長度或寬度為負數。
    """
    if length < 0 or width < 0:
        raise ValueError("Dimensions must be non-negative.")
    return length * width
```

## 三. 型別註釋 (Type Hinting)

為了提高代碼的可讀性與靜態分析能力，專案強制要求使用型別註釋。

- **強制範圍**: 所有函數參數與返回值。
- **工具**: 使用 Python 標準庫 `typing` 或 Python 3.10+ 的原生語法（如 `list[str]`, `str | None`）。
- **靜態檢查**: 代碼應能通過 `mypy` 或 `pyright` 的基本檢查。

**範例**:

```python
from typing import List, Optional

class User:
    def __init__(self, name: str, age: int) -> None:
        self.name: str = name
        self.age: int = age

    def get_display_name(self) -> str:
        return f"{self.name} ({self.age})"

def process_users(users: List[User]) -> None:
    for user in users:
        print(user.get_display_name())
```

## 四. 待辦事項與標註規範 (TODO Tree)
為了方便追蹤與管理代碼中的待辦事項、已知問題與架構構想，專案統一使用 **TODO Tree** (例如 VS Code 擴充套件) 進行標註管理。請在註解中依照以下情境使用對應的標籤：

## 標籤定義與使用情境

| 標籤 (Tags) | 說明與使用情境 |
| --- | --- |
| TODO | 待處理事項：尚未完成的功能或後續需要補充的代碼 |
| FIXME | 待修復：已知存在缺陷、邏輯不完美或效能不佳，需要回頭修正的代碼 |
| BUG / bug | 程式錯誤：標示明確的錯誤發生點 |
| HACK | 暫時性解法：不夠優雅、暫時妥協的 Workaround，未來應考慮重構 |
| XXX | 特別注意：提醒其他開發者此處代碼邏輯有潛在問題，或需要格外小心處理 |
| [ ] / [x] | 任務清單：用於標記多步驟任務狀態，[ ] 表示未完成，[x] 表示已完成 |
| NOTE / INFO | 資訊與筆記：提供背景資訊、特殊邏輯說明或重要的開發提示 |
| FUTURE | 未來擴充：代表預留的架構實作，或目前不急但未來計畫新增的功能 |
| IDEA | 新構想：對於架構設計、新點子或潛在優化方向的初步想法記錄 |