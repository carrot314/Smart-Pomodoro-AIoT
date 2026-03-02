├── **init**.py <-- 用來導出外部可用的 API
├── core.py <-- [核心] 包含 PomodoroTimer 和 狀態機邏輯
└── states.py <-- [定義] 只放 Enum 和 資料結構 (dataclass)

# 基本狀態

待機
運行: [學習, 大休息, 小休息]
暫停

# 流動

待機->運行
運行->暫停
暫停->運行
運行->待機

## 特殊

運行->待機
暫停->待機

```mermaid
---
title: 番茄鐘
---
stateDiagram-v2
    state "待機" as idle
    state "運行" as run
    state run {
        state "學習" as learning
        state "休息" as rest

        [*] --> learning
        learning --> rest : 進入休息進程
        rest --> learning : 進入學習進程
        rest --> [*] : 結束
    }
    state "暫停" as paused
    %% 初始狀態
    [*] --> idle

    %% 待機
    idle --> run : 開始
    idle --> [*] : 關機

    %% 運行
    run --> paused : 中斷
    run --> idle : 結束

    %% 暫停
    paused --> run : 繼續
    paused --> idle : 結束
```