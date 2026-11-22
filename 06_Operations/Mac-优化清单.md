---
permalink: vault/06-operations/mac-优化清单
title: Mac-优化清单
type: note
---

# Mac 优化（sunxuanbodeMBP）

状态：**待办**，2026-11-22 23:40 主人交代「晚点把我的电脑优化一下，让他保持最佳状态，之后你们可以多多合作」。
前置：先把 Cardputer ADV 固件刷上，再做这个。

## 机器现状（已实测）
- macOS 12.7.6，Intel x86_64，主机名 `sunxuanbodeMBP`，用户 `xuanbo`
- 磁盘：容量 118G 级别，但 `/` 曾显示 64% 占用（此为容器侧数据，需在 Mac 上重新确认）
- **系统 python3 完全损坏**：`/usr/bin/python3` 报 `xcrun: invalid active developer path`，`/Library/Developer/CommandLineTools` 目录残缺（只有 3.8 时代的残留文件，无 `xcrun`）
- 无 Homebrew、无 node、无 Xcode
- ruby 2.6.10 可用（系统自带）
- 唯一的串口设备：`/dev/cu.usbmodem14201`（Cardputer ADV）

## 接入方式
- 反向隧道：Mac 上跑 `ssh -R 2222:localhost:22 -N tunnel@120.53.91.20`，服务器侧见 127.0.0.1:2222
- 容器侧配置：`/opt/data/.ssh/config` 里有 `Host mac`，直接 `ssh mac '<命令>'`
- 公钥 `hermes-mac` 已写入 Mac 的 `~/.ssh/authorized_keys`；回收用 `sed -i '' '/hermes-mac/d' ~/.ssh/authorized_keys`
- 限制：ssh 会话读不到 `~/Downloads` 等受 TCC 保护的位置（`Operation not permitted`）
- 中转账号：服务器 `tunnel` 用户，用后删

## 优化清单（按顺序做）
1. 修好命令行工具：`sudo rm -rf /Library/Developer/CommandLineTools && xcode-select --install`，装完验证 `xcrun --version`、`python3 --version`、`python3 -m pip --version`
2. 装 esptool（清华镜像），确认能刷机；把 `flash-adv.command` 留在桌面备用
3. 装机量盘点：`/Applications`、登录项、开机启动服务，列出可清理项再动手（不擅自删软件）
4. 磁盘：查大文件与缓存（`~/Library/Caches`、Xcode 残留、旧 dmg/zip），给清单让他勾
5. 系统健康：SMART 状态、电池循环次数与健康度（Intel 机器多半可换电池）、内存压力
6. 网络：DNS 是否正常、是否挂了会被墙的代理残留
7. 装一套可复用的工具链（Homebrew + python3 + git），以后刷机/开发都不再卡
8. 收尾：把 ssh 免密、隧道脚本固化成一个双击文件，需要我时一键开门

## 原则
- 不删用户文件、不卸载软件，先出清单让他勾
- 不碰密码；需要 sudo 的命令由他自己跑，或明确授权后再动
- 每次改动前后留记录，可回滚