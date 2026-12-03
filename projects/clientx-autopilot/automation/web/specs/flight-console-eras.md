---
id: flight-console-eras
title: 控制台可以在五个年代之间切换
service: wright-flight
journey: console
tags: @gated @P0 @console
---

# 控制台可以在五个年代之间切换

## Given
- 控制台已打开，停在 1903 年

## When
- 玩家连续点 4 次「▲ CLIMB」

## Then
- 年份显示 2026，下方显示「Distance from Earth: 384,400 km」
- 「▲ CLIMB」变灰不能再点
- 页面没有脚本报错

## Cleanup
- 玩家连续点 4 次「▼ DESCEND」回到 1903 年
