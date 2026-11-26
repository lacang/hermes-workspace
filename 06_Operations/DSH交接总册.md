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

- **手表 StopWatch C152（第一优先级，第一版表盘已稳定跑，触摸/IMU 待适配）**：soRound_os 成熟圆屏表盘引擎移植。镜像编译成功（`GeekTool.bin` 6.55MB，7 段合法），16MB 分区双 OTA 各 7MB，IDF v5.5.1 + 编译器 esp-14.2.0_20241119。刷机脚本 `soround_flash_v6.py`（动态分块避开 esptool 把首字节 `0x3a` 误判 HEX 的坑），已整包刷入并 verify OK。启动日志确认：**屏幕 CO5300 + LVGL 表盘 + PSRAM 8MB 稳定显示，不再重启**。
  - **2026-11-27 深夜进展**：原触摸初始化用 `ESP_ERROR_CHECK`，C152 上触摸探测失败就 assert→abort→无限重启。已把 `main/display.c` 的 `touch_init()` 两处 `ESP_ERROR_CHECK` 改成非致命（失败仅 `ESP_LOGW` 并返回 false），重编译重刷后 abort/backtrace 归零，`startup check=TOUCH err=ESP_ERR_NO_MEM` 走非致命分支——**第一版表盘稳定，核心目标达成**。
  - **I2C 引脚尝试**：`main/board_config.h` 的 `I2C_SDA/SCL` 已从 15/14 改成 **47/48**（依据 M5Unified 引脚表 board_M5StopWatch 行：内部 I2C SCL=GPIO48/SDA=GPIO47）。改后 I2C 从"完全无响应(timeout)"变成"有设备但地址对不上(NACK)"，方向有依据，但触摸 CST9217、IMU QMI8658 仍未通。
  - **剩余 bug（根因已定位，属硬件适配深水区）**：C152 的触摸/IMU 供电与复位走 IOExpander M5IOE1（官方底座 `codex-micro-stopwatch/src/main.cpp` 注释：面板复位=IOE1 G4/物理 G5、共享 L3B 电源轨=G8，触摸控制器靠这条轨供电），而 soRound 是为**小智 ESP32-S3-Touch-AMOLED-1.75C** 写的（触摸复位直连 GPIO2、无 IO 扩展器）。两套硬件抽象不同——**需给 soRound 补 M5IOE1 IO 扩展器初始化 + 触摸/IMU 地址适配 + 供电轨控制**，不是改引脚号能解决。IMU 读取任务在触摸失败后仍周期性轮询（I2C NACK 刷屏、费电但表盘不崩），彻底修需一并停掉或适配。
  - 勘误：早前记录"C152 I2C SDA=2/SCL=1"不准，那是外部 PortA；**内部 I2C 实为 SDA=47/SCL=48**（已按此改）。
  - 参照/脚本：官方底座 `stopwatch-src/codex-micro-stopwatch/src/main.cpp`；自检 `soround_selftest.py`，判活标签 `CO5300 panel ready`/`CST9217 touch ready`/`QMI8658 ready`/`GeekTwin`；一条龙脚本 `cache/compile_flash_verify_all.sh`（编译→刷机→验证）；设备端口 `/dev/cu.usbmodem14201`（Mac 上）。
- **DSH 平权交接**：本册即交付物；配套更新 `灾后重建手册.md` 增量节 E。
- **旧线保留**：Cardputer ADV 应用机（SD 卡存包 + M5Launcher，GhostESP 是包之一，只刷自家测试卡）、路由器 5G ch36/40MHz 已优化、对讲走现有 `/talk`（设备令牌见凭据）。

## 9. 已知坑速查（血泪清单）

- YAML 裸 `off` 会被解析成布尔 false；审批关闭必须写 `approvals.mode: "off"`（带引号）。
- esptool 4.7 把首字节 `0x3a` 的文件误判成 Intel HEX 去文本解析 → UnicodeDecodeError；分块写要大小块避开，且子进程用 bytes 捕获输出（别用 text=True）。
- esptool verify 成功标志是 `verify OK (digest matched)` / `Hash of data verified.`，不是 `verify OK` 单串。
- `pkill -f "xxx"` 若启动命令本身含 "xxx" 会自杀，按 PID/端口清理。
- 总册脚本曾因 SSH 自连密钥只在容器、宿主机没有而静默不更新 HTML，已改本地原子写。
- 打包 tar 的 `--exclude` 必须写在路径之前；退出码 1 正常，`rc>1` 才算失败。
- 全站明文 HTTP，口令在公网传输；备份包含全部凭据，网盘账号要单独保护。

---

*本册由 Hermes 于 2026-11-27 交接生成。主人不是要换掉主会话，是要 DSH 与其平权。*
