---
permalink: vault/03-research/设备/c152-待机动画-20261201/轮播版-4-组动作/readme
title: README
type: note
---

# C152 鲸鱼女仆 4 组动作轮播（2026-12-01）

Codex PR #5 素材接入。4 组动作 × 12 帧：游动/招手/说话/睡眠，共 48 帧轮播。

## 参数
- 帧：296×444 竖版 → 重切 468×468，人物缩到 90% 居中，纯色背景无光晕（process_loops.py 可复现）
- 48 帧总 863KB；固件 1.4MB（app0 分区 6.25MB，容量充足）
- 播放：每组连播 2 遍（24 帧）再切下一组，约 8fps（130ms/帧）
- 绘制：datum_t::middle_center，1:1 居中

## 验证
- 编译 SUCCESS，app 11 段全 OK，串口 group 序列 0→1→2→3 循环，122 帧/16 秒无跳组
- 固件 sha256: 见 build_loops2.log / flash_loops_output2.txt

## 回滚
- 定版 8 帧静态版源码/固件在同目录上级（main.cpp.动画版 / firmware_待机动画.bin）