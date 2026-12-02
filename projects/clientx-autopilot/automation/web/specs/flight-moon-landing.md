---
id: flight-moon-landing
title: 2026 年登月舱从 2,500 米下降，处理三个故障后降落在月球基地旁
service: wright-flight
journey: eras
tags: @gated @P0 @eras @cockpit
---

# 2026 年登月舱从 2,500 米下降，处理三个故障后降落在月球基地旁

## Given
- 控制台已打开（测试模式：时间加速，规则不变），在 2026 年点「BEGIN FLIGHT」

## When
- 巡航下降结束，登月舱进入进近阶段
- 侧向漂移出现后，玩家点「1」，再按住 A 直到机身回正
- 下降发动机出问题后，玩家点「2」和「3」
- 机头上翘后，玩家按住 S 直到机头放平

## Then
- 着陆结果显示「Safe Touchdown!」，着陆报告写着「Mare Tranquillitatis」
- 右上角显示「LANDED SAFELY」
