---
permalink: vault/03-research/设备/cardputer-固件源码精读/readme
title: README
type: note
---

# Cardputer 固件源码精读（10 个仓库）

配套总纲：`../Cardputer固件开发方法论.md`　外部规范：`../外部方法论摘录.md`

| 文件 | 仓库 | star | 最值得学 |
|---|---|---|---|
| 01-M5Stack-UserDemo.md | m5stack/M5Cardputer-UserDemo | 363 | 官方 mooncake 框架 + smooth_menu + 分区 canvas |
| 02-bmorcelli-Launcher.md | bmorcelli/Launcher | 2397 | 板级 interface.cpp + 任意 bin 写 OTA 分区 |
| 03-KyleBing-Sparks.md | KyleBing/m5stack-cardputer-sparks | 39 | 40+ App 的 UI 规范层 + WiFi 失败原因枚举 |
| 04-xiaozhi-cardputer-adv.md | lichen79/xiaozhi-cardputer-adv | 3 | 158 行板级移植 + LVGL 单缓冲 20 行 |
| 05-Lewis-Peter-ADV-firmware.md | Lewis-Peter/cardputer-adv-firmware | 2 | 版本精确 pin + 阶段内存打点 + 自检/面包屑 |
| 06-d4rkmen-plai.md | d4rkmen/plai | 203 | 键盘 IKeyboardReader 策略模式 + ESP-IDF 组件化 |
| 07-MicroHydra.md | echo-lalia/MicroHydra | 330 | definition.yml 硬件外置 + MicroPython app 生态 |
| 08-Ultimate-Remote.md | geo-tp/Ultimate-Remote | 236 | IDisplayView 双平台 + 矢量图标 + RAII 输入作用域 |
| 09-Game-Station-Emulators.md | geo-tp/Cardputer-Game-Station-Emulators | 261 | VerticalSelector 通用选择器 + 分页数学 |
| 10-Bruce-firmware.md | BruceDevices/firmware | 7349 | Option 结构体 + loopOptions 菜单引擎 + fitRows 公式 |

数据核对于 2026-11-22（GitHub API）。每个文件内标注了"读完/未读完"的范围。