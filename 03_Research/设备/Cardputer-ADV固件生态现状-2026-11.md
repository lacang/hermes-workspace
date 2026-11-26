---
title: Cardputer / Cardputer ADV 固件生态现状（2026-11）
type: research
核对日期: 2026-11-26
数据来源: GitHub REST API（search/repositories + repos + contents）
permalink: vault/03-research/设备/cardputer-adv-固件生态现状-2026-11
---

# Cardputer / Cardputer ADV 固件生态现状 · 2026-11

**核对时间**：2026-11-26 16:20 CST。**star、最后提交时间、建仓时间、归档状态全部经 GitHub API 实查**（search/repositories 多关键词 + repos 精确查 + contents 取 README），不凭记忆。本地已有 10 个精读仓库的旧数据（star 核对于 2026-11-22）已全部刷新，刷新值见下表。

参照基准：**Bruce = BruceDevices/firmware，现 7412 star，最后提交 2026-11-24**（本地 11-22 记 7349，4 天涨 63）。注意 `pr3y/Bruce` 已 301 迁移到 `BruceDevices/firmware`，是同一项目，awesome 清单里的旧链接指向旧址。

## 一、结论先行：Bruce 之外现在值得关注的就这几个

1. **Evil-M5Project**（2951 star，2026-11-23）——Bruce 最直接的对标，90+ 攻击/防御模块，覆盖 WiFi/BLE/NFC/Sub-GHz/LoRaMesh/GPS，能力面比 Bruce 更宽；代价是高级功能重度依赖外接 Cap（CC1101-NFC、LoRa-1262、GPS、LLM 模块）。
2. **NucleoOS**（121 star，2026-11-23）——2026 年最强的"多系统"玩法：no-PSRAM 优化、原版/ADV 同一固件、50+ 原生应用、浏览器桌面、离线 AI、Game Boy/Game Gear 模拟器，玩法与 Bruce 完全不同。
3. **cardputer-ai**（136 star，2026-09-25）——唯一真正跑在 512KB/RAM 无 PSRAM 上的离线小 LLM（8M 参数 Q4 权重塞进固件，约 196ms/token），AI 类里最硬的一个。
4. **jblanked/Picoware**（377 star，2026-11-25）——跨设备固件（Cardputer ADV / Flipper Zero / PicoCalc / POOM），更新最勤、生态最大，适合想在一套系统上通用多设备的人。
5. **bmorcelli/Launcher**（2417 star，2026-11-23）——事实标准启动器，250+ 预编译 bin；NucleoOS、GLIDE、cardputer-ai 等都靠它安装，是"多系统玩法"的底座。
6. **M5Launcher 之外的启动器/开发环境**：**AREA512**（121，2026-11-22，Ruby+MicroPython 本机开发环境）、**d4rkmen/M5Apps**（102，2026-11-15，16 应用一体化固件）——开发工具类代表。
7. **攻击类补充**：**m5_crystal_firmware**（116，2026-11-23，轻量全功能 pentesting，活跃）可作为 Bruce 的精简替代；**NEMO**（1335，2026-07-15）、**ESP32Marauder**（13241，2026-11-21）名气大但主战场不是 Cardputer 原生（见对比节）。

玩法完全不同、不能当 Bruce 替代但值得知道：**Ultimate-Remote**（遥控器，239）、**Cardputer-Game-Station-Emulators**（游戏机，265）、**GLIDE / miniacid / catputer**（音乐）、**Stachugit-MeshCore / plai**（Mesh 通信，需 LoRa）。

中文/汉化方面：本轮 10 组关键词检索未发现新的成规模中文/汉化固件项目，Bruce 的中文优势目前仍是最强。

## 二、完整清单（star 与最后提交均为 2026-11-26 实查）

"ADV/无PSRAM"列：✅=明确支持 Cardputer ADV 且无 PSRAM 可跑；◐=支持 ADV 但基础功能外需外接/联网；？=未明确声明 ADV 适配。"外接"列：无 / 可选 / 需模块（列出模块名）。"本地"列：√=本地 10 个精读仓库，新=本轮新发现。

### A. 攻击/安全工具与多合一固件

| 仓库 | star | 最后提交 | 建仓 | 定位 | ADV/无PSRAM | 外接 | 状态 | 本地 |
|---|---|---|---|---|---|---|---|---|
| [BruceDevices/firmware](https://github.com/BruceDevices/firmware) | 7412 | 2026-11-24 | 2024-05 | 多功能攻击工具，我们已深度汉化 | ◐ Cardputer 原生 | 高级功能需 CC1101/GPS 等 | 活跃 | √ |
| [justcallmekoko/ESP32Marauder](https://github.com/justcallmekoko/ESP32Marauder) | 13241 | 2026-11-21 | 2019-09 | WiFi/BT 攻防套件（自有硬件为主） | ？ 通用 ESP32 | 多为专用硬件 | 活跃 | 新 |
| [7h30th3r0n3/Evil-M5Project](https://github.com/7h30th3r0n3/Evil-M5Project) | 2951 | 2026-11-23 | 2023-12 | 90+ 模块 pentest 全家桶 | ✅ 明确列 Cardputer ADV | 高级功能需 CC1101-NFC/LoRa-1262/GPS/LLM Cap | 活跃 | 新 |
| [n0xa/m5stick-nemo](https://github.com/n0xa/m5stick-nemo) | 1335 | 2026-07-15 | 2023-09 | Captive Portal / BadUSB 恶作剧工具 | ◐ 主 M5StickC，Cardputer 有 SD 支持 | BadUSB/SD 可选 | 放缓 | 新 |
| [Dlazder/m5_crystal_firmware](https://github.com/Dlazder/m5_crystal_firmware) | 116 | 2026-11-23 | 2024-07 | M5Stack 多功能 pentest + 日常工具 | ◐ M5Stack 通用 | PN532/CC1101/SD/IR 可选 | 活跃 | 新 |
| [VoidNoi/BadCard](https://github.com/VoidNoi/BadCard) | 159 | 2025-03-30 | 2024-02 | Cardputer BadUSB + DuckyScript | ✅ Cardputer | USB（无需额外模块） | 停滞 | 新 |
| [Zeloksa/Cardputer-ADV-CSI-Radar](https://github.com/Zeloksa/Cardputer-ADV-CSI-Radar) | 156 | 2026-10-17 | 2026-03 | WiFi CSI 穿墙感知/安全雷达 | ✅ 明确 Cardputer ADV | 无（用芯片自身 WiFi） | 放缓 | 新 |
| [ElicoftZ/Flipper-Zero-meets-M5Stack-Cardputer](https://github.com/ElicoftZ/Flipper-Zero-meets-M5Stack-Cardputer) | 75 | 2026-11-21 | 2026-07 | 把 Flipper 玩法搬到 Cardputer | ◐ | 视玩法 | 新 | 新 |

### B. 启动器 / 多系统 OS / 开发环境

| 仓库 | star | 最后提交 | 建仓 | 定位 | ADV/无PSRAM | 外接 | 状态 | 本地 |
|---|---|---|---|---|---|---|---|---|
| [bmorcelli/Launcher](https://github.com/bmorcelli/Launcher) | 2417 | 2026-11-23 | 2024-02 | M5Launcher，事实标准多固件启动器 | ✅ | 无（SD 存 bin） | 活跃 | √ |
| [jblanked/Picoware](https://github.com/jblanked/Picoware) | 377 | 2026-11-25 | 2025-05 | 跨设备定制固件（含 Cardputer ADV） | ✅ 明确 Cardputer ADV | 无（基础） | 活跃 | 新 |
| [m5stack/M5Cardputer-UserDemo](https://github.com/m5stack/M5Cardputer-UserDemo) | 367 | 2026-11-05 | 2023-10 | 官方硬件评估固件 | ✅ | 无 | 活跃 | √ |
| [echo-lalia/MicroHydra](https://github.com/echo-lalia/MicroHydra) | 331 | 2026-10-31 | 2024-02 | MicroPython 类 OS + 应用切换器 | ◐ | microSD 装应用 | 活跃 | √ |
| [beryllium-org/Micro](https://github.com/beryllium-org/Micro) | 330 | 2026-11-25 | 2021-12 | 类 Unix OS（CircuitPython，清单列 Cardputer 可用） | ？ 通用 MCU | 视设备 | 活跃 | 新 |
| [indecenti/NucleoOs](https://github.com/indecenti/NucleoOs) | 121 | 2026-11-23 | 2026-06 | Web 原生 OS：50+ 应用 + 浏览器桌面 + 离线 AI + 模拟器 | ✅ 明确 no-PSRAM，原版/ADV 同固件 | microSD 必需，2.8" 触屏外接可选 | 活跃 | 新 |
| [engneer-hamachan/area512](https://github.com/engneer-hamachan/area512) | 121 | 2026-11-22 | 2026-07 | Ruby + MicroPython 本机开发环境（AREA512） | ✅ 明确 Cardputer ADV | microSD 必需，TERM512 屏可选 | 活跃 | 新 |
| [RetiredWizard/PyDOS](https://github.com/RetiredWizard/PyDOS) | 185 | 2026-02-05 | 2021-05 | DOS 风格 MicroPython/CircuitPython OS | ◐ 通用板 | microSD | 放缓 | 新 |
| [bomberman30/AdvanceOS-for-cardputer](https://github.com/bomberman30/AdvanceOS-for-cardputer) | 107 | 2026-08-03 | 2025-11 | 媒体播放 / 文件浏览 OS | ✅ Cardputer ADV | microSD 必需，IR 模块可选 | 放缓 | 新 |
| [d4rkmen/M5Apps](https://github.com/d4rkmen/M5Apps) | 102 | 2026-11-15 | 2025-11 | 16 应用一体化固件 + 安装器 | ✅ 明确 ADV（ES8311） | microSD/USB | 活跃 | 新 |
| [shikarunochi/CardputerSimpleLaucher](https://github.com/shikarunochi/CardputerSimpleLaucher) | 62 | 2023-11-06 | 2023-11 | 简易应用启动器 | ✅ Cardputer | 无 | 停滞 | 新 |
| [KyleBing/m5stack-cardputer-sparks](https://github.com/KyleBing/m5stack-cardputer-sparks) | 39 | 2026-11-09 | 2026-07 | 40+ 应用固件（Cardputer ADV） | ✅ 明确 ADV | 视应用 | 活跃 | √ |
| [lunalna/HydraOS](https://github.com/lunalna/HydraOS) | 27 | 2024-07-22 | 2023-12 | 早期 Micro OS（原 WauHundeland/HydraOS） | ◐ | 视设备 | 停滞 | 新 |
| [XxYouDeaDPunKxX/Cardputer-CodeSpace-Os](https://github.com/XxYouDeaDPunKxX/Cardputer-CodeSpace-Os) | 2 | 2026-11-13 | 2026-11 | Codespaces 远程桌面客户端（WIP） | ✅ Cardputer ADV | 必须外接 2.8" 触屏 | 新/极早期 | 新 |

### C. AI 语音 / 代理

| 仓库 | star | 最后提交 | 建仓 | 定位 | ADV/无PSRAM | 外接/依赖 | 状态 | 本地 |
|---|---|---|---|---|---|---|---|---|
| [dakshaymehta/cardputer-claude-os](https://github.com/dakshaymehta/cardputer-claude-os) | 210 | 2026-07-01 | 2026-05 | Claude 代理 OS：BLE Buddy + 语音推送对话 | ◐ Cardputer | 需联网 + Claude API | 放缓 | 新 |
| [bryant24hao/ClawPuter](https://github.com/bryant24hao/ClawPuter) | 160 | 2026-03-19 | 2026-03 | 像素桌面伴侣：AI 聊天/语音/天气 | ◐ Cardputer ESP32-S3 | 需联网/API | 放缓 | 新 |
| [therezor/cardputer-ai](https://github.com/therezor/cardputer-ai) | 136 | 2026-09-25 | 2026-06 | 完全离线小 LLM（8M 参数 Q4，约 196ms/token） | ✅ 明确 no-PSRAM，原版/ADV 同固件 | 无（模型在 flash，免 SD/账号） | 放缓 | 新 |
| [lichen79/xiaozhi-cardputer-adv](https://github.com/lichen79/xiaozhi-cardputer-adv) | 3 | 2026-05-31 | 2026-05 | 小智语音助手移植（ES8311 codec） | ✅ 明确 ADV | 需联网 + 语音服务 | 放缓 | √ |
| [Lewis-Peter/cardputer-adv-firmware](https://github.com/Lewis-Peter/cardputer-adv-firmware) | 2 | 2026-10-08 | 2026-10 | 40 应用固件（LoRa/GNSS/BLE/Remote ID） | ✅ 明确 ADV | LoRa/GNSS 模块 | 新 | √ |

### D. 遥控器 / 游戏机 / 音乐 / 通信（玩法完全不同）

| 仓库 | star | 最后提交 | 建仓 | 定位 | ADV/无PSRAM | 外接 | 状态 | 本地 |
|---|---|---|---|---|---|---|---|---|
| [geo-tp/Ultimate-Remote](https://github.com/geo-tp/Ultimate-Remote) | 239 | 2026-10-30 | 2024-06 | 万能红外遥控器，3498 码库/636 品牌 | ✅ ADV/ZERO | 内置红外 | 活跃 | √ |
| [geo-tp/Cardputer-Game-Station-Emulators](https://github.com/geo-tp/Cardputer-Game-Station-Emulators) | 265 | 2026-06-01 | 2025-10 | 10 种主机模拟器（NES/SNES/GBA…） | ◐ Cardputer | microSD 存 ROM | 放缓 | √ |
| [CHARL3X/GLIDE-Synth-Cardputer-ADV](https://github.com/CHARL3X/GLIDE-Synth-Cardputer-ADV) | 136 | 2026-11-25 | 2026-06 | 口袋音乐合成器（经 Launcher 安装） | ✅ Cardputer ADV | 无 | 活跃 | 新 |
| [urtubia/miniacid](https://github.com/urtubia/miniacid) | 119 | 2026-02-10 | 2025-11 | Acid 风格迷你 groovebox | ✅ Cardputer ADV | 无 | 放缓 | 新 |
| [m0rg0t/catputer](https://github.com/m0rg0t/catputer) | 13 | 2026-11-18 | 2026-09 | 离线生成式 lofi 电台 + 像素猫 | ✅ Cardputer ADV | 无 | 新 | 新 |
| [Stachugit/MeshCore-Cardputer-ADV](https://github.com/Stachugit/MeshCore-Cardputer-ADV) | 147 | 2026-01-28 | 2026-01 | MeshCore 通信客户端 | ✅ Cardputer ADV | 必须 LoRa 模块 | 放缓 | 新 |
| [d4rkmen/plai](https://github.com/d4rkmen/plai) | 203 | 2026-07-27 | 2026-02 | 独立 Meshtastic 节点 | ✅ Cardputer ADV | 必须 LoRa 模块 | 放缓 | √ |
| [868meshbot/Saitama](https://github.com/868meshbot/Saitama) | 19 | 2026-11-17 | 2026-05 | Meshcore 离线消息机 | ◐ ADV 提及，主 TDeck | 必须 LoRa 模块 | 活跃 | 新 |
| [C5Lab/M5MonsterC5-CardputerADV](https://github.com/C5Lab/M5MonsterC5-CardputerADV) | 257 | 2026-11-01 | 2025-12 | MonsterC5 扩展板 + JanOS | ✅ Cardputer ADV | 必须外接扩展板 | 活跃 | 新 |

> 状态判定：最后提交在 2026-08 之后=活跃；2026 上半年=放缓；2025 年及更早=停滞。所有值实查于 2026-11-26。

## 三、和 Bruce 比：谁能比、谁在哪一点超过、谁玩法不同

**能在"攻击工具"正面比肩的，只有一个半：**
- **Evil-M5Project**（2951）是唯一在模块数量（90+）和协议广度（NFC/Sub-GHz/LoRaMesh/GPS）上能压过 Bruce 的。它比 Bruce 强在"协议面宽 + 外接生态完整 + Web Flasher 30 秒刷机"；Bruce 比它强在"开箱即用（不买 Cap 也能玩）+ 中文深度汉化 + 单固件稳定"。Bruce 7412 star 仍是这个品类的绝对头部。
- **m5_crystal_firmware**（116）是轻量替代，功能够用、活跃，但体量和生态远不及 Bruce。
- **ESP32Marauder**（13241 star 最高）和 **NEMO**（1335）名气大，但前者主战场是 JustCallMeKoko 自有硬件（Cardputer 上是移植分支），后者主战场是 M5StickC；都不是"Cardputer 上的 Bruce 替代品"。

**在某一点上超过 Bruce 的：**
- 多系统/桌面体验：**NucleoOS**（浏览器桌面 + 50+ 应用 + 模拟器，Bruce 没有这一层）。
- 离线 AI：**cardputer-ai**（唯一能在无 PSRAM 的 Cardputer 上跑离线 LLM）；Bruce 无本地 AI。
- 红外遥控：**Ultimate-Remote**（3498 码库）；Bruce 的红外能力偏工具性，不如专用码库。
- 模拟器：**Cardputer-Game-Station-Emulators**（10 主机）；Bruce 只带小游戏。
- 多固件管理：**bmorcelli/Launcher**（250+ bin）；Bruce 是单固件，不管理其他系统。

**玩法完全不同、不要拿来当 Bruce 替代的**：游戏机（模拟器/GLIDE/miniacid/catputer）、AI 语音代理（Claude OS/ClawPuter/小智）、遥控器（Ultimate-Remote）、启动器多系统（Launcher/NucleoOS/Picoware/AREA512）、Mesh 通信（plai/Saitama/MeshCore，都要 LoRa）。

## 四、遗漏核对

核对了两个权威清单：
- `terremoth/awesome-m5stack-cardputer`（809 star，2026-11-18）——本轮新发现的项目主要由它补全：NucleoOS、HydraOS（↳lunalna，已停滞）、BerylliumOS（↳Micro）、Saitama、PDAputer、catputer、CodeSpace-OS 等。
- `ru84r8/Cardputer-firmware-list`（124 star，2024-06）——偏早期，列出的 NEMO / Marauder / pr3y/Bruce 已在本表覆盖。

清单内还有若干 star 极低（<10）或纯单功能小游戏/资料页（PDAputer、tinyKnight、Sun Rider、Doom 移植、C64 模拟器、SSH/Telnet 客户端、WebRadio 等），本表未逐一列出——它们不构成"值得关注的固件生态"层级。清单中 `pr3y/Bruce` 已迁移到 `BruceDevices/firmware`，为本表 Bruce 条目。

**核对限制**：star/时间为 GitHub API 实时值；"ADV 适配/外接模块"判断来自各仓库 README 声明，未做实机刷机验证（按任务要求不动设备）。