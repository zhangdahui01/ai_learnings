---
id: flight-sim-no-prefix
title: 故障出现前提前点修理按钮不起作用
service: wright-flight
journey: cockpit
tags: @gated @P1 @cockpit
---

# 故障出现前提前点修理按钮不起作用

## Given
- 驾驶舱已打开（测试模式：时间加速，规则不变）

## When
- 玩家在任何故障出现前就点了「1」「2」「3」

## Then
- 三个修理按钮都没有变成已生效
- 侧风和掉速度出现后都没有被自动算作修好
