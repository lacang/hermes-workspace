---
permalink: vault/03-research/设备/sticks3社区固件调研
title: StickS3社区固件调研
type: note
---

# M5StickS3 社区固件调研

> 口径：22 个能在 StickS3 / StickC 系列上跑的固件，54 项归一化功能。功能逐条来自源码里的菜单数组、`functions/` 目录、`application.fam` 或 board 头文件，不是读 README 猜的。热度公式与《ADV功能热力图与整合方案》完全一致：0.6×覆盖率 + 0.4×star 加权覆盖率，star 权重用 log10(star+1) 归一。star 与最后提交时间取 GitHub API（2026-11-22）。

**一句话：社区不是在把 StickS3 做小号攻击机，是在把它做 AI 编程代理的桌面挂件。** 17 个原生项目里 8 个是 AI 代理状态屏 / 语音输入，原生项目 star 中位数只有 32；那套完整的 WiFi/BLE/红外攻击菜单，全部来自 Bruce、m5_crystal、Marauder 这些跨板卡老项目顺手加的 board，原生新项目几乎没人碰。覆盖率第一名只有 36.4%（ADV 是 63.6%），碎片化比 Cardputer 更严重。

## 1. 硬件（官网逐项核实，不凭记忆）

| 项目 | 实测规格 | 来源 |
|---|---|---|
| 主控 | ESP32-S3-PICO-1-N8R8，Xtensa LX7 双核 240MHz | docs 规格表 |
| Flash | 8MB | 同上 |
| PSRAM | **8MB Octal**（Cardputer ADV 没有） | 同上 |
| 屏幕 | ST7789P3，1.14"，**135×240 竖屏** | 同上 |
| LCD 引脚 | MOSI G39 / SCK G40 / RS G45 / CS G41 / RST G21 / BL G38 | docs PinMap §LCD |
| IMU | BMI270 六轴 | 同上 |
| 音频 | ES8311（24bit，I2S）+ MEMS 麦（SNR 65dB）+ AW8737 功放 + 8Ω@1W 喇叭 | 同上 |
| 红外 | **发射 + 接收都有**（TX G46 / RX G42，接收只能走 RMT） | docs Note §Infrared Reception |
| 电池 | 250mAh | docs 规格表 |
| 功耗 | 关机 14.02µA / L1 52.47µA / L2 102.40µA / L3A 36.69mA / 满载 519.02mA | 同上 |
| 尺寸重量 | 48.0×24.0×15.0mm / 20.0g | 同上 |
| 扩展 | Hat2 总线 2.54-16P + HY2.0-4P Grove（4.88V@0.38A） | 同上 |
| USB | Type-C 5V，原生 USB（可枚举成 HID） | 同上 |
| 按键 | A/B 两键 + 电源键（`BruceDevices/firmware` `boards/m5stack-sticks3/m5stack-sticks3.ini`：`HAS_2_BUTTONS`） | 代码 |
| 存储 | **无 microSD 卡槽**，SPI 引到 Hat2（`board_m5stack_sticks3.h:60-66`） | 代码 |
| 售价 | $21.50 | shop.m5stack.com 商品页 |

来源链接：<https://docs.m5stack.com/en/core/StickS3> · <https://shop.m5stack.com/products/m5sticks3-esp32s3-mini-iot-dev-kit> · 原理图 <https://m5stack-doc.oss-cn-shenzhen.aliyuncs.com/1207/K150_Stick_S3_PRJ_V0.6_20251111_2025_11_17_16_10_24.pdf>

**上手前必须知道的三个坑（前两条官方文档明写，第三条来自移植代码）：**

1. **EXT_5V 默认是输入模式。** 这时 Grove、Hat2 的 EXT_5V、以及红外收发**全都没电**；要么外接 5V，要么 `M5.Power.setExtOutput(true)` 切输出（docs Learn §EXT_5V_EN）。切了输出以后只允许从 USB / 5VIN 供电，别再从 Grove 灌电。
2. **红外接收必须用 RMT 外设**，GPIO 轮询解码不行；而且**接收时要把功放关掉**，否则收不到（docs Note）。crystal 的 `src/devices/m5sticks3.h:32` 直接写死“IRremote 收不了”。
3. **引脚抢得厉害。** 红外 TX 占 G46，Flipper 移植的头文件把 `BOARD_PIN_MIC_DATA` 也写成 46（`board_m5stack_sticks3.h:110` vs `:112`），同一个 Flipper 头文件里 `BOARD_PIN_NRF24_CSN` 和 `BOARD_PIN_WS2812_DATA` 又都写成 8（`board_m5stack_sticks3.h:88` 与 `:114`），还假定板上有 G1 的 ADC 五向摇杆（`:16`、`:22`）——而官方规格只写“programmable buttons”。这类不一致就是“移植项目自己还没捋顺”的直接证据。

## 2. 数据源：22 个固件

| # | 固件 | 仓库 | star | 建库 | 最后提交 | 形态 |
|---:|---|---|---:|---|---|---|
| 1 | Marauder | `justcallmekoko/ESP32Marauder` | 13187 | 2019-09 | 2026-11-21 | 移植｜Marauder 主线，支持 StickC/Plus2 |
| 2 | Bruce | `BruceDevices/firmware` | 7353 | 2024-05 | 2026-11-19 | **原生**｜多板卡全能固件，StickS3 有独立 board |
| 3 | SD-Updater | `tobozo/M5Stack-SD-Updater` | 352 | 2018-03 | 2025-09-09 | 移植｜SD 卡多固件启动器 |
| 4 | Marauder-StickC | `ATOMNFT/M5stick-Marauder` | 231 | 2024-04 | 2025-01-11 | 移植｜Marauder 预编译/老分支（已归档） |
| 5 | chat-stick | `steveruizok/chat-stick` | 195 | 2026-04 | 2026-10-02 | **原生**｜AI 语音对话终端（桌面端配套） |
| 6 | m5_crystal | `Dlazder/m5_crystal_firmware` | 113 | 2024-07 | 2026-11-15 | **原生**｜多板卡渗透工具箱，StickS3 独立 device 头 |
| 7 | VibeStick-Mac | `HanminYIN/VibeStick-for-Mac` | 102 | 2026-08 | 2026-09-04 | **原生**｜Mac 端 AI 用量/转写桥 |
| 8 | voicestick | `78/voicestick` | 101 | 2026-05 | 2026-11-18 | **原生**｜BLE 语音转写棒 |
| 9 | VibeStick | `GaryGaryyy/VibeStick` | 76 | 2026-06 | 2026-08-01 | **原生**｜AI 代理状态屏 + 转写 |
| 10 | CodeBuddy | `CharlexH/CodeBuddy` | 72 | 2026-04 | 2026-08-31 | **原生**｜Codex 状态/审批小屏 |
| 11 | PathShield | `lukeswitz/PathShield` | 57 | 2024-07 | 2026-04-15 | 移植｜BLE 反跟踪 |
| 12 | RICOH-GR | `sky18Dragon/RICOH-GR-Live-View-Shooting` | 47 | 2026-07 | 2026-10-19 | **原生**｜理光 GR 相机 BLE+WiFi 遥控 |
| 13 | UserDemo | `m5stack/M5StickCPlus2-UserDemo` | 39 | 2023-12 | 2026-10-29 | 移植｜官方外设自检例程 |
| 14 | Taskhub | `sheepxux/Taskhub-for-StickS3` | 32 | 2026-06 | 2026-09-02 | **原生**｜局域网任务看板 |
| 15 | claude-buddy | `MAXXTANG/claude-stick-buddy` | 27 | 2026-07 | 2026-07-08 | **原生**｜Claude 桌面审批宠物 |
| 16 | Periscope-OS | `M5RogueOps/Periscope-OS` | 21 | 2026-06 | 2026-06-26 | **原生**｜WiFi 信号雷达（IMU 指向） |
| 17 | voxstick | `openbrt/voxstick` | 14 | 2026-05 | 2026-05-24 | **原生**｜USB 语音听写棒 |
| 18 | FUD | `thoughtfix/FUD-Firmware` | 9 | 2026-10 | 2026-11-16 | **原生**｜被动式反监视探测器 |
| 19 | zephyr-board | `thc1006/zephyr-m5stack-sticks3` | 8 | 2026-05 | 2026-09-20 | **原生**｜Zephyr 板级移植（底座） |
| 20 | RogueDuck | `M5RogueOps/M5StickS3-RogueDuck` | 7 | 2026-06 | 2026-06-28 | **原生**｜BadUSB + 钓鱼门户 |
| 21 | Flipper-ESP32 | `wzz04810-debug/Flipper-Zero-ESP32-StickS3` | 1 | 2026-10 | 2026-10-07 | **原生**｜Flipper Zero 固件移植，target 已建 |
| 22 | Walkie-Talkie | `whywilson/StickS3-Walkie-Talkie` | 1 | 2026-05 | 2026-05-24 | **原生**｜ESP-NOW 语音对讲 |

三条说明：

- **“原生”的判定**：有独立 board/env/target 或 `devices/<board>.h`，`platformio run -e` 能直接出固件；不是“README 提了一句 StickS3”。矩阵图左 17 列是原生，右 5 列是 StickC 系列移植可行。
- 检索到 **103 个**仓库在名字/描述里提到 StickS3，真正有板级代码能构建的 17 个。原生项目 star 中位数 32，17 个里 5 个 ≤10 star —— 生态是“新”，不是“热”。
- Marauder、M5stick-Marauder、SD-Updater 是跨板卡项目，star 是整个机种的总和，不是 StickS3 单品热度；第 5 节做了剔除重排。

## 3. 综合热度 Top 20

![StickS3 功能热度 Top 20](图表/StickS3功能热度-Top20.png)


| # | 功能 | 类 | 覆盖 | star 加权 | 热度 | 命中固件 |
|---:|---|---|---:|---:|---:|---|
| 1 | WiFi 扫描/AP 发现 | 攻击 | 36.4% | 44.8% | **0.40** | 8/22 |
| 2 | WiFi 配网/连接 | 应用 | 36.4% | 39.7% | **0.38** | 8/22 |
| 3 | 设置/主题/电源 | 应用 | 27.3% | 31.4% | **0.29** | 6/22 |
| 4 | WiFi 攻击(去认证/握手) | 攻击 | 22.7% | 35.3% | **0.28** | 5/22 |
| 5 | 热点/门户钓鱼 | 攻击 | 22.7% | 34.1% | **0.27** | 5/22 |
| 6 | 蓝牙扫描/嗅探 | 攻击 | 22.7% | 32.8% | **0.27** | 5/22 |
| 7 | 深度睡眠/低功耗常驻 | 应用 | 27.3% | 20.9% | **0.25** | 6/22 |
| 8 | WiFi 嗅探/抓包 | 攻击 | 18.2% | 31.8% | **0.24** | 4/22 |
| 9 | 文件管理(SD/Flash) | 应用 | 22.7% | 24.8% | **0.24** | 5/22 |
| 10 | 局域网发现/配对 | 通讯 | 22.7% | 22.6% | **0.23** | 5/22 |
| 11 | 系统信息/自检 | 应用 | 22.7% | 22.5% | **0.23** | 5/22 |
| 12 | AI 代理状态看板 | 通讯 | 22.7% | 22.4% | **0.23** | 5/22 |
| 13 | 信道分析/频谱/雷达 | 攻击 | 18.2% | 29.2% | **0.23** | 4/22 |
| 14 | 红外遥控(收发/码库) | 通讯 | 22.7% | 21.0% | **0.22** | 5/22 |
| 15 | BLE 广播垃圾/伪装 | 攻击 | 18.2% | 26.5% | **0.22** | 4/22 |
| 16 | 时钟/表盘/日历 | 展示 | 18.2% | 25.8% | **0.21** | 4/22 |
| 17 | Sub-GHz CC1101 | 通讯 | 18.2% | 18.5% | **0.18** | 4/22 |
| 18 | BadUSB/USB HID 注入 | 攻击 | 18.2% | 18.3% | **0.18** | 4/22 |
| 19 | 语音转写/听写 | 通讯 | 18.2% | 18.2% | **0.18** | 4/22 |
| 20 | OTA/固件升级 | 应用 | 18.2% | 14.1% | **0.17** | 4/22 |

**分层**：全民级（>70%）0 项；主力级（30–70%）2 项；其余 52 项全在 30% 以下。对比 ADV（第一名 0.67 / 63.6%），StickS3 不是功能少，是新生态还没收敛——同一个功能常只有 1–2 个项目实现，而且多数只有个位数 star。

## 4. 功能 × 固件矩阵

![StickS3 功能覆盖矩阵](图表/StickS3功能热力图-矩阵.png)

图：22 列全量，左 17 原生、右 5 移植，虚线分开。

下表按热度降序，把 17 原生 / 5 移植拆成两列命中数，避免 22 列挤成一团：

| 功能 | 类 | 热度 | 原生(17) | 移植(5) | 有该功能的固件 |
|---|---|---:|---:|---:|---|
| WiFi 扫描/AP 发现 | 攻击 | 0.40 | 5/17 | 3/5 | Bruce、m5_crystal、FUD、Marauder-StickC、Marauder、PathShield、Periscope-OS、zephyr-board |
| WiFi 配网/连接 | 应用 | 0.38 | 8/17 | 0/5 | Bruce、chat-stick、m5_crystal、RogueDuck、Taskhub、VibeStick、VibeStick-Mac、zephyr-board |
| 设置/主题/电源 | 应用 | 0.29 | 6/17 | 0/5 | Bruce、CodeBuddy、chat-stick、m5_crystal、Flipper-ESP32、VibeStick |
| WiFi 攻击(去认证/握手) | 攻击 | 0.28 | 3/17 | 2/5 | Bruce、m5_crystal、Marauder-StickC、Marauder、Periscope-OS |
| 热点/门户钓鱼 | 攻击 | 0.27 | 3/17 | 2/5 | Bruce、m5_crystal、Marauder-StickC、Marauder、RogueDuck |
| 蓝牙扫描/嗅探 | 攻击 | 0.27 | 3/17 | 2/5 | Bruce、m5_crystal、FUD、Marauder、PathShield |
| 深度睡眠/低功耗常驻 | 应用 | 0.25 | 6/17 | 0/5 | CodeBuddy、claude-buddy、FUD、Taskhub、voicestick、Walkie-Talkie |
| WiFi 嗅探/抓包 | 攻击 | 0.24 | 2/17 | 2/5 | Bruce、m5_crystal、Marauder-StickC、Marauder |
| 文件管理(SD/Flash) | 应用 | 0.24 | 4/17 | 1/5 | Bruce、m5_crystal、Flipper-ESP32、RogueDuck、SD-Updater |
| 局域网发现/配对 | 通讯 | 0.23 | 5/17 | 0/5 | chat-stick、claude-buddy、RICOH-GR、Taskhub、VibeStick |
| 系统信息/自检 | 应用 | 0.23 | 4/17 | 1/5 | Bruce、m5_crystal、Flipper-ESP32、UserDemo、zephyr-board |
| AI 代理状态看板 | 通讯 | 0.23 | 5/17 | 0/5 | CodeBuddy、claude-buddy、Taskhub、VibeStick、VibeStick-Mac |
| 信道分析/频谱/雷达 | 攻击 | 0.23 | 3/17 | 1/5 | Bruce、m5_crystal、Marauder、Periscope-OS |
| 红外遥控(收发/码库) | 通讯 | 0.22 | 5/17 | 0/5 | Bruce、m5_crystal、Flipper-ESP32、FUD、zephyr-board |
| BLE 广播垃圾/伪装 | 攻击 | 0.22 | 3/17 | 1/5 | Bruce、m5_crystal、Flipper-ESP32、Marauder |
| 时钟/表盘/日历 | 展示 | 0.21 | 4/17 | 0/5 | Bruce、CodeBuddy、chat-stick、m5_crystal |
| Sub-GHz CC1101 | 通讯 | 0.18 | 4/17 | 0/5 | Bruce、m5_crystal、Flipper-ESP32、FUD |
| BadUSB/USB HID 注入 | 攻击 | 0.18 | 4/17 | 0/5 | Bruce、m5_crystal、Flipper-ESP32、RogueDuck |
| 语音转写/听写 | 通讯 | 0.18 | 4/17 | 0/5 | VibeStick、VibeStick-Mac、voicestick、voxstick |
| OTA/固件升级 | 应用 | 0.17 | 4/17 | 0/5 | chat-stick、Flipper-ESP32、RogueDuck、voicestick |
| IMU 姿态/水平仪/摇一摇 | 展示 | 0.16 | 4/17 | 0/5 | claude-buddy、m5_crystal、voxstick、Walkie-Talkie |
| 追踪器识别(AirTag等) | 攻击 | 0.15 | 1/17 | 2/5 | FUD、Marauder、PathShield |
| Web 无线管理/传文件 | 应用 | 0.15 | 3/17 | 0/5 | Bruce、m5_crystal、RogueDuck |
| NFC/RFID 读写模拟 | 通讯 | 0.15 | 3/17 | 0/5 | Bruce、m5_crystal、Flipper-ESP32 |
| NRF24 2.4G(频谱) | 通讯 | 0.15 | 3/17 | 0/5 | Bruce、m5_crystal、Flipper-ESP32 |
| 硬件调试(I2C/SPI/GPIO) | 应用 | 0.15 | 3/17 | 0/5 | Bruce、m5_crystal、Flipper-ESP32 |
| 动画角色/像素宠物 | 展示 | 0.13 | 3/17 | 0/5 | CodeBuddy、claude-buddy、FUD |
| 计时器/倒计时 | 展示 | 0.12 | 2/17 | 0/5 | Bruce、chat-stick |
| BLE HID 键盘/演示器 | 通讯 | 0.12 | 2/17 | 0/5 | Bruce、m5_crystal |
| 蓝牙快门/媒体控制 | 通讯 | 0.12 | 2/17 | 0/5 | Bruce、m5_crystal |
| 433MHz 单线 RF | 通讯 | 0.12 | 2/17 | 0/5 | Bruce、m5_crystal |
| 串口/UART 终端 | 应用 | 0.12 | 2/17 | 0/5 | Bruce、m5_crystal |
| 录音/语音备忘 | 应用 | 0.10 | 2/17 | 0/5 | Bruce、Walkie-Talkie |
| 图片/实时取景显示 | 展示 | 0.10 | 2/17 | 0/5 | chat-stick、RICOH-GR |
| 代理审批/远程放行 | 通讯 | 0.09 | 2/17 | 0/5 | CodeBuddy、claude-buddy |
| 反跟踪/尾随告警 | 攻击 | 0.08 | 1/17 | 1/5 | FUD、PathShield |
| RGB 灯/手电 | 展示 | 0.08 | 2/17 | 0/5 | m5_crystal、Flipper-ESP32 |
| 红外干扰(IR Jammer) | 攻击 | 0.07 | 1/17 | 0/5 | Bruce |
| LoRa/Meshtastic | 通讯 | 0.07 | 1/17 | 0/5 | Bruce |
| 网络诊断/主机扫描 | 攻击 | 0.07 | 1/17 | 0/5 | Bruce |
| SSH/Telnet 客户端 | 应用 | 0.07 | 1/17 | 0/5 | Bruce |
| RF 干扰/重放 | 攻击 | 0.07 | 1/17 | 0/5 | Bruce |
| 脚本运行(JS) | 应用 | 0.07 | 1/17 | 0/5 | Bruce |
| 密码/凭据管理 | 应用 | 0.07 | 1/17 | 0/5 | Bruce |
| 二维码 | 展示 | 0.07 | 1/17 | 0/5 | Bruce |
| 应用启动器/多固件切换 | 应用 | 0.05 | 0/17 | 1/5 | SD-Updater |
| AI 语音对话(云端) | 通讯 | 0.05 | 1/17 | 0/5 | chat-stick |
| USB 大容量存储 | 应用 | 0.05 | 1/17 | 0/5 | m5_crystal |
| 天气/在线资讯 | 展示 | 0.05 | 1/17 | 0/5 | m5_crystal |
| 分贝计/声级 | 展示 | 0.05 | 1/17 | 0/5 | m5_crystal |
| 相机遥控/实时取景 | 通讯 | 0.04 | 1/17 | 0/5 | RICOH-GR |
| 摄像头/窃听器探测 | 攻击 | 0.04 | 1/17 | 0/5 | FUD |
| 点对点语音对讲 | 通讯 | 0.03 | 1/17 | 0/5 | Walkie-Talkie |
| 小游戏/3D | 展示 | 0.03 | 1/17 | 0/5 | Flipper-ESP32 |

## 5. 稳健性：剔除三个跨板巨头

去掉 Bruce、Marauder、SD-Updater（star 含其他板卡），只看 19 个 StickS3/StickC 专属项目重排：

| # | 功能 | 19 个专属固件覆盖 | 热度 |
|---:|---|---:|---:|
| 1 | WiFi 配网/连接 | 37% | **0.38** |
| 2 | WiFi 扫描/AP 发现 | 32% | **0.32** |
| 3 | 深度睡眠/低功耗常驻 | 32% | **0.30** |
| 4 | 局域网发现/配对 | 26% | **0.28** |
| 5 | AI 代理状态看板 | 26% | **0.28** |
| 6 | 设置/主题/电源 | 26% | **0.28** |
| 7 | 语音转写/听写 | 21% | **0.23** |
| 8 | OTA/固件升级 | 21% | **0.20** |
| 9 | IMU 姿态/水平仪/摇一摇 | 21% | **0.20** |
| 10 | 系统信息/自检 | 21% | **0.20** |
| 11 | 红外遥控(收发/码库) | 21% | **0.19** |
| 12 | 时钟/表盘/日历 | 16% | **0.18** |

顺序换了：第一从 WiFi 扫描换成配网，WiFi 扫描退一位，**深度睡眠/低功耗常驻从第 7 升到第 3**，AI 代理看板从第 12 升到第 5。这说明“低功耗 + AI 挂件”不是被大项目 star 拖出来的，是原生小项目的共同选择——它们做的都是“挂在身上待命”的东西。红外升到第 11（主榜第 14），但那是 Bruce 撑着的，原生项目里只有 crystal 和 FUD 认真做。

## 6. 四类分解

按主人定的四类分：**通讯、攻击、展示、应用**（“管理类”对应下表的文件/启动器/设置/系统/配网/OTA；“信息类”对应展示类里的状态看板、时钟、天气）。

### 通讯类（15 项，平均热度 0.13）

| 功能（热度/覆盖） | 哪些固件有 | 基础版 → 特色版 | 硬件依赖 |
|---|---|---|---|
| 局域网发现/配对（0.23 / 23%） | chat-stick、claude-buddy、RICOH-GR、Taskhub、VibeStick | 基础：mDNS/固定 IP 找主机；特色：BLE 配对码 + 主机白名单 | WiFi/BLE |
| AI 代理状态看板（0.23 / 23%） | CodeBuddy、claude-buddy、Taskhub、VibeStick、VibeStick-Mac | 基础：显示会话状态/用量；特色：VibeStick 显示 5H/7D 配额，Taskhub 显示局域网任务列表 | WiFi/BLE，无额外硬件 |
| 红外遥控(收发/码库)（0.22 / 23%） | Bruce、m5_crystal、Flipper-ESP32、FUD、zephyr-board | 基础：TV-B-Gone + 自定义码；特色：Bruce 码库/学习、crystal 全键遥控、Flipper 红外 app | 板载 IR TX/RX（须开 EXT_5V） |
| Sub-GHz CC1101（0.18 / 18%） | Bruce、m5_crystal、Flipper-ESP32、FUD | 基础：固定频率收发；特色：Bruce 扫描/重放/bruteforce、Flipper 协议库、crystal 原始嗅探 | 外接 CC1101（SPI 共享） |
| 语音转写/听写（0.18 / 18%） | VibeStick、VibeStick-Mac、voicestick、voxstick | 基础：按住说话，BLE/USB 送音频到电脑转写；特色：voicestick 用 Opus over BLE，5 分钟深睡 | 麦 + BLE/USB |
| NFC/RFID 读写模拟（0.15 / 14%） | Bruce、m5_crystal、Flipper-ESP32 | 基础：读卡号；特色：crystal 读写/模拟、Bruce EMV/Chameleon、Flipper ST25R3916 模拟 | 外接 PN532 或 Grove Unit NFC |
| NRF24 2.4G(频谱)（0.15 / 14%） | Bruce、m5_crystal、Flipper-ESP32 | 基础：频道扫描；特色：crystal/Bruce 的 2.4G 频谱图、鼠标劫持类 payload | 外接 NRF24（CE 未引出，见 BOARD_PIN_NRF24_CE=-1） |
| BLE HID 键盘/演示器（0.12 / 9%） | Bruce、m5_crystal | 基础：音量/翻页键；特色：crystal 的 air mouse、presenter、jiggler 一整套 | BLE |
| 蓝牙快门/媒体控制（0.12 / 9%） | Bruce、m5_crystal | 基础：相机快门/播放暂停；特色：快门长曝/连拍映射 | BLE |
| 433MHz 单线 RF（0.12 / 9%） | Bruce、m5_crystal | 基础：固定码收发；特色：解码常见门禁/遥控 | 外接 433 模块 |
| 代理审批/远程放行（0.09 / 9%） | CodeBuddy、claude-buddy | 基础：屏幕上批准/拒绝；特色：claude-buddy 摇一摇撤销 + 提示音 + 待机息屏 | BLE + IMU |
| LoRa/Meshtastic（0.07 / 5%） | Bruce | 基础：Bruce 的 LoRa 菜单；特色：需自建信道与天线 | 外接 LoRa 模块 |
| AI 语音对话(云端)（0.05 / 5%） | chat-stick | 基础：按键说话→云端 STT/LLM/TTS；特色：chat-stick 做成本地设备+桌面端双端 | WiFi + 麦 + 喇叭 |
| 相机遥控/实时取景（0.04 / 5%） | RICOH-GR | 基础：BLE 快门；特色：RICOH 走 WLAN MJPEG 实时取景，JPEG 解到 PSRAM | 相机 + WiFi/BLE |
| 点对点语音对讲（0.03 / 5%） | Walkie-Talkie | 基础：ESP-NOW 8kHz 单声道 30s 分片；特色：摇一摇防误触、屏幕常亮可关 | 麦 + 喇叭，无需路由器 |

### 攻击类（14 项，平均热度 0.18）

| 功能（热度/覆盖） | 哪些固件有 | 基础版 → 特色版 | 硬件依赖 |
|---|---|---|---|
| WiFi 扫描/AP 发现（0.40 / 36%） | Bruce、m5_crystal、FUD、Marauder-StickC、Marauder、PathShield、Periscope-OS、zephyr-board | 基础：列表 + RSSI；特色：Periscope 用 IMU 做指向雷达，FUD 做被动识别 | 板载 WiFi |
| WiFi 攻击(去认证/握手)（0.28 / 23%） | Bruce、m5_crystal、Marauder-StickC、Marauder、Periscope-OS | 基础：deauth 单发；特色：crystal 全频道 deauth、握手抓取、WPA 爆破 | 板载 WiFi |
| 热点/门户钓鱼（0.27 / 23%） | Bruce、m5_crystal、Marauder-StickC、Marauder、RogueDuck | 基础：仿冒 SSID；特色：crystal evil twin、Bruce Evil Portal、RogueDuck 门户+payload 管理 | 板载 WiFi |
| 蓝牙扫描/嗅探（0.27 / 23%） | Bruce、m5_crystal、FUD、Marauder、PathShield | 基础：设备列表；特色：crystal sniffer、PathShield 尾随判定 | 板载 BLE |
| WiFi 嗅探/抓包（0.24 / 18%） | Bruce、m5_crystal、Marauder-StickC、Marauder | 基础：beacon/probe 计数；特色：Marauder pcap、crystal handshake→hash | 板载 WiFi（无 SD 时只能写 flash） |
| 信道分析/频谱/雷达（0.23 / 18%） | Bruce、m5_crystal、Marauder、Periscope-OS | 基础：各信道占用条；特色：Periscope 频谱+IMU 指向、crystal channel analyzer | 板载 WiFi |
| BLE 广播垃圾/伪装（0.22 / 18%） | Bruce、m5_crystal、Flipper-ESP32、Marauder | 基础：Apple/安卓弹窗；特色：Flipper ble_spam、crystal badBle、Bruce BLE spam | 板载 BLE |
| BadUSB/USB HID 注入（0.18 / 18%） | Bruce、m5_crystal、Flipper-ESP32、RogueDuck | 基础：固定脚本打字；特色：RogueDuck 网页换 payload + 掠夺回传、crystal badUsb 从 flash 读脚本 | 原生 USB（-DUSB_as_HID=1 已开） |
| 追踪器识别(AirTag等)（0.15 / 14%） | FUD、Marauder、PathShield | 基础：按厂商前缀过滤；特色：PathShield 的 MacPrefixes 表、Marauder AirTag sniff | 板载 BLE |
| 反跟踪/尾随告警（0.08 / 9%） | FUD、PathShield | 基础：持续扫 MAC 判重；特色：PathShield 按时间窗判定"跟着你走"的设备 | 板载 BLE |
| 红外干扰(IR Jammer)（0.07 / 5%） | Bruce | 基础：固定频率压制；特色：可调频率 | 板载 IR TX |
| 网络诊断/主机扫描（0.07 / 5%） | Bruce | 基础：ping/端口；特色：Bruce 主机发现 | 板载 WiFi |
| RF 干扰/重放（0.07 / 5%） | Bruce | 基础：单频压制；特色：Bruce RF jammer | 外接 433/315 模块 |
| 摄像头/窃听器探测（0.04 / 5%） | FUD | 基础：WiFi/BLE 特征匹配；特色：FUD 的被动告警 | 板载 WiFi/BLE |

### 展示类（10 项，平均热度 0.10）

| 功能（热度/覆盖） | 哪些固件有 | 基础版 → 特色版 | 硬件依赖 |
|---|---|---|---|
| 时钟/表盘/日历（0.21 / 18%） | Bruce、CodeBuddy、chat-stick、m5_crystal | 基础：数字钟；特色：CodeBuddy 横屏时钟、crystal 表盘 | 无 |
| IMU 姿态/水平仪/摇一摇（0.16 / 18%） | claude-buddy、m5_crystal、voxstick、Walkie-Talkie | 基础：倾角/水平；特色：摇一摇撤销、抬手唤醒 | 板载 BMI270 |
| 动画角色/像素宠物（0.13 / 14%） | CodeBuddy、claude-buddy、FUD | 基础：GIF/帧动画；特色：claude-buddy 会动会叫的宠物 | PSRAM 有帮助 |
| 计时器/倒计时（0.12 / 9%） | Bruce、chat-stick | 基础：单次倒计时；特色：chat-stick 多计时器 | 无 |
| 图片/实时取景显示（0.10 / 9%） | chat-stick、RICOH-GR | 基础：1-bit 抖动图；特色：RICOH MJPEG 取景 | WiFi + PSRAM |
| RGB 灯/手电（0.08 / 9%） | m5_crystal、Flipper-ESP32 | 基础：crystal 是屏幕填白当手电；特色：Flipper 头文件假定 4 颗 WS2812（G8） | 屏幕背光；独立灯珠存疑（官方规格未列 RGB） |
| 二维码（0.07 / 5%） | Bruce | 基础：生成/显示；特色：Bruce 二维码工具 | 无 |
| 天气/在线资讯（0.05 / 5%） | m5_crystal | 基础：拉 API 显示；特色：crystal 天气页 | WiFi |
| 分贝计/声级（0.05 / 5%） | m5_crystal | 基础：RMS 条；特色：峰值保持 | 麦 |
| 小游戏/3D（0.03 / 5%） | Flipper-ESP32 | 基础：Flipper 自带 doom 等；特色：需要 2 键映射，体验差 | 无 |

### 应用类（15 项，平均热度 0.16）

| 功能（热度/覆盖） | 哪些固件有 | 基础版 → 特色版 | 硬件依赖 |
|---|---|---|---|
| WiFi 配网/连接（0.38 / 36%） | Bruce、chat-stick、m5_crystal、RogueDuck、Taskhub、VibeStick、VibeStick-Mac、zephyr-board | 基础：硬编码 SSID；特色：crystal 扫描选网+密码输入、Bruce WebUI 配网 | WiFi |
| 设置/主题/电源（0.29 / 27%） | Bruce、CodeBuddy、chat-stick、m5_crystal、Flipper-ESP32、VibeStick | 基础：亮度/音量/休眠；特色：crystal 状态栏定制、Bruce 全局配置 | 无 |
| 深度睡眠/低功耗常驻（0.25 / 27%） | CodeBuddy、claude-buddy、FUD、Taskhub、voicestick、Walkie-Talkie | 基础：定时唤醒；特色：voicestick 5 分钟无操作深睡、claude-buddy 息屏待机 | 无（L1 52µA） |
| 文件管理(SD/Flash)（0.24 / 23%） | Bruce、m5_crystal、Flipper-ESP32、RogueDuck、SD-Updater | 基础：LittleFS 浏览；特色：Bruce 文件管理、crystal files、SD-Updater | 外接 SD（板载无卡槽） |
| 系统信息/自检（0.23 / 23%） | Bruce、m5_crystal、Flipper-ESP32、UserDemo、zephyr-board | 基础：电池/堆/Flash；特色：官方 UserDemo 逐项外设自检 | 无 |
| OTA/固件升级（0.17 / 18%） | chat-stick、Flipper-ESP32、RogueDuck、voicestick | 基础：HTTP 拉 bin；特色：RogueDuck/voicestick 的清单式 OTA | WiFi |
| Web 无线管理/传文件（0.15 / 14%） | Bruce、m5_crystal、RogueDuck | 基础：目录浏览；特色：Bruce WebUI、crystal lfs WebUI、RogueDuck payload 管理 | WiFi |
| 硬件调试(I2C/SPI/GPIO)（0.15 / 14%） | Bruce、m5_crystal、Flipper-ESP32 | 基础：I2C 扫描；特色：Bruce WireTools、Flipper gpio | Grove/Hat2 |
| 串口/UART 终端（0.12 / 9%） | Bruce、m5_crystal | 基础：Grove UART 收发；特色：crystal 的终端 + 波特率切换 | Grove（G43/G44） |
| 录音/语音备忘（0.10 / 9%） | Bruce、Walkie-Talkie | 基础：录 WAV；特色：Bruce mic_record、对讲机分片录音 | 麦 + flash |
| SSH/Telnet 客户端（0.07 / 5%） | Bruce | 基础：连主机敲命令（2 键极难用）；特色：Bruce 全靠屏幕键盘 | 板载 WiFi |
| 脚本运行(JS)（0.07 / 5%） | Bruce | 基础：Bruce BJS 脚本；特色：脚本存 flash/SD | 外接 SD 更实用 |
| 密码/凭据管理（0.07 / 5%） | Bruce | 基础：本地列表；特色：Bruce 加密存储 | 无 |
| 应用启动器/多固件切换（0.05 / 5%） | SD-Updater | 基础：SD 菜单选 bin；特色：SD-Updater 从 SD 刷任意固件 | 外接 SD |
| USB 大容量存储（0.05 / 5%） | m5_crystal | 基础：把 flash 挂成 U 盘；特色：crystal usbStorage | 原生 USB |

## 7. StickS3 比 Cardputer 多什么、少什么

| 维度 | StickS3 | Cardputer ADV | 结论 |
|---|---|---|---|
| 主控 / Flash | ESP32-S3-PICO-1-N8R8 / 8MB | ESP32-S3FN8 / 8MB | 同级 |
| PSRAM | **8MB Octal** | **无** | S3 独有；取景、音频缓冲、图像类只有它能跑 |
| 屏幕 | ST7789P3 135×240 竖屏 | ST7789V2 240×135 横屏 | 像素面积同为 32400，方向相反 |
| 输入 | A/B 两键 + 电源 | 56 键（4×14） | 交互方式完全不同 |
| 红外 | **发射 + 接收** | 只有发射 | S3 能学码，ADV 不能 |
| IMU | BMI270 | BMI270 | 同级 |
| 音频 | ES8311 + 麦 + 1W 喇叭 | ES8311 + 麦 + 1W 喇叭 + 3.5mm | ADV 多耳机孔 |
| 电池 | 250mAh | 1500mAh | ADV 是 6 倍 |
| 实测/推算续航 | 满载 0.48h；WiFi 常开约 1.9h；L1 睡眠理论 200 天 | WiFi 常开约 11.4h；关机 0.23µA | 连续任务 ADV 强，待命 S3 强 |
| 尺寸 / 重量 | 48×24×15mm / 20g | 84×54×19.6mm / 81g | S3 是口袋里那一档 |
| microSD | 无（SPI 引出） | 有 | ADV 能存 pcap/码库/固件 |
| 扩展 | Hat2 16P + Grove | EXT 14P + Grove | 都能接 SPI 模块，接线不同 |
| USB | 单 Type-C，原生 USB | 单 Type-C，原生 USB | 都可做 HID |
| 售价 | $21.50 | 约 $50+ | S3 便宜一半 |

续航算法说明：250mAh÷519mA=0.48h 是官方满载功耗的算术结果；1.9h 用 250mAh÷132mA 估（132mA 取 ADV 的 WiFi 工作电流做类比，StickS3 官方只给了 L3A 36.69mA 和满载 519mA 两个点）；200 天＝250mAh÷52.47µA，是理论值，不含唤醒开销。

### 七个具体问题

**① 没键盘，只有 A/B 两键，菜单怎么做？**
两键 + 竖屏最适合“单列列表 + 一屏 5–6 行”：A 下移、B 确认、长按 B 返回（crystal 的 `mainMenuLoop.h` 和 Walkie-Talkie 的 `submenu` 都是这个路子）。要横滑或四向就得加外设：Flipper 的 board 头里写了 `BOARD_INPUT_NATIVE_DIRECTIONS 1`，它假定板上有一个 G1 的 ADC 五向摇杆（`board_m5stack_sticks3.h:16-27`），官方规格里没有这个件——想真的四向，得自己接摇杆 Hat。结论：**功能层级压到两层，宁可分组也别做三级菜单**；文字输入类功能（SSH、密码、脚本编辑）在两键上直接别做。

**② 电池 + 体积，能不能挂着跑长期任务？**
能挂，但不能“连续跑”。250mAh 撑 1.9 小时 WiFi 常开、29 分钟满载，比 ADV 的 11 小时差一个数量级——**Cardputer 反而更适合长时间嗅探**（它有 1500mAh 和 SD）。StickS3 的真实优势是 20g、能塞进口袋/挂胸前，L1 睡眠 52µA，理论待命 200 天：**做成“动一下就开始记 30 秒”的触发式任务**（claude-buddy 的摇一摇、voicestick 的 5 分钟深睡都是这个模式），而不是“开着录一整天”。要连续抓包必须外接电源或 SD 落盘。

**③ 红外能不能当遥控器/干扰源？**
能，而且是**比 ADV 更完整的红外**：TX/RX 都在板上，Bruce 的 `IRMenu.cpp:18-22` 有 TV-B-Gone、自定义码、IR Read（学习）、IR Jammer 四项，crystal 有整键遥控 + 码库。前提是 `M5.Power.setExtOutput(true)` 打开 EXT_5V，否则红外根本没电——这是最容易踩空的一步。干扰只对红外设备（电视、空调、投影）有效，对 WiFi/BLE 无效，别指望它“屏蔽信号”。

**④ 135×240 竖屏对 UI 的影响？**
像素总数和 ADV 一样（32400），但方向反了：S3 是竖着拿的遥控器/手表形态，天然适合“一行一条”的列表、状态卡、聊天式上下滚动；ADV 横屏 + 键盘适合表格和多列。实际约束是宽度只有 135px：一行最多 9–10 个汉字（12px 字体），标题必须短到 6 字以内，否则就要跑马灯（Marauder 专门写了 `MenuMarquee.cpp` 就是这个原因）。

**⑤ USB HID 能不能当 BadUSB，能不能同时插电又模拟键盘？**
能，两件都是“是”。ESP32-S3 原生 USB，Bruce 的 StickS3 board 直接开了 `-DUSB_as_HID=1`（`m5stack-sticks3.ini:49`），crystal 有 `src/functions/usb/badUsbLoop.h`，Flipper 有 `applications/main/bad_usb/`，RogueDuck 是专门的 HID 注入固件（网页换 payload + 掠夺回传）。插在目标机上时 USB 同时供电和枚举 HID，**不需要额外供电**；voxstick 更直接——它是 UAC 麦克风 + HID 键盘的复合设备（`main/` 里同时注册），证明复合描述符在这块板上是通的。唯一限制：只有一个口，插上就占了充电口，电池只是在断电/重插的间隙兜底。

**⑥ 扩展能接什么？CC1101 / NFC / NRF24 行不行？**
都能，走 Hat2 的共享 SPI：Bruce 的 `interface.cpp:38-45` 写明 CC1101/NRF24/SD/W5500/LoRa 共用 SCK5/MISO4/MOSI6，CC1101 CS=2 GDO0=3、NRF24 CS=8、SD CS=7；NFC 走 Grove I2C（G9/G10），Bruce 支持 PN532，Flipper 移植假定 Grove Unit NFC（ST25R3916，地址 0x50）。**Grove 只有一路 I2C**，接 NFC 就不能再接 I2C 传感器；Hat2 那排 2.54 是给自制底板留的。注意 NRF24 的 CE 在这版引脚图上没引出（`BOARD_PIN_NRF24_CE -1`），只能用软件 SPI 轮询。

**⑦ 有 PSRAM，抓包/图像类卡不卡？**
不卡，这是它比 ADV 硬的地方。8MB Octal PSRAM 让 RICOH 那个项目能在板上解 MJPEG 实时取景（`README` 明说 JPEG 解到 PSRAM），chat-stick 能缓存 1-bit 图片，音频链路也能整段缓冲。抓包本身不吃内存（pcap 流式写），吃的是存储——没有 SD 就只能写 flash，这是比内存更真实的瓶颈。

## 8. 合规边界

- 只在自己拥有的设备、自己管理的网络上做扫描/抓包/重放演示；不进他人网络、不抓他人流量。
- 去认证、门户钓鱼、BLE 广播垃圾、红外/射频压制都属于**发射干扰**，在中国受《无线电管理条例》约束：功率、频段、场景都有限制，只能在屏蔽箱/自有场地短时演示，不做持续发射、不带出门。
- NFC 只做自己卡片的读写与模拟；不读银行卡（EMV）、不做支付侧信道。
- 不传播 payload、不提供“一键打别人”的成品；文档只记录能力边界与验证方法。
- 录音/摄像相关一律先告知在场人员，不录他人对话。

## 9. StickS3 最适合做的 5 个功能

| # | 功能 | 热度/覆盖 | 为什么是它 |
|---:|---|---:|---|
| 1 | **AI 代理随身挂件**：审批 + 状态 + 按住说话 | 0.23 / 23% | 生态里最厚的一摞（17 个原生里 8 个），说明需求真；20g 挂在显示器边/胸前都不碍事，L1 睡眠 52µA 可以整天待命，麦克风 + 喇叭 + BLE 全板载，零外设 |
| 2 | **红外万能遥控 + 学码** | 0.22 / 23% | 板载 TX **和** RX，ADV 只有发射；学一次码就能替掉客厅三四个遥控器，$21.50 的成本比买万能遥控还低；Bruce 的 TV-B-Gone/IR Read/Jammer 已经写好，改 UI 就行 |
| 3 | **便携现场勘察**（WiFi/BLE 扫描 + 信道 + 指纹） | 0.40 / 36%、0.27 / 23% | 覆盖率第一的功能；Bruce/crystal 现成，2 小时电池够跑一轮巡场；小屏只显示“结论”不显示“数据流”，反而比大屏好用 |
| 4 | **点对点语音对讲 / 语音备忘**（ESP-NOW） | 0.03 / 5% | 通讯类里唯一不需要路由器、不需要云的一对一链路，Walkie-Talkie 已经把 8kHz/30s 分片跑通；两块 StickS3 正好一对，250mAh 够短时通话 |
| 5 | **桌面状态屏**（时钟 / 天气 / AI 配额 / 任务队列） | 0.21 / 18%、0.23 / 23% | 常亮也不心疼电，8MB PSRAM 放得下动图；CodeBuddy / VibeStick / Taskhub 三个项目已经把“看板”这件事验证过，做起来最不容易翻车 |

一句话取舍：**它的价值在“随身”和“待命”，不在“算力”和“续航”。** 凡是需要连续几小时、需要大屏打字、需要 SD 落盘的活，交给 Cardputer。

## 10. 不推荐做的

| 功能 | 为什么不做 |
|---|---|
| 连续 WiFi 抓包 / 长时间嗅探 | 250mAh 只能撑约 1.9h，没 SD 卡只能写 flash（磨损 + 空间），ADV 在这件事上是 11h + 插卡，完胜 |
| 视频播放 / 模拟器游戏 | 135×240 竖屏 + 两个按键，操作映射做不出来；Flipper 移植里带了 doom，但那是给有方向键的板子准备的 |
| 码字 / SSH / 脚本编辑 | 两键输入等于没有输入：账号、命令、密码都敲不进去，SSH 客户端在这块板上没有实际可用性 |
| EMV / 银行卡读取 | 合规红线；Bruce 的 `Read EMV`（`RFIDMenu.cpp:21`）只在接了 NFC 模块时才有意义，别碰 |
| GPS 轨迹 / 无人机 Remote ID | 板上没有 GPS 也没有对应射频，全要外设；一挂外设，20g 的体积优势就没了，不如用 Cardputer |
| LoRa / Meshtastic | 需要 LoRa Hat + 天线，整机变成一块砖；覆盖率 4.5%（只有 Bruce 一个），社区没人认真做 |
| 长时间 BLE 广播垃圾 / 射频压制 | 属发射干扰，合规风险最高，收益最低；演示用 30 秒足够 |

## 11. 方法与局限

- 21 个固件下载完整源码（codeload zip，走本机代理），逐个读主程序、菜单数组、`functions/` 目录、`platformio.ini` / board 定义。Marauder 主线只取了 `User_Setup_marauder_m5stickcp2.h` 与 `esp32_marauder/MenuFunctions.cpp`（仓库 480MB，其余部分与功能判定无关）。
- 功能名做了归一化：例如“IR Read / TV-B-Gone / Custom IR / 码库”合并为“红外遥控(收发/码库)”；合并规则写在 `heat_s3.py` 的 `F` 列表里，可改可重跑。
- **没有烧板验证**。所有结论是代码级证据（菜单项、board 头文件、目录结构），不是烧板实测。StickS3 的 board 支持 ≠ 该功能在 2 键上可用，Bruce 的 `LITE_VERSION` 注释就说明它自己也在收功能。
- star 权重会把 Bruce（7353★）和 Marauder（13187★）放大，第 5 节的剔除重排是必要的对照；原生项目 star 中位数 32，说明这个榜单更多反映“有人在试”，不是“很多人用”。
- 价格 $21.50 取自 shop 商品页（抓取时被 Shopify 限流，以 oembed 返回价为准），国内渠道价会不同。

