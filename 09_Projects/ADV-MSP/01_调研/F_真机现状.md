---
permalink: vault/09-projects/adv-msp/01-调研/f-真机现状
title: F_真机现状
type: note
---

# F_真机现状（2026-11-28 首次上机）

## 设备在线事实（全部实测）

- 端口：`/dev/cu.usbmodem14201`（Mac 原生 USB-CDC，免驱，与 C152 一致）
- 芯片：ESP32-S3（esptool chip_id 正常握手；ESP32-S3 无 Chip ID，读 MAC）
- MAC：`b8:1f:3f:70:c4:68`
- Flash：8MB（esptool flash_id 确认，device 0x4017），eFuse 写 quad
- esptool stub 上传、读 flash、硬复位全部正常 → 设备没变砖、bootloader 健康

能力等级：**L2（硬件通信验证）达成**。证据：esptool 完整握手 + flash_id 读回 + read_flash 数据可解析。

## 当前固件身份：Bruce 1.17 中文内嵌汉化版

从 flash 前 1MB 直接提取证据：
- 找到 `Bruce`、`1.17` 版本串（0xeba80 附近）
- 找到 **355 条 UTF-8 中文界面串**：上一信道、下一信道、主菜单、保存、九号平衡车、蓝牙攻击菜单、主机信息、代理、以太网 等
- 中文是内嵌在 app 里的（不是外部语言包）→ 与设备清单里记录的「Bruce 中文 v1.17-zh」一致

这同时验证了汉化扫描工具的意义：这台设备上的汉化就是这么做的（改源码字符串），我们扫描到的正是同类目标。

## 分区表实测（与 A 卡源码分析吻合）

| 分区 | 类型 | 偏移 | 大小 |
|---|---|---|---|
| nvs | 0x01/0x02 | 0x9000 | 24KB |
| factory | 0x00/0x00 | 0x10000 | **4.88MB**（0x4e0000） |
| spiffs | 0x01/0x82 | 0x4f0000 | 3MB |
| coredump | 0x01/0x03 | 0x7f0000 | 64KB |

**无 OTA 槽**。8MB 上 Bruce 用 factory 单槽 4.88MB，官方最新 bin 4,564,256 字节放得下（还余 ~330KB）。双 OTA 槽要装 Bruce 官方版必须砍分区——这是 B 报告里 3.94MB 上限问题的实证背景。

## 备份状态

- 头部 1MB：`~/adv-msp/backup/adv_head.bin`（容器副本 `/opt/data/cache/scratch/advmsp/adv_head.bin`）
- 全量 8MB：`~/adv-msp/backup/adv_full_8mb_20261128.bin`，后台 dump 中（约 15 分钟，USB 限速 ~9KB/s）
- 用途：任何烧录前必须先完成此备份；烧录后可随时恢复当前中文版

## 串口日志问题（重要）

- Bruce 运行中不打串口日志
- esptool hard_reset 复位后 9 秒抓取仍为空 → 应用层启动不打日志（或日志很短已过）
- 影响：测试框架的 `boot_log_clean` 测试项在当前固件上无法靠"复位后抓串口"取证
- 备选：Bruce 设置里可能有串口输出开关（待查）；或该测试项对 Bruce 标 skip 并在 evidence 里说明原因

## 备份与测试（追加，同日）

- **8MB 全量备份完成**：`03_固件/backups/adv_full_8mb_20261128.bin`，sha256 `c19c544a9ea3bb338cd20b0e50476a84d19e69dbb2022706da8fe6a410b82ee4`（Mac 与容器双侧一致）
- 踩坑记录：921600/460800 大块读在 Mac USB-CDC 上丢数据（`Corrupt data, expected 0x1000 bytes but received 0xcea bytes`）；解法 = 降速 230400 + 256KB 小块 + 失败重试，一次通过。此参数组合写入恢复烧录时的参考
- **测试框架真机模式跑通**：`adv_test.py --agent-mode ssh`，run_id `3bf1245f-7b62-4a70-b6fc-5b90df8a35ef`，verdict=INCOMPLETE（6 pass / 0 fail / 6 skip）
  - PASS：manifest_schema_valid、build_present、artifact_hash_match（sha256 与设备镜像一致）、agent_ping、device_connected（设备实测在线）
  - SKIP：boot_log_clean（Bruce 运行与复位后均不打串口日志）、subghz-433、subghz-band-switch、nfc-read、ir-tx、keyboard-tca8418（全部待用户真机操作验证）
  - 符合契约：有 skip 不得 PASS，诚实标 INCOMPLETE
- **修了两个框架 bug**：SSHAgent 调用缺 `--once`（agent 无参不读 stdin，port_list 假阴性）；manifest 里 null 占位违反自家 schema（已按「null=未构建」语义修正）
- 遗留（已修复）：esptool 硬复位后 1-3 秒 USB 重新枚举窗口内 device_connected 会误伤 → 已加 `DEVICE_RETRY=4` 次重试 + 每次尝试留痕（detail.attempts），并优先选 USB 端口（`usbmodem`）而非列表首个蓝牙端口。回归：mock PASS 8/0/0、mock FAIL 6/2/0、mock 闸门 FAIL（gate 触发）、ssh 真机 INCOMPLETE 6/0/6，四场景全部符合预期

## 下一步（能力验证路径，均需设备在场）

1. L2→L3（射频）：用户在设备上进 SubGHz 菜单收发一条 433MHz 信号；或进 Bruce 设置看硬件检测页
2. 键盘/屏幕/IR：用户操作即可观察
3. 后续若要刷多系统底座（M5Launcher），走流程：备份（已完成）→ 告知 → 授权 → 烧录