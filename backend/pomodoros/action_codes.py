"""番茄鐘操作代碼定義

統一定義所有 history msg 中使用的操作代號，
供 consumers、history_utils 等模組共用。

格式規範：
- 1xx：用戶手動操作
- 2xx：AI Worker 自動操作
"""


class ActionCode:
    """操作代碼定義

    所有 history ``msg`` 欄位的代號均由此類別定義。
    ``msg`` 儲存格式為 ``[代號]用戶備注``，
    代號說明文字（action_name）由 :meth:`get_name` 查表生成，不存入 msg。

    格式規範：
    - 1xx：用戶手動操作
    - 2xx：AI Worker 自動操作
    """

    # 用戶手動操作
    USER_NOTE = 100   # 無特定動作，僅有用戶備注
    USER_STOP = 101
    USER_PAUSE = 102
    USER_RESUME = 103

    # AI 相關操作代碼
    NOFACE = 201
    SLEEP = 202
    YAWN = 203
    AI_RESUME = 204  # AI 偵測使用者回來後自動恢復

    _CODE_NAMES: dict[int, str] = {
        USER_NOTE: "用戶筆記",
        USER_STOP: "用戶主動停止",
        USER_PAUSE: "用戶主動暫停",
        USER_RESUME: "用戶主動恢復",
        NOFACE: "AI偵測無人臉",
        SLEEP: "AI偵測睡著",
        YAWN: "AI偵測打哈欠",
        AI_RESUME: "AI偵測使用者回來自動恢復",
    }

    @classmethod
    def get_name(cls, code: int) -> str:
        """取得操作代碼對應的說明文字。

        Args:
            code (int): 操作代碼。

        Returns:
            str: 對應的說明文字，若代碼不存在則回傳 ``UNKNOWN_CODE(xxx)``。
        """
        return cls._CODE_NAMES.get(code, f"UNKNOWN_CODE({code})")

    @classmethod
    def build_msg(cls, code: int, note: str | None = None) -> str:
        """組裝標準格式的 msg 字串：``[代號]`` 或 ``[代號]用戶備注``。

        注意：msg 中只儲存代號與用戶備注（note），
        不儲存 action_name（說明文字由 get_name 查表生成）。

        Args:
            code (int): 操作代碼。
            note (str | None): 用戶備注文字，可選。

        Returns:
            str: 格式化後的訊息字串。
                例如 ``[102]`` 或 ``[102]今天很累``。
        """
        return f"[{code}]{note}" if note else f"[{code}]"
