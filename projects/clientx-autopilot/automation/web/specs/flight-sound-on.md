---
id: flight-sound-on
title: 托管页面里打开声音后能听到背景音乐
service: wright-flight
journey: sound
tags: @gated @P0 @sound
---

# 托管页面里打开声音后能听到背景音乐

## Given
- 控制台在托管环境中打开（媒体只允许 blob: 和 data: 地址）

## When
- 玩家打开设置并点「TURN SOUND ON」

## Then
- 背景音乐开始播放
- 设置面板显示「Sound is on」，不显示「Audio unavailable」
