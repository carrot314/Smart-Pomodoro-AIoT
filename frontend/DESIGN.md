---
version: alpha
name: Cosmic Focus System
description: 智慧番茄鐘的進階數據視覺化設計系統，強調沈浸感、空間感與技術美學。
colors:
  background: "#020617" # Slate 950
  primary: "#6366f1"    # Indigo 500
  secondary: "#4f46e5"  # Indigo 600
  success: "#10b981"    # Emerald 500
  warning: "#f59e0b"    # Amber 500
  neutral-light: "rgba(255, 255, 255, 0.1)"
  neutral-deep: "rgba(0, 0, 0, 0.2)"
typography:
  headline-xl:
    fontFamily: sans-serif
    fontSize: 48px
    fontWeight: 900
    letterSpacing: -0.05em
  headline-md:
    fontFamily: sans-serif
    fontSize: 30px
    fontWeight: 900
    letterSpacing: -0.02em
  label-tech:
    fontFamily: sans-serif
    fontSize: 10px
    fontWeight: 900
    letterSpacing: 0.3em
    textTransform: uppercase
  body-mono:
    fontFamily: monospace
    fontSize: 12px
    fontWeight: 700
rounded:
  full: 9999px
  xl: 45px
  lg: 40px
  md: 24px
  sm: 12px
spacing:
  container-padding: 40px
  element-gap: 24px
  hud-offset: 40px
components:
  hud-card:
    backgroundColor: "rgba(255, 255, 255, 0.05)"
    backdropBlur: 24px
    borderColor: "rgba(255, 255, 255, 0.1)"
    rounded: "{rounded.lg}"
  planet-node:
    strokeWidth: 2px
    hoverStrokeWidth: 4px
---

# Design System: Cosmic Focus

## Overview (品牌與風格)
Cosmic Focus 是一套為「專注力探索」打造的視覺語言。它結合了深邃的宇宙背景（Dark Mode）與高飽和度的能量色彩，旨在將枯燥的數據轉換為具備空間感的「星系」探索體驗。設計核心在於「沈浸感」與「技術透明度」，讓使用者感覺像是在操作一套未來的戰術指揮系統（HUD）。

## Colors (顏色)
色彩方案基於深色調背景，並使用發光色作為強調。
- **背景 (Slate 950):** 提供極致的對比度，模擬無盡星空。
- **主色 (Indigo):** 代表能量與邏輯，用於連線與核心 UI。
- **成功色 (Emerald):** 當標籤完成率 > 80% 時星球呈現的顏色，象徵生機與達成目標。
- **警告色 (Amber):** 用於提醒低完成率或低活躍度的標籤。

## Typography (字體)
字體設計採用極端的對比：
- **標題:** 使用超粗體 (Black/900) 與緊縮的字距，營造堅固、權威的視覺重量。
- **技術標籤:** 使用極小的字級配上寬廣的字距，模擬軍事或航太儀表板的文字標記。
- **代碼/ID:** 使用等寬字體，強調精確性。

## Layout (佈局與間距)
採用 **HUD (Heads-Up Display)** 佈局模式：
- **邊緣停靠:** 導航與狀態資訊固定在容器四周。
- **中心聚焦:** 數據分析與星球實體始終保持在視野中心。
- **疊加層級:** 使用強大的背景模糊（Backdrop Blur）來區分畫布背景與互動介面，而不使用傳統的實體視窗。

## Elevation & Depth (深度與層次)
不使用傳統投影，而是透過：
1. **背景模糊 (Blur):** 建立玻璃質感層次。
2. **發光 (Glow):** 代表物件的能量等級（如星球發光）。
3. **模糊背景:** 當進入星球內部時，星系畫布會套用高強度模糊以聚焦當前內容。

## Shapes (外型)
外型設計呈現「剛柔並濟」：
- 大尺寸容器（如畫布邊緣、星球詳情面板）使用極大的圓角（40px+），呈現友善與現代感。
- 小尺寸元素（如標籤項、按鈕）使用中等圓角（12px-24px）。

## Components (組件)
- **SuccessRateRing:** 位於星球核心的 SVG 環形圖表，直觀顯示標籤完成率。
- **NodeGroup:** D3 節點組件，包含動態文字縮放邏輯。
- **NavigationHUD:** 位於左上角的動態按鈕區，隨視角自動切換「星系標題」與「返回按鈕」。

## Do's and Don'ts
- **Do:** 保持介面的透明度，讓使用者能隱約看見背景。
- **Do:** 使用繁體中文作為主要語系，並保持用語的技術感。
- **Don't:** 使用傳統的 Portal 彈窗（Modal）破壞空間連續性。
- **Don't:** 在星系中顯示過多的文字，優先使用視覺符號。
