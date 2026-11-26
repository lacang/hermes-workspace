---
permalink: vault/03-research/设备/agent工作台-页面与交互方案
title: Cardputer ADV Agent 工作台 — 页面与交互方案
type: note
---

# Cardputer ADV Agent 工作台 — 页面与交互方案

调研＋方案，核对日期 2026-11-26。外部事实均带 URL；凭据 [REDACTED]，本文不写任何口令、token 明文。

## 结论先行

做**独立固件**（不是 Bruce 的一个 app），一块 ADV 当"挂在眼前的 agent 状态副屏"，5 个页面轮播，第一版先做 3 个。

- **页面**：①总览/心跳 ②Cron 任务 ③Token/额度 ④需要你（待审批/卡住） ⑤日志流。第一版做 ①②③，④⑤留接口。
- **轮播**：默认 8 秒/页；紧急事件（任务卡住、审批请求）立即抢占并停留 15 秒；短按 G0 下一页、长按 G0 进语音、摇晃/倾斜翻页。
- **语音**：**按住 G0 说话（push-to-talk）+ 云端 ASR**，走宿主桥接；**本机唤醒词不做**——ADV 无 PSRAM，小智项目已证实唤醒词跑不起来。
- **姿态**：BMI270 已确认能读加速度/陀螺仪；翻页用"轮询加速度做摇晃/倾斜"（我们固件里已有现成代码），点击/自由落体中断列为待验证。
- **数据**：全部经**宿主采集器**汇总成一个 JSON，ADV 只拉取和显示（"哑显示器"模式），凭据留在电脑/服务器，不进设备。
- **启动器**：M5Launcher（bmorcelli/Launcher）做主引导，Bruce 和工作台各做一个 bin 放 SD 卡，开机按键选。ADV 支持有旁证，但需真机确认（见文末）。

---

## 一、别人在做什么（用户点名要的清单）

### 1.1 大屏/网页类 agent dashboard（看显示什么字段）

| 项目 | 实时显示 | 来源 |
|---|---|---|
| worldmonitor（91k★） | 全球新闻、地缘政治、价格等实时情报大屏 | https://github.com/koala73/worldmonitor |
| opik（23k★） | LLM/agent 的 trace、评测、监控 | https://github.com/comet-ml/opik |
| SigNoz（32k★） | OpenTelemetry 原生可观测，含 AI agent | https://github.com/SigNoz/signoz |
| gatus（12k★） | 开发者状态页、告警、故障 | https://github.com/TwiN/gatus |
| Pulse（657★） | 78 个 AI 编码工具的剩余额度环 + 重置倒计时，贴屏幕边缘 | https://github.com/qunqin24/Pulse |
| ai-usage-monitor | 5 小时/周额度、今日 token（in/out/cache）、请求数、成本估算、75%/90% 变色 | https://github.com/bounce12340/ai-usage-monitor |

### 1.2 桌面小屏 agent 面板（最直接的对标）

这一类就是"挂在显示器边上的小屏 + 麦克风，用来看状态、看配额、审批、按住说话"——和本地调研结论完全吻合。

| 项目 | 硬件 | 页面/实时字段 | 交互 | 来源 |
|---|---|---|---|---|
| **VibeStick**（77★） | M5StickS3 | agent 状态、5H/7D 用量、提醒 | **按住说话**，云端 ASR 转文字进 Mac | https://github.com/GaryGaryyy/VibeStick |
| **CodeBuddy**（Anthropic 系） | StickS3 | 状态、审批、设置、离线屏 | BLE 桥接 Mac，审批移到硬件 | https://github.com/CharlexH/CodeBuddy |
| **TaskHub for StickS3**（v2.2） | M5StickS3 | 多 Mac 任务列表：运行中/需要输入/刚结束、token/turn 用量 | BtnA 切任务、BtnB 在 Mac 打开源 app，屏在刷新间睡眠 | https://github.com/sheepxux/Taskhub-for-StickS3 |
| **claude-stick-buddy** | M5StickS3 | 权限弹窗、当前会话/周额度百分比+倒计时、电量 | 按钮批准/拒绝，**摇一摇清除**，像素宠物动画 | https://github.com/MAXXTANG/claude-stick-buddy |
| **codelight**（74★） | 桌面屏/手机/GNOME/KDE/VSCode | 状态、usage、**审批权限**、回答问题、跟会话 | 离开键盘时远程批准、应答 | https://github.com/henrikekblad/codelight |
| **Agent Needs You** | LilyGO T-Display S3 AMOLED | 眼睛表情表示 working/needs you/your turn/idle，旁边显示状态、项目、停留时长、消息 | 按紧急度轮播：needs you 15s / working 8s / your turn 4s，按钮翻页 | https://github.com/AncientiCe/agent-needs-you |
| **Agent Desk**（中文） | Waveshare ESP32-S3 触屏 | 会话列表（运行/刚结束/空闲）、额度周期与重置、数据过期提示 | 触控进详情；**只读屏，不审批**；电脑采集、屏只显示 | https://github.com/EESheep/agent-desk |
| **agent-oracle** | CYD / ESP32-S3 | 标题、状态词、颜色、最多 5 行 label/value | 设备"哑"化：轮询 `GET /status/{key}`，改内容只改服务器不刷机 | https://github.com/vanniaxel06/agent-oracle |
| **harness-c3** | ESP32-C3 + 240×240 圆屏 | 每个 agent 一个状态环、名称、引擎/机器、摘要、全局计数；问题屏 | A 短按切下一个、长按打开、B 返回；答题回传 | https://github.com/Silexemple/harness-c3 |
| **claude-panel** | 3.5 寸 USB 屏 | 官方限额、活跃会话名+状态点、token 计数、像素宠物（跑/出汗/蓝感叹号） | 等待输入时闪蓝"!" | https://github.com/KonradLe/claude-panel |
| **Nimbus** | ESP32-S3 + 45 LED 环 + 2.8 寸触屏 | 状态灯（按会话分环段）+ 自托管 AI（语音/Telegram/长期记忆） | 加密蓝牙，BYOK | https://github.com/ristllin/Nimbus |
| **DeskPet** | ESP32-S3 AMOLED 2.16 | 宠物状态机 idle/listening/transcribing/speaking + 用量/时钟/番茄钟 + 灯控 | 按住左键录音、松手转写、语音回话；ASR/TTS 在 Mac | https://github.com/GitHubxsy/DeskPet |
| **claude-monitor-esp32** | ESP32 + SSD1306 OLED | Claude Code 状态上屏、需要输入时蜂鸣、红灯闪 | hook 自动接，WiFi 局域网 | https://github.com/alonw0/claude-monitor-esp32 |

### 1.3 M5Stack / Cardputer ADV 生态里的现成项目

- **PocketDeck**（0.10.0，Cardputer ADV 专用）：从零写的键盘优先系统 deck，含状态栏、快速设置、BLE HID 键盘、Pocket SSH、GPS、LoRa、MP3/WAV、**三页双语 BMI270 运动仪表**、时间/天气/诊断。关键工程细节：**用 8-bit 索引后备缓冲替代 RGB565，在无 PSRAM 的机器上省约 31KB 运行堆**。来源 https://github.com/4833675/PocketDeck
- **xiaozhi-cardputer-adv**（v0.2）：ADV 中文语音助手，按住 G0 说话、双击 G0 呼出；明确写"无本机唤醒词，因无 PSRAM"。来源 https://github.com/lichen79/xiaozhi-cardputer-adv
- **maz-pocket**：Cardputer ADV 独立固件，"Pocket voice capture, launches via M5Launcher"——M5Launcher 在该机型上可用的旁证。来源 https://github.com/manazoid4/maz-pocket
- 本地已调研结论（不重复查）：`StickS3社区固件调研.md` 已锁定"给 AI 编程代理做挂在显示器边上的小屏和麦克风，用来审批、看配额、按住说话"这个方向；`ADV功能热力图与整合方案.md` 已定 BMI270/麦克风/射频各页的热度与自研优先级。本方案直接继承，不重做。

**三种数据来源模式（决定我们怎么接）**：①电脑采集 → USB 串口推给屏（Agent Desk LCD-7）；②电脑采集 → 局域网 HTTP（Agent Desk AMOLED、TaskHub）；③屏轮询一个极简 JSON 端点（agent-oracle）。**共同原则：凭据只在电脑，设备只收状态快照，不做 agent 本体。**

---

## 二、ADV 硬件能读到什么（基于 spec 与本地源码）

### 2.1 BMI270 六轴 IMU

- 官方规格：加速度 + 角速度（陀螺仪）双传感器，片上有运动触发中断；特性含 significant/any/no-motion、stationary、wrist wake、步数、activity-change、flick in/out；**2 路数字中断**；单/双/三击（tap）与低 g（自由落体）、方向检测在 Bosch 应用笔记里有完整寄存器配置。来源：https://www.bosch-sensortec.com/media/boschsensortec/downloads/datasheets/bst-bmi270-ds000.pdf 、https://www.bosch-sensortec.com/media/boschsensortec/downloads/application_notes_1/bst-bmi270-an002-01.pdf （核对 2026-11-26）
- ADV 上：**BMI270 @ I²C 0x69**（资料表核对，SDO 被拉高；我们旧固件按 0x68/芯片 ID 0x24 读通过，两个地址都见过，接驱动时要实测确认用哪个）。来源 https://github.com/developing-today/hardware-doc/blob/main/devices/m5stack/cardputer-adv/README.md
- 我们能立刻用的：本地 `app_motion.cpp` 已实现"加速度 → 一阶低通估重力 → 残差模长当振动量 + 横滚/俯仰 + 摇一摇计数"，进页日志 `SELECT MOTION` 真机导航通过（见 `Cardputer-ADV-刷机台账.md` v0.4 / 其余功能页验证段）。**姿态翻页直接复用这段轮询逻辑，不必新写驱动。**
- 姿态角：加速度可估静态横滚/俯仰；航向角需要陀螺仪积分（会漂移）或磁力计，ADV 无磁力计——**不做航向角**。

### 2.2 麦克风与音频路径（纠正一个口径）

- 官方：ES8311 codec + 高 SNR MEMS 麦克风 + NS4150B 功放 + 1W 喇叭 + 3.5mm 耳机口。来源 https://shop.m5stack.com/products/m5stack-cardputer-adv-version-esp32-s3
- 资料表核对：ADV 的麦克风是 **MSM381A3729H9BP 模拟 MEMS，进 ES8311 的 ADC**；**PDM 麦克风是老款 Cardputer v1.1 的 SPM1423**，ADV 已换掉。用户说的"PDM 麦克风"按老款记忆，方案按模拟 MEMS → ES8311 写。同一来源见上条 hardware-doc URL。
- 语音可行路径：本地 `app_sound.cpp` 已实现"Mic 采 512 点 @16kHz → Hann 窗 → radix-2 FFT"，进页日志 `mic en=1 rate=16000` 真机确认麦克风硬件可用。来源 同上台账。
- **本机关键词唤醒：不可行。** 小智 ADV 移植明确写：无 PSRAM，连最轻的 WakeNet9s 都放不下（Wi-Fi + 音频 + UI 之后没有足够连续内存），只能按住 G0 说话。Seeed 的 ADV port 同样把 push-to-talk 的语音note经配对会话送到主机、文字回复滚屏。来源：https://github.com/lichen79/xiaozhi-cardputer-adv/releases/tag/v0.2 、https://github.com/Seeed-Projects/seeedstudio-muse-gadget-sdk/blob/main/esp32/devices/README.md
- 结论：语音 = **按住 G0 采集 → 宿主桥接做云端 ASR → 走 Hermes API → 文字/ES8311 喇叭回话**。ASR 可先用 VibeStick 推荐的 SiliconFlow（有免费额度）思路，Key 留宿主。

### 2.3 屏幕与无 PSRAM 约束

- 1.14 寸 ST7789V2，240×135，4 线 SPI（M5GFX 走 3 线）；ESP32-S3FN8，8MB Flash，**无 PSRAM**，512KB SRAM。来源：官方商店 URL 同上 + hardware-doc URL 同上。
- 显示约束（照抄已验证做法）：**8-bit 索引色后备缓冲**（PocketDeck 实测比 RGB565 省约 31KB 堆）；小 M5Canvas 离屏再 push，不做全帧 RGB565；中文字用已验证的 12/16px 字库，一行约 15 字（16px 时），不引 LVGL；页面峰值缓冲控制在 10KB 内。来源 https://github.com/4833675/PocketDeck + 本地 `Cardputer-ADV-刷机台账.md` v1.1.2t 的 L3/L4 优化记录。

### 2.4 我们自己的实时数据源（本机实测，可直接接）

| 数据 | 来源 | 实测结构 |
|---|---|---|
| Cron 任务列表 | `/opt/data/cron/jobs.json` | 145 个任务；字段 `id/name/prompt/model/schedule/schedule_display/enabled/state/...` |
| Token 消耗审计 | `/opt/data/cron/usage_audit.jsonl` | 每行 `ts/job_id/prompt_tokens/completion_tokens/total_tokens/model/duration_ms/error` |
| 任务产出 | `/opt/data/cron/output/<job_id>/` | 每任务目录，`usage_audit.jsonl` 的 job_id 对应 jobs.json 的 id |
| Hermes 对话 API | `127.0.0.1:8642/v1/chat/completions`，model=`hermes-agent`，Bearer `API_SERVER_KEY` 在 `/opt/data/.env` | `GET /v1/models` 实测 200；只监听本地，外部需经容器内 relay `api_relay.py`（0.0.0.0:8643）反代 |
| 设备健康 | 宿主机 `/srv/beat/devices.json` 与 `/srv/beat/logs/` | 实测 2 台，含 `fw/heap/up` 等 |
| 总册/密钥页 | `http://120.53.91.20/keys/` | 实测 401（vault 口令保护），**不适合设备直接拉**，由宿主采集器带凭据取 |

核对日期均为 2026-11-26。所有凭据 [REDACTED]。

---

## 三、方案

### 3.1 整体架构（哑显示器模式）

```
ADV（只显示、只发按键/语音片段）
   │  HTTP GET /status   （局域网，或 USB 串口兜底）
   ▼
宿主采集器（Python，常驻）：读 jobs.json + usage_audit.jsonl + /srv/beat + /keys
   │  汇总成一个小 JSON（<2KB），凭据只在这里
   ▼
ADV 画页面；按住 G0 的语音片段 → 宿主 ASR → Hermes API → 回文字/喇叭
```

为什么这样：Agent Desk、CodeBuddy、TaskHub、agent-oracle 都这么干——设备上不放凭据、不跑 agent。我们已有 Hermes API 和 cron 输出，改造量在宿主采集器，不在固件。

### 3.2 页面清单（建议 5 页，字段/来源/刷新/约束）

**P1 总览/心跳**
- 显示：本机 fw / heap / 在线时长，宿主机状态（API/反代/总册 200 或 401 标记），NTP 时钟，设备 IP。
- 来源：`/srv/beat/devices.json`、宿主采集器探针。
- 刷新：10 秒。
- 约束：4 行大字，16px， heap 用 KB 显示；状态用色块（绿/黄/红）不用长文本。

**P2 Cron 任务**
- 显示：启用任务数、运行中数、下次触发任务名+时间、最近失败数；短按切"运行中/待触发/失败"三个子视图。
- 来源：`/opt/data/cron/jobs.json`（`enabled/state/schedule_display/name`）。
- 刷新：30 秒。
- 约束：任务名截 8 个汉字，一屏 4 行；不显示 prompt 全文。

**P3 Token/额度**
- 显示：今日总 token、本月累计、最近一次 job 的 token/耗时、按 job 的 top3 消耗、错误数；75%/90% 变色（照 ai-usage-monitor）。
- 来源：`/opt/data/cron/usage_audit.jsonl` 聚合。
- 刷新：1 分钟（token 审计本身非秒级，刷新再快无意义）。
- 约束：数字用等宽大号，中文标签 12px；成本换算需要价格表，第一版只显 token 不显金额。

**P4 需要你（待审批/卡住）**〔第二版〕
- 显示：等待输入的任务、审批请求数、卡住时长；模仿 Agent Needs You 的紧急度与蓝"!"。
- 来源：jobs.json 的 `state` + 宿主审批队列（现成 Hermes 审批机制）。
- 刷新：5 秒（抢占式，不轮播也能弹）。
- 约束：一屏一条，消息截 12 字。

**P5 日志流**〔第二版〕
- 显示：最近 5 条日志尾部，按来源着色。
- 来源：`/srv/beat/logs/`、`/opt/data/cron/output/<job_id>/`。
- 刷新：10 秒。
- 约束：12px，横向滚动慢速跑马灯；不做全文浏览。

### 3.3 轮播逻辑

- 默认 **8 秒/页**，顺序 P1→P2→P3→(P4→P5 若有)。
- **打断**：P4 出现"需要你"立即抢占，停留 15 秒；期间按 G0 短按进入下一页可手动跳过。
- **操作**：短按 G0=下一页，长按 G0（≈1 秒）=语音页；左右键翻页；摇晃=下一页、向左/右倾斜=上/下一页（倾斜阈值要现场调）。
- 借鉴 Agent Needs You 的紧急度停留时长（needs you 15s / working 8s / done 4s），我们简化成 15/8 两档。

### 3.4 语音互动

- **按住 G0 说话，松手发送**（push-to-talk）；双击 G0 进语音页。理由：本机唤醒词被硬件否定（小智实测）。
- 采集：复用 `app_sound.cpp` 的 I2S 采样链，16kHz；云端 ASR（先用 SiliconFlow 思路，Key 留宿主）。
- 回复：默认在屏幕出文字（省电、不扰民）；喇叭播报作为可选项（ES8311 + NS4150B 已可用）。
- 桥接：宿主把语音片段送 ASR → 文本送 Hermes API（`/v1/chat/completions`，model `hermes-agent`）→ 结果回屏。

### 3.5 姿态互动

- **可做（已验证基础）**：轮询 BMI270 加速度做摇晃计数与倾斜方向，用于翻页；本地 `app_motion.cpp` 已有横滚/俯仰 + 摇一摇代码。
- **待验证**：Bosch 单/双击（tap）、任意运动、自由落体中断——寄存器配置在应用笔记里有，但要确认 M5Unified/我们的 I²C 驱动能否配 INT 引脚并稳定触发；第一版不依赖它。
- 不做：航向角（无磁力计，陀螺仪积分会漂）。

### 3.6 能做 / 要先验证（不把没验证的写成已可用）

**能做（有真机或 spec 证据）**：BMI270 加速度读取与摇晃/倾斜（本地进页验证）；麦克风采集（本地 `mic en=1 rate=16000`）；因无 PSRAM 否决本机唤醒词（小智官方 README）；屏幕布局约束（PocketDeck 同机型 8-bit 缓冲）；数据读取（本机 API 200、jobs.json/usage_audit 结构实测）。

**要先验证**：
1. **ADV 的 WiFi/STA 联网稳定性**——台账 2026-11-26 记录"无 PSRAM 的 ADV WiFi 层起不来"（STA 自启未打通）。第一版优先做 **USB 串口同步**（Agent Desk LCD-7 模式），WiFi 作为备选，不把联网写成默认可用。
2. 姿态翻页阈值：摇晃/倾斜多久算一次，需真机调；中断式 tap 需驱动验证。
3. 云端 ASR：SiliconFlow 账号/key、登录态与配额，需实测；Hermes API 只本地监听，设备访问路径（relay 8643 或宿主桥接）需选定。
4. 语音回话经 ES8311 喇叭的音量/回声，未测。
5. M5Launcher 在本机型的实际引导与按键 fastboot：有旁证（maz-pocket 等），未真机验。

### 3.7 最小可运行第一版（先做 3 个页面）

1. **P1 总览/心跳** — 验证采集器→设备链路是否通。
2. **P2 Cron 任务** — 验证 jobs.json 字段映射与翻页。
3. **P3 Token/额度** — 验证 usage_audit.jsonl 聚合与刷新。

配套最小交互：短按 G0 翻页 + 摇晃翻页；语音和 P4/P5 第二版再上。第一版用 **USB 串口同步**绕开 WiFi 风险。

### 3.8 与现有固件（Bruce 深度汉化版）的关系

**建议：独立固件，不做 Bruce 的 app。** 依据：

- 工作台是"常驻轮播 + 定时拉数据 + 按键/语音事件"的另一套主循环，和 Bruce 的安全工具菜单不是一类；Bruce 现场已是 5,028,816 字节的逐条全量汉化包（字典 1231 条），在其内部加页面要按 Bruce 自己的 app 机制重编，收益低。
- 独立固件可以照抄 Bruce 已验证的中文 12/16px 字方案与 8-bit 缓冲，不丢中文能力。
- 代价：要自己做启动/按键/显示骨架；用启动器切换可把"想用 Bruce 时用 Bruce"的成本降到一次按键。

若日后确有必要并回 Bruce，路径是"新增一个 app + 复用字典"，但那是第二选择。

### 3.9 多系统启动器共存（用户已确认要）

- **M5Launcher（bmorcelli/Launcher）**：支持大量 ESP32 设备，含键盘类设备的**快捷键绑定**与开机 **fastboot**（开机按键直接进某个已装固件），SD 卡放多个 bin，开机选择。来源 https://github.com/bmorcelli/Launcher
- 本机旁证：`maz-pocket`（Cardputer ADV 固件，"launches via M5Launcher"）、`takt`（ADV 鼓机，经 launcher 安装）、`PHANTOM-OS`（ADV 30+ app 系统）、`pocket-wui`（ADV SD 卡网页管理器）都存在，说明 ADV 生态已在用该启动器。来源分别为 https://github.com/manazoid4/maz-pocket 、https://github.com/GhostBeacon/takt 、https://github.com/tkaminski21-beep/-PHANTOM-OS- 、https://github.com/AFetisa/pocket-wui
- 共存方案：①刷 M5Launcher 到 0x0；②把 `Bruce-汉化逐条全量-v1.17-zh-full.bin`（现有干净成品）和 `AgentWorkbench-v0.1.bin` 放 SD 卡；③开机不按键进上次固件，按键 fastboot 进工作台或 Bruce；SD 卡内的 bin 可经启动器 OTA/SD 安装，不用每次插 USB。
- **待验证**：本机型 fastboot 键位（G0 还是方向键）与 SD 卡分区（小卡更稳，README 建议），真机走一遍。

---

## 四、来源与核对日期

全部外部 URL 核对日期 **2026-11-26**；本地资料为 `/opt/data/workspace/03_Research/设备/` 下既定文档，本机接口为当日实测。凭据一律 [REDACTED]。

- GitHub 仓库搜索经 API 实测（token 在 `/opt/data/.github_token`），9 组查询，关键词：agent dashboard / AI agent monitor / claude code monitor screen / xiaozhi cardputer / esp32 ai agent status display / vibe stick AI agent / M5Stack cardputer dashboard 等。
- 关键 URL 已在正文逐条给出，不重复罗列。

**边界**：本次只调研＋出方案＋落文档，未刷机、未改设备、未改现有固件台账；未向用户提问。所有"能用/待验证"按证据分级写明，未把计划写成已完成。
