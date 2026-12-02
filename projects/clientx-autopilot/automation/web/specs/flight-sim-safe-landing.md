---
id: flight-sim-safe-landing
title: 正确处理三个故障后安全着陆
service: wright-flight
journey: cockpit
tags: @gated @P0 @cockpit
---

# 正确处理三个故障后安全着陆

## Given
- 驾驶舱已打开（测试模式：时间加速，规则不变）

## When
- 侧风出现后，玩家点「1」，再按住 A 直到机翼回正
- 掉速度出现后，玩家点「2」和「3」
- 机头上翘后，玩家按住 S 直到机头放平

## Then
- 着陆结果显示「Safe Touchdown!」
- 右上角显示「LANDED SAFELY」
