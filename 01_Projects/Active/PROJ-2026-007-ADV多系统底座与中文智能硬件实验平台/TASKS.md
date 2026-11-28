---
permalink: vault/01-projects/active/proj-2026-007-adv-多系统底座与中文智能硬件实验平台/tasks
title: TASKS
type: note
---

# ADV-MSP 任务台账

> 唯一事实源。状态：待开始 / 进行中 / 已完成（附证据）/ 阻塞（附原因）/ 待主人决策。

| ID | 任务 | 优先级 | 负责 | 状态 | 证据 | 下一步 |
|---|---|---|---|---|---|---|
| 001 | 确认两个首批固件真实仓库/名称/版本 | P0 | Hermes+DSH | 已完成 | Bruce=`BruceDevices/firmware` 1.17（`2b6ba4d`，4.35MB）；Flipper=`ElicoftZ/Flipper-Zero-meets-M5Stack-Cardputer` 1.16P1（`728a19e`，2.96MB）；详见 P0-证据-001-004.md §001 | 做许可证审查，锁版本 |
| 002 | 读取 ADV 实际硬件规格（Flash/SD/外设/引脚） | P0 | Hermes | 已完成 | 真机 esptool 读数（2026-11-29）：ESP32-S3 QFN56 rev0.2 / 8MB XMC flash(厂商0x20/设备0x4017) / 40MHz / **Features 无 PSRAM**（坐实）/ MAC b8:1f:3f:70:c4:68；I2C 真机扫到 0x18+0x34+0x69；引脚两套源码交叉 + 官方 U219 原理图定案（CS5/GDO0=15兼SW1/SW0=13/SCLK40/MOSI14/MISO39，NFC CS6/IRQ4，SW1驱动悬案已关）；详见 §002 与 D_U219引脚仲裁.md | 无；002 收口 |
| 003 | 调查两套固件启动机制、验证多系统可行性 | P0 | Hermes | 已完成 | Bruce 单 factory 分区无 OTA；Flipper ADV 单 app 6MB；双驻留需 10.4MB > 8MB；multiboot 仅 16MB 板；详见 §003 | P1 按 SD 仓库+按需烧录出方案，双驻留只做可逆编译实验 |
| 004 | 检查 2015 Mac 编译与串口能力 | P0 | Hermes(Mac) | 已完成 | macOS 12.7.6/Intel/8GB/44GB 可用；pyserial 3.5；esptool 4.7.0 已装；无串口设备（ADV 未接）；详见 §004 | 编译实测并入 008；接机后补串口枚举证据 |
| 005 | 建立项目目录和研发台账 | P0 | DSH | 已完成 | 本目录 PROJECT.md/TASKS.md/立项书原文.md | 持续维护 |
| 006 | 统一固件 manifest 规范 | P1 | DSH | 已完成 | `09_Projects/ADV-MSP/03_固件/firmware-manifest.schema.json` + `bruce.manifest.json`（2026-11-28 05:45） | 补 Flipper 实例 |
| 007 | 全项目中文化扫描工具 | P1 | DSH | 已完成并实测 | `09_Projects/ADV-MSP/04_资源库/scan_strings.py` 实测 Bruce 272 / Flipper 359 条（05:51） | 扫描结果转术语库 |
| 008 | Mac Agent 技术验证原型 | P1 | Hermes(Mac) | 已完成并实测 | `09_Projects/ADV-MSP/05_Agent/adv_agent.py` 部署 Mac，五成功+三失败真输出见 `008_实测记录.md`（05:36） | 增加只读 op，flash 仍骨架拒烧 |
| 009 | 自动化测试框架原型 | P1 | Hermes+DSH | 已完成并实测 | `09_Projects/ADV-MSP/06_测试/adv_test.py`：PASS/FAIL/INCOMPLETE 三态真跑（14:26） | 接入 M5Launcher manifest 跑 mock |
| 010 | 提交 P0/P1 报告并启动无风险基础设施 | P0 | Hermes | 已完成 | `09_Projects/ADV-MSP/07_交付/P0_报告.md` + `P1_报告.md`（本次补齐） | 进 P2 工程基础设施 |

## P0 阶段性结论（2026-11-28）

- 001/003/004 已完成，002 只差真机读数（ADV 未接）。
- 容量硬事实：ADV 8MB，Bruce 4.35MB + Flipper 2.96MB + Bruce 所需 3MB 文件系统 ≈ 10.4MB，**现有镜像不能双驻留**；"多固件管理"走 SD 仓库登记 + 按需烧录。
- 双分区 OTA 切换在 16MB 板有现成实现（Flipper 的 `partitions_multiboot.csv`），ADV 只能作为可逆编译实验，不承诺可行。
- 下一步：P1 架构（SD 仓库/切换器/配置隔离）+ 008 Mac Agent 原型（设备发现、串口日志、esptool 信息读取）。
