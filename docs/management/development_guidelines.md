# 開發規範指南

本文件定義了專案的開發規範，旨在確保代碼風格統一、可維護性高且協作順暢。所有貢獻者應遵循以下準則。

## 1. 命名規範 (Naming Conventions)

遵循 PEP 8 標準，確保命名清晰且具描述性。

| 項目 | 命名風格 | 範例 |
| :--- | :--- | :--- |
| **變數 (Variables)** | `snake_case` | `user_count`, `is_active` |
| **函數 (Functions)** | `snake_case` | `calculate_total()`, `fetch_data()` |
| **類別 (Classes)** | `PascalCase` | `UserProfile`, `DataProcessor` |
| **常數 (Constants)** | `UPPER_CASE` | `MAX_RETRIES`, `DEFAULT_TIMEOUT` |
| **模組 (Modules)** | `snake_case` | `utils.py`, `data_loader.py` |
| **私有成員 (Private)** | `_snake_case` | `_internal_helper()`, `_cache` |

## 2. 文檔規範 (Documentation Standards)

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

## 3. 型別註釋 (Type Hinting)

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

## 4. Git 提交策略 (Git Submission Strategy)

### 分支管理 (Branching)
- **主分支 (Main Branch)**: `main`，存放穩定的生產環境代碼。
- **個人分支 (Personal Branch)**: 開發者在自己的分支上進行開發（例如 `<user>/<feature>`），完成後發起 PR 合併至 `main`。

### Pull Request (PR) 流程
1.  從 `main` 或 `dev` 分支建立新的功能/修復分支。
2.  完成開發後，發起 Pull Request (PR) 請求合併至目標分支。
3.  PR 標題應清晰描述變更內容 (參考 Commit Message 規範)。
4.  經團隊成員審閱 (Code Review) 並通過測試後，方可合併。
