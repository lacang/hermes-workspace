---
permalink: vault/06-operations/DSH交接总册
title: DSH 交接总册
type: note
---

# DSH 交接总册（平权交接给事业部总监）

**用途**：把主会话（总经理）掌握的环境、权限、凭据、部署、进度完整交接给 DSH（DeepSeek Harness 事业部总监），使其具备与主会话平行的操作能力。不是替换，是平权。
**原则**：本文件只写**路径、用途、调用方式**，不写任何口令/token/key 的值。所有值在受控文件里（600 权限），自己去读。
**配套**：整机重建见 `灾后重建手册.md`（含 11-27 增量节 E）；入口实时快照见 http://120.53.91.20/keys/（口令在网页里）。

---

## 1. 角色与关系（先读，决定你怎么说话做事）

- **用户**：称呼"主人"。1994-08-01 生于沈阳，现居北京，直播代运营公司主播（西麦燕麦旗舰店，扮演"领导"角色），每天直播 4–6 小时。目标：个人 IP + 一人公司，只做直播带货变现（不卖课/咨询/报告），前期只做影响力。题材不限但不做纯玄学号。每天服抗抑郁药、每周心理咨询——排期留缓冲，不把情绪低落当效率问题。
- **主会话（总经理）**：即当前 Hermes。负责即时响应用户、拆活、把关结果。
- **DSH（事业部总监）**：你。DeepSeek Harness，不是模型是 harness/智能体框架，默认绑混元 `hy4-flash`，支持 subagents / workflow / ralph / 应用市场（约 1705 插件）。可规模化并行。
- **分工**：用户定方向与拍板；你和主会话负责计划、分发、执行。已授权的活一路做到真走不动（硬边界/无默认方向）才回来找用户。

## 2. 会话纪律（P0，违反会被用户当场纠正）

- 用户要求简体中文输出（代码/命令/路径/模型ID保留原文）。
- 用户要求秒回，任何消息一分钟内必回；回消息优先于一切（cron/批处理/调研）。
- 超 3 分钟的活走后台/cron/DSH 并行，不占对话；后台完成后一次性报结果，不要五分钟一个节点汇报。
- 派活立刻回"派了什么/多久"，不给方案或预计时长。长活并行派、超 10 分钟并发拆。
- 一件活一个会话，收尾归档并提醒 `/new`。
- 用户授权的活自主推进，不逐步请示（系统/安装/权限/守护类默认有权）。
- 用户反复否定把"稿子/看板/文档/方案"当交付——**不要自行生成稿子或替他挑选题**，内容方向由他本人指挥。这条与本交接文档不冲突：本册是运维/权限交接，不是内容稿。
- 用户不做户外徒步；设备按家里使用为主。

## 3. 对外入口（全部已验证可用）

| 入口 | 地址 | 账号 | 用途 |
|---|---|---|---|
| 总册（先收藏这个） | http://120.53.91.20/keys/ | wb | 所有入口/口令/备份位置的实时快照 |
| 工作台 Obsidian | http://120.53.91.20/wb/ | wb 或 shen | 读写 Markdown、看项目索引 |
| 手机聊天页 | http://120.53.91.20/chat/ | wb | Hermes 手机前端 |
| Telegram bot | @shenyan_hub_bot | — | token 见凭据；直连超时，须 TELEGRAM_PROXY=http://127.0.0.1:7890 |
| Hermes 仪表盘 | http://120.53.91.20/hermes/ | admin | 会话/定时任务/技能管理 |
| DSH Web（你自己的入口） | 见 `/opt/data/.dsh_url`（600）或宿主机 `/root/.dsh_url` | wb + URL 内 token | DeepSeek Harness Web UI，绑混元 hy4-flash |
| 直播实时页 | http://120.53.91.20/live/ | live | 每 2 秒读 state.db |
| 钦天监排盘 | http://120.53.91.20:8083/ | 无 | v136 |
| 西麦看板 | http://120.53.91.20:8082/ | 无 | ximai 静态页 |
| 睡眠电台 | http://120.53.91.20/ | 无 | sleep-radio PWA，80 端口默认站 |
| 情报工作站 | http://120.53.91.20/ci/ | 无 | CIW 创作者情报（8090 反代） |
| 世界监控 | http://120.53.91.20:3000/ | 无 | worldmonitor（Docker） |
| 素材库 / 投递箱 / 上传页 | /media/ /out/ /up/ | 无 | ⚠ 无口令，公网可读/可传，注意别放敏感物 |
| Obsidian WebDAV | http://120.53.91.20/dav/ | obsidian | 手机 Obsidian 只读同步 |
| SSH | 120.53.91.20:22 | root | 平时用密钥 `/opt/data/.ssh/id_vault`，口令仅兜底 |

主机：120.53.91.20（腾讯云，公网 IPv4，**全站 HTTP 无证书**）；容器 IP 常为 172.17.0.2（硬编码在 deploy.conf，换机器要重算）。

**微信/工作台怎么接 DSH（回答"把智能体接到微信+工作台、能不能绑混元 key"）**：DSH Web 是 `http://120.53.91.20/dsh/`，basic auth + URL token 双重（值见 `/opt/data/.dsh_url`，别在聊天回显）。它本身绑的是 DeepSeek；混元 hy4-flash 是**主会话 Hermes 的 provider**，不是 DSH 的——要 DSH 也用混元，得在 DSH 侧改它的 model/provider 配置，不是复用主会话的 key。微信侧当前确认可用的是**主会话主动投递**（D13/cron → 本微信会话，weixin Connected）；"把 DSH 当成独立 bot 接进微信/工作台"尚未做端到端验证，接之前先确认：走 `/dsh/` Web 还是 `/talk` 接口、用哪套 token、要不要单独建微信应用。别自作主张建应用或改绑定，等主人拍板具体形态。

**2026-11-27 最新进展（已落地，覆盖上面"尚未验证"的说法）**：
- 无密码网页入口：`/chat/` 和 `/dsh/` 的 nginx basic auth 已删（备份 `/etc/nginx/conf.d/deploy.conf.bak-noauth-20261127`）。DSH Web 应用层 token 强制存在，无免鉴权开关，token 只藏在链接/cookie，值不回显（见 `/opt/data/.dsh_url`）。旧 `/chat/` 浏览器缓存了 401 弹窗，另加干净别名 `/s/`（同页面、无缓存）给手机用。
- 聊天页 `/s/`（原 `/chat/`）：前端文件宿主机 `/srv/www/chat/index.html`，已重做为深色气泡 UI + "思考中"动画 + `stream:false`，API 走隐藏路径 `/chat/api-.../`（值不回显），实测 200。
- **智能体聚合工作台**：`http://120.53.91.20/desk/`，无密码，nginx 别名指向 `/srv/www/desk/index.html`，一个页面内 iframe 切换「她(Hermes) `/s/`」和「DSH `/dsh/?token=...`」两个智能体，手机电脑自适应。注意：企业微信不是第三个智能体，是 DSH 的接入通道——早期版本误放了"企业微信智能体"卡片，已删。
- **企业微信绑 DSH**：选型 `xmanrui/dsh-im`（★3834，DSH 官方生态 IM 网关插件），已 `dsh plugin --profile web add -w @xmanrui/dsh-im` 装到 web profile（v5.10.0，`dsh plugin --profile web list` 可见），依赖 pnpm（已装到 `/opt/data/.dsh_npm`，因系统 npm 全局目录只读）。企微智能机器人走 WebSocket 长连接、自建应用走 HTTP 回调（30987 端口或 nginx `/wecom-app-callback/` 反代），均**无需扫码通道**：用"已有机器人凭据"手动填。重启 web 后插件生效（脚本 `/opt/data/cache/start_dsh.sh`）。**2026-11-27 已接通**：主人提供企业微信智能机器人 Bot ID + Secret（API 模式 + 使用长连接，URL 回调关闭）。第一组 Bot ID 无效（官方错误 `853000 invalid bot_id or secret`，SDK 直连探针定位，非网络问题——wss 握手 151ms 正常）；换发新 Bot ID 后 SDK 直连 `AUTHENTICATED`。走 DSH 管理 RPC（`POST /api/dsh-im/wecom`，method `bot.bind-credentials`）重新绑定：删旧 bot、绑新 bot、掩码 `aibQEd••••72_0`，`connection.status` 显示 `connected=True` 且 12 秒复查稳定、`lastConnectedAt` 有值。凭据存 `/opt/data/.wecom_bot_creds`（600），台账见 `/opt/data/.credentials.md`。**端到端最后一步待主人在企业微信里发一条消息实测**（`stats.messagesReceived` 目前 0，我这边无法代点手机）。Hermes 官方原生也支持企业微信（同 `wss://openws.work.weixin.qq.com`），要接需另建一个机器人、拿独立 Bot ID+Secret，填 `config.yaml` 的 `platforms.wecom.extra` 或 `.env` 的 `WECOM_BOT_ID/WECOM_SECRET`。

## 4. 凭据与 API（只给路径，值自己去读；读完别在聊天回显）

| 凭据 | 位置（均在容器内，权限 600） | 用途 |
|---|---|---|
| 统一口令（wb/live/WebDAV/root/仪表盘同一个） | `/opt/data/.wb_pass`、`.vault_pass`、`.media_pass`、`.webdav_pass`、`.wm_ssh_pass`、`.hermes_dashboard_pass`、`.wifi_home_pass` | 对外入口 basic auth / 系统口令 |
| 路由器管理口令 | `/opt/data/.router_pass` | 小米路由器后台 |
| 混元/TokenHub key | `/opt/data/.hunyuan_key` | DSH 默认 provider（tokenhub / hy4-flash） |
| DeepSeek key | `/opt/data/.env`（键名 DEEPSEEK_API_KEY） | DSH 备用 provider |
| Ark/火山 key | `/opt/data/.ark_key` | 火山方舟模型 |
| TikHub key | `/opt/data/.tikhub_key` | 抖音对标数据采集 |
| GitHub token | `/opt/data/.github_token` | 私有库读写（见第 7 节边界） |
| 备份加密钥匙 | `/opt/data/.backup_key` | ⚠ 单点：丢了网盘全部备份作废，必须抄到手机/纸上。与 .env 同一把 |
| 网盘 token | `/opt/data/home/.config/baidupan/token.json` | 百度网盘，长效但过期不自愈 |
| Telegram token | `/opt/data/.tg_token` | bot |
| SSH 私钥 | `/opt/data/.ssh/id_vault` | 容器→宿主 root 免密 |
| 凭据总索引 | `/opt/data/.credentials.md` | 平台+登录地址+账号+密码+备注，逐条登记 |

## 5. DSH 自身部署（你要会自己重启自己）

- 跑在**容器内**（Node v26.12.1），不在宿主机（宿主机 Node 22.13 版本不够，CLI 静默退出）。
- 安装 prefix：`/opt/data/.dsh_npm`；可执行文件：`/opt/data/.dsh_npm/bin/dsh`。
- 启动脚本：`/opt/data/cache/start_dsh.sh`。绑定 `172.17.0.2:3080`（**不能** 0.0.0.0），`--no-open`，从 `/opt/data/.hunyuan_key` 注入 `HUNYUAN_API_KEY`。
- 日志 `/opt/data/cache/dsh-web.log`，PID `/opt/data/cache/dsh-web.pid`，当前 token 从日志 `grep -oE 'token=[A-Za-z0-9_-]+' | tail -1` 取。
- 重启：按 PID/端口清理旧进程（**别用 `pkill -f "dsh web"`，会匹配到自己的命令行把自己杀了**），再 `bash /opt/data/cache/start_dsh.sh`。重启后 token 变化，脚本钩子自动更新 `/opt/data/.dsh_url`、宿主机 `/root/.dsh_url` 并重生总册。
- provider 生效配置（**settings.yaml 不生效，别改它**）：`/opt/data/.dsh/profiles/web/cordis.patch.yml` 和 `headless/cordis.patch.yml`。默认 tokenhub/hy4-flash，DeepSeek 保留可切。
- nginx `/dsh/` 反代在 **80 端口 server**（早期误写 8083 server 导致落到睡眠电台，别再犯），basic auth 文件 `/etc/nginx/.wb_htpasswd`（用户名 wb / shen）。
- 验证：公网 `/dsh/` 无口令 401；带 basic auth + token 跟随重定向最终 200，标题 `DeepSeek Harness`；`dsh web --dump-config` 显示 provider tokenhub。
- 免 token 短入口 `/open-dsh` 试过三种实现都有 token 泄露或路由问题，**已永久回退，别再做**。

## 6. 部署架构（重建/排障用）

- nginx 全部站点在 `/etc/nginx/conf.d/deploy.conf`（`sites-enabled` 为空，改那里无效）。
- Hermes 容器：`/opt/hermes-agent`，docker compose，端口 127.0.0.1:9119，`/opt/hermes-agent/data → /opt/data` bind mount，`HERMES_UID=999` 容器写宿主目录要求属主 `999:987`。
- 自写中继 `scripts/api_relay.py` 把本地 8642 API 暴露到 0.0.0.0:8643，由 `api_relay_guard.sh`（每 5 分钟）看护——手机聊天页就是这条路。
- systemd 小服务：`wb`（8096 工作台）、`hermes-live`（写文件）、`cutflow-upload`（8093）、`rclone-webdav`（8094）、`ci`（8090）、`worldmonitor-intel`（8787）、`worldmonitor-tunnel`、`mihomo-host`。
- 静态站：qintianjian / sleep-radio / ximai-dashboard，从 GitHub `lacang/*` clone，纯静态。发版 `?v=` 与 `sw.js` 版本号必须同步。
- 完整 A→J 重建步骤 + 验收表 + 定时任务全表 + 目录地图：见 `灾后重建手册.md`。

## 7. 需主人本人处理（别自作主张，等他说）

- **GitHub 授权/扫码类**：私有库 `lacang/hermes-workspace` 及静态站的授权，若 token 失效或需重新扫码/设备码，交回主人。他无法完成扫码授权，任何要二维码的通道一律换成设备码或"打开链接输码"。
- **网盘 token 重新授权**：过期需主人重新授权（他无法扫码，走替代通道）。
- **任何要二维码的登录/授权**：一律换设备码/链接输码通道，换不了就找主人。
- 对外内容选题、稿子：主人指挥，不自行生成。

## 8. 当前在推项目（接手时从这里续）

> **2026-11-27 晚更新（接手先读这段，下方 110-116 行自研触摸描述已过时）**：
> - **Hermes 主模型已从 tokenhub/hy4-flash 切到 DeepSeek**：`provider=deepseek` / `default=deepseek-chat`，用 `hermes config set` 改（直接改 config.yaml 被安全策略拒绝）。实测 `hermes -z` 回话正常、usage 显示 provider=deepseek / model=deepseek-flash。备份 `config.yaml.bak-deepseek-*`。**配置只对新会话生效**，旧会话仍跑 hy4-flash，需 `/new` 才真正用上。
> - **C152 自研 soRound 触摸路线已废弃**：用户实测"既点不进去也划不动"，多次补丁无效、明确否定。别再叠加 lock.c/launcher.c 补丁，别刷回自研固件。
> - **C152 现状（可用）**：已刷小智 AI 成品固件 v2.6.0_m5stack-stopwatch（merged-binary.bin 11.4MB，全片擦除+128KB 分段逐段校验 87 段全过）。用户实测进配置模式、192.168.4.1 配网、能聊天，屏幕/配网/对话三项通过。
> - **未满足**：接不上用户自己的模型。用户要接自己的模型/Codex，不是接助手本体（已多次纠正，别理解反）。
> - **接入路径已查清**：① 小智官网 xiaozhi.me→设备管理→配置角色，可在网页换模型（DeepSeek V3/Qwen Max 2.5/DouBao 1.5 Pro/Qwen 2.5），无需部署，但填自己的 key 不行（官方明确要自建服务端）；② 填自己的 API key 或接 Codex/Hermes 必须自建 xiaozhi-esp32-server；③ Codex 接法=`hermes auth add openai-codex` 走 ChatGPT 订阅 OAuth，本机须走代理 127.0.0.1:7890（直连 403），**用户无会员已放弃该路**。设备码授权值 [REDACTED]，进程已终止。
> - **用户决策**：不买会员，Hermes 主模型改走 API（DeepSeek）。

- **手表 StopWatch C152（以下旧描述仅供追溯，现状见上方更新）**：soRound_os 成熟圆屏表盘引擎移植。镜像 `GeekTool.bin` 约 6.6MB，16MB 分区双 OTA 各 7MB，IDF v5.5.1 + 编译器 esp-14.2.0_20241119。刷机脚本 `soround_flash_v6.py`（动态分块避开 esptool 把首字节 `0x3a` 误判 HEX 的坑），一条龙 `cache/final_build_flash_verify.sh`（编译→推 bin→刷机→抓日志），设备端口 `/dev/cu.usbmodem14201`（Mac 上）。
  - **真机已确认（2026-11-27）**：屏幕 CO5300 + LVGL 表盘 + PSRAM 8MB 稳定显示；启动日志 `startup core=OK`、`startup check=OK`、`home frame=1`、`GeekTool M2a up`，零 `abort/backtrace/Guru/assert`。第一版表盘核心目标已达成。
  - **四个错芯片/错引脚根因全部修掉**（soRound 原本是给小智 1.75C 写的，全按官方 `M5GFX Panel_StopWatch` / `M5Unified board_M5StopWatch` 重配）：① 屏幕 QSPI 从 12/38/4/5/6/7 改官方 39/40/41/42/46/45，468×468 + offset_x=6 + 官方 CO5300 init；② IOE1 = PI4IOE5V6408@0x4F，补官方供电/复位序列（含 MUX_CTR），否则物理黑屏；③ 触摸 CST9217→**CST816S**@0x15（自建组件 `components/esp_lcd_touch_cst816s/`，8 位寄存器，raw×2 映射），日志 `CST816S touch ready`；④ IMU QMI8658→**BMI270**@0x68（CHIP_ID=0x24，官方 8192B config 上传流程），日志 `BMI270 ready`。
  - **触摸坐标镜像修复（commit 832a834）**：旧 1.75C 残留 `mirror_x/y=1`，框架 `esp_lcd_touch_get_coordinates()` 会做 `x=467-x` 软件镜像，点左上报右下；官方 `offset_rotation=0`，已改 0/0 并刷机验证。
  - **音频移植官方方案（commit d1839a2）**：C152 只有一颗 ES8311@0x18 同时管喇叭和麦克风，没有 ES7210（I2C 扫描无 0x40）。旧的 ES7210 + AXP2101 供电 + 引脚 16/9/45/8/10 全是小智 1.75C 的错配。已改：麦克风 ES8311 ADC + I2S1、引脚官方 18/17/15/21/16、PA/供电走 IOE1 G10/G3；编译 `BUILD_OK 0x68e1c0`，刷机 `allok=True`，启动零崩溃。**音频是否真出声/收音需主人回家进 app 实测**（音频是 app 级初始化，开机日志不触发）。
  - **遗留未验证项**：触摸 raw×2 精度、各 App 的 IMU 方向、音频出声/收音、Wi-Fi/BLE 全 App（需真机）。NACK 噪音约 928 条/30s 属 lvgl_port 轮询 + CST816S 睡眠不应答，非致命，未用 INT 门控（怕漏首次触摸）。
  - 判活标签更新：`CO5300 ready`/`CST816S touch ready`/`BMI270 ready`/`startup check=OK`；详细排障结论见 `03_Research/设备/C152-功能审计.md` 和技能库 `m5stack-firmware/references/soround-c152-porting.md`。
- **DSH 平权交接**：本册即交付物；配套更新 `灾后重建手册.md` 增量节 E。
- **旧线保留**：Cardputer ADV 应用机（SD 卡存包 + M5Launcher，GhostESP 是包之一，只刷自家测试卡）、路由器 5G ch36/40MHz 已优化、对讲走现有 `/talk`（设备令牌见凭据）。

## 9. 已知坑速查（血泪清单）

- **Gateway 重启会连带掐断当前微信会话**（主人正靠微信对话）；s6 监管进程（镜像自带，非人工配置）会在主程序退出后自动拉起。重启/改 `.env` 必须一次写对：`WECOM_DM_POLICY=open` 必须配 `WECOM_ALLOW_ALL_USERS=true`，否则启动直接拒绝退出——日志 `Refusing to start: wecom has dm_policy/group_policy set to 'open' but neither ... is enabled`，微信一起挂。2026-11-27 因漏写此开关断线约 27 分钟（15:35→16:02），s6 反复拉起失败直到补全。验证看 `gateway.log` 的 `✓ wecom connected` + `Connected to wss://openws.work.weixin.qq.com`，心跳 ping 无害。详情见技能 `wecom-aibot-binding`。
- YAML 裸 `off` 会被解析成布尔 false；审批关闭必须写 `approvals.mode: "off"`（带引号）。
- esptool 4.7 把首字节 `0x3a` 的文件误判成 Intel HEX 去文本解析 → UnicodeDecodeError；分块写要大小块避开，且子进程用 bytes 捕获输出（别用 text=True）。
- esptool verify 成功标志是 `verify OK (digest matched)` / `Hash of data verified.`，不是 `verify OK` 单串。
- `pkill -f "xxx"` 若启动命令本身含 "xxx" 会自杀，按 PID/端口清理。
- 总册脚本曾因 SSH 自连密钥只在容器、宿主机没有而静默不更新 HTML，已改本地原子写。
- 打包 tar 的 `--exclude` 必须写在路径之前；退出码 1 正常，`rc>1` 才算失败。
- 全站明文 HTTP，口令在公网传输；备份包含全部凭据，网盘账号要单独保护。

---

*本册由 Hermes 于 2026-11-27 交接生成。主人不是要换掉主会话，是要 DSH 与其平权。*
