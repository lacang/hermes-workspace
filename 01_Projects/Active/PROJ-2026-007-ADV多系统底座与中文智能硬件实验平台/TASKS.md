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
| 002 | 读取 ADV 实际硬件规格（Flash/SD/外设/引脚） | P0 | Hermes | 进行中 | 官方：ESP32-S3FN8/8MB/无PSRAM/U219=CC1101+ST25R3916；引脚已两套源码交叉；详见 §002 | 真机 esptool flash_id 待 ADV 接上 Mac；CC1101 CS/GDO0 编号冲突需实测 |
| 003 | 调查两套固件启动机制、验证多系统可行性 | P0 | Hermes | 已完成 | Bruce 单 factory 分区无 OTA；Flipper ADV 单 app 6MB；双驻留需 10.4MB > 8MB；multiboot 仅 16MB 板；详见 §003 | P1 按 SD 仓库+按需烧录出方案，双驻留只做可逆编译实验 |
| 004 | 检查 2015 Mac 编译与串口能力 | P0 | Hermes(Mac) | 已完成 | macOS 12.7.6/Intel/8GB/44GB 可用；pyserial 3.5；esptool 4.7.0 已装；无串口设备（ADV 未接）；详见 §004 | 编译实测并入 008；接机后补串口枚举证据 |
| 005 | 建立项目目录和研发台账 | P0 | DSH | 已完成 | 本目录 PROJECT.md/TASKS.md/立项书原文.md | 持续维护 |
| 006 | 统一固件 manifest 规范 | P1 | DSH | 待开始 | — | 出规范草案+MVP 校验脚本 |
| 007 | 全项目中文化扫描工具 | P1 | DSH | 待开始 | — | 未翻译/缺注释/术语不一致检查 |
| 008 | Mac Agent 技术验证原型 | P1 | Hermes(Mac) | 待开始 | — | 设备发现+串口日志原型 |
| 009 | 自动化测试框架原型 | P1 | Hermes+DSH | 待开始 | — | 统一适配器接口 MVP |
| 010 | 提交 P0/P1 报告并启动无风险基础设施 | P0 | Hermes | 进行中 | P0 证据已入 P0-证据-001-004.md；P1 方案待出 | 出 P1 架构 + P0/P1 报告 |

## P0 阶段性结论（2026-11-28）

- 001/003/004 已完成，002 只差真机读数（ADV 未接）。
- 容量硬事实：ADV 8MB，Bruce 4.35MB + Flipper 2.96MB + Bruce 所需 3MB 文件系统 ≈ 10.4MB，**现有镜像不能双驻留**；"多固件管理"走 SD 仓库登记 + 按需烧录。
- 双分区 OTA 切换在 16MB 板有现成实现（Flipper 的 `partitions_multiboot.csv`），ADV 只能作为可逆编译实验，不承诺可行。
- 下一步：P1 架构（SD 仓库/切换器/配置隔离）+ 008 Mac Agent 原型（设备发现、串口日志、esptool 信息读取）。
