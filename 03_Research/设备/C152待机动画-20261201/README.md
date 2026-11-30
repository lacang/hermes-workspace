---
permalink: vault/03-research/设备/c152-待机动画-20261201/readme
title: README
type: note
---

# C152 待机动画：蓝发女仆 8 帧（2026-12-01）

## 目标
让角色真正动在 C152 屏幕上。后续再加服装和互动。

## 成品
- 8 帧循环播放，每帧 700ms，居中自适应缩放到全屏
- 触摸/按键：临时切诊断界面 3 秒，自动回到动画（保留交互兜底）

## 素材来源与切法
原始图 1774×887，4 列 × 2 行共 8 个 pose，等分网格切（每格约 443×443），
缩到 400×400，JPEG q82，共 155KB。`gen_frames.py` 可复现切帧与 C 数组生成。

## 编译
PlatformIO，env=m5stack-stopwatch，M5Unified 0.3.1 / M5GFX 0.3.1。
固件 711840 字节，Flash 占用 10.9%，编译 SUCCESS。

## 刷机与验收（2026-12-01 00:44）
身份核验 C152 `cc:68:c7:8b:ec:74` / 16MB，只重刷 app 区 6 段，
全部 `Hash of data verified`，强制复位。
串口抓到 3318 字节：`C152 idle animation ready - 8 frames`，
`[anim] frame 2/8 ... 8/8, 1/8 ...` 连续两轮，板型 M5StopWatch、亮度 255、触摸与 A/B 键正常。

## 更新（2026-12-01 00:52）：诊断文字残留坑 + 纯净版

初版把状态文字画到屏幕底部，电容触摸误触发时会和动画叠成"角色+文字条"，用户反馈画面位置有问题。
修复为纯净版：屏幕只画 8 帧（每帧 fillScreen 清屏再 drawJpg），所有状态只走串口。
纯净版固件 sha256 7c490156dc609433a0779bb1fc872e2bca8dd1b627666efba9b37bea35ef8eb1。
复验：串口 12 秒 15 帧、clean no overlay、诊断/BUTTON/TOUCH 字样 0 次。
当前 main.cpp.动画版 与 firmware_待机动画.bin 均为纯净版。详见 08_System/工程交接/06_C152待机动画真机反馈.md。

## 文件
- `frames/frame_1..8.jpg` — 8 帧图
- `idle_frames.h` — 帧数据的 C 数组（PROGMEM）
- `main.cpp.动画版` — 实际刷入
- `main.cpp.绿地底座原版` — 改动前备份，可回滚
- `firmware_待机动画.bin` — 刷入固件，sha256 9cd63f3370089ccf196a51f965549529679a10df9e2f91f38c44ed3b8a622b44
- `原始角色图.jpg` — 用户提供的参考图