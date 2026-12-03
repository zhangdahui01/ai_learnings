---
id: flight-sim-ignore-problems
title: 什么都不做会硬着陆，三个故障都算没修好
service: wright-flight
journey: cockpit
tags: @gated @P0 @cockpit
---

# 什么都不做会硬着陆，三个故障都算没修好

## Given
- 驾驶舱已打开（测试模式：时间加速，规则不变）

## When
- 玩家一直不操作，直到落地

## Then
- 着陆结果显示「Rough Landing」
- 原因写着「only 0/3 problems were fixed」
