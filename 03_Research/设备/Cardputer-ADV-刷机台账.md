---
permalink: vault/03-research/设备/cardputer-adv-刷机台账
title: Cardputer-ADV-刷机台账
type: note
---

# Cardputer ADV / StopWatch 刷机台账

更新：2026-11-22 凌晨。以后碰这两台机器先看这页，别再从头试。

## 硬件事实（已核对官网规格）

Cardputer ADV（K132-ADV）：ESP32-S3FN8，**8MB Flash，无 PSRAM**，1.14" ST7789 240×135，56 键但键盘走 **TCA8418 I2C 控制器**（不是老 Cardputer 的 GPIO 矩阵），ES8311 音频，BMI270，带 **microSD 槽**、红外发射、HY2.0-4P。

M5Stack StopWatch（C152）：ESP32-S3R8，**16MB Flash + 8MB OPI PSRAM**，1.75" 466×466 CO5300 AMOLED + CST9217 触摸，M5PM1 电源管理，ES8311 音频，震动马达。

两台机器**不能混用固件**。ADV 的 bin 刷进 StopWatch、或反过来，必黑。

## 实测结果（真机，用户操作）

| 固件 | 结果 |
|---|---|
| 我自己写的 v2.2 | 能开机，但屏幕上只有状态文字，没界面 |
| 我自己写的 v3.0（中文菜单，10 个功能） | **能用**，中文显示正常 |
| CardputerXL v1.2（社区，8MB 整包） | **蓝屏**：背光亮、无画面 |
| sparks v1.14 中文（KyleBing，8MB 整包） | **全黑无反应**，需重刷才回来 |
| Ultimate-Remote v1.3 ADV | 能刷进去，**全英文** |
| StopWatch 我的 v0.1 | **黑屏**，原因见下 |

## 社区固件语言情况（查过字节码，不是猜）

七个英文包（Ultimate-Remote / Meshtastic / Bruce / Launcher / GameStation / CardputerXL / MicroHydra）**全部没有 zh_CN**，中文串为 0 或个位数噪声。

真带中文的只有三个：

- **sparks v1.14**（KyleBing/m5stack-cardputer-sparks）：10,362 条中文串，界面全中文，但**在这台机器上黑屏**，别刷
- **xiaozhi v0.2**（lichen79/xiaozhi-cardputer-adv）：中文语音助手，界面里可选简体/繁体，未实测
- **Meshtastic CN 2.8.0**（hansgao0422）：汉化 fork，成品 bin 里只抽到 1 条中文串，中文很可能在 littlefs 分区，**不保证**

## 四十个 app 的中文固件（当前最优解，待真机验证）

`Lewis-Peter/cardputer-adv-firmware`，MIT，40 个 app，中文文档，硬件按 ADV 写（TCA8418 / ST7789 / 8MB 无 PSRAM）。作者只放源码没放成品，我在 `/opt/data/cache/scratch/cadv/cardputer-adv-firmware-main` 编过一份：

- 版本全部按仓库 pin 死：platform espressif32@7.0.1、framework 3.20017.241212、M5Unified 0.2.20、M5GFX 0.2.27
- 编译结果 RAM 35.8%、Flash 44.7%，app 3,693,841 字节
- 分包布局：nvs 0x9000 / otadata 0xe000 / app0 0x10000 大小 0x7E0000 / coredump 0x7F0000，**单应用槽**
- 合并整包 `/tmp/cadv_full.bin` 3,759,744 字节，sha256 `3fff145ed6ae3978323db9e4afc1d8598737eefe7ed8433c2afca859b4fef174`
- 已上传 `/srv/www/fw/files/cardputer_adv_40app_cn.bin` 与 `H-四十个app中文固件-mac.zip`
- 编之前要 `cp src/secrets.h.example src/secrets.h`、`cp src/config_local.h.example src/config_local.h`

## 下载页 /fw/ 现在的卡片

A = 我的 v3.0（中文菜单，验证可用，救砖首选）
C = StickS3
D = StopWatch 恢复包
E = StopWatch 恢复包（旧版对照）
F = 好玩固件合集 1–7（全英文）
G = 中文固件三个（sparks / meshtastic CN / xiaozhi）
H = 四十个 app 中文固件

## 一键包结构（自己复用时照抄）

`M5-Flasher-mac/{START.command, tools/esptool, tools/esptool-arm64, firmware/*.bin, read-me-first.txt}`

- `START.command` 逻辑：`firmware/*.bin` 通配列菜单 → 选编号 → 轮询 `/dev/cu.usbmodem*` 等串口 → `esptool write-flash 0x0`
- 打 zip 必须用 Python `zipfile` 手工设 `external_attr` 0755，系统 `zip -r` 会丢执行权限（退出码 255）
- 应用包（OTA 用，从 0x10000 的 app 镜像）和合并整包（USB 用，从 0x0 写）**不能互串**

## 下载模式（两台都要记住）

ADV：电源拨 OFF → 按住 G0 → 插 Type-C → 松开 G0。
StopWatch：按住左边那颗（G2）→ 插线 → 松手；不行换右边那颗。

只要 Mac 上能列出 `cu.usbmodem*`，就说明芯片没死，一定能救。

## StopWatch 黑屏的真正原因（我的错，记下来别再犯）

v0.1 用了 `board = esp32s3box` + M5Unified **0.2.29**。0.2.29 根本不认识 StopWatch，CO5300 屏和 M5PM1 电源都没驱动，所以固件跑了但屏幕不亮、电池读不到。

**M5Unified 0.3.0 才带 `board_M5StopWatch`**（枚举、面板、电源、震动全在）。恢复固件在 `/opt/data/firmware/sw_wake`，0.3.0 + 16MB qio_opi 编的整包 1,385,744 字节，sha256 `1afcb98ff2945addf383ef2e29a18446b0928aa114deea14927a4be03e3301fe`，包在 `/srv/www/fw/files/E-StopWatch-恢复包-v0.1-mac.zip`。**未真机验证**。

## 教训

1. 社区 8MB 整包不等于适配你的机器——分区布局、flash 模式、PSRAM 配置任一处不同就是黑屏或蓝屏。刷陌生包之前先确认还能进下载模式。
2. 说"某固件是中文"必须从 bin 里抽字符串验证，README 写中文不等于界面中文。
3. 屏亮无画面 = 固件在跑、显示没初始化；全黑无反应 = 引导可能被擦，重新进下载模式刷回已知可用的包。
4. 刷机前留一个已验证可用的包（现在就是 A 卡 v3.0）当救砖票。

## 相关

功能热度统计与自研固件清单：[ADV功能热力图与整合方案](ADV功能热力图与整合方案.md)（图表见 [图表/](图表/)）。