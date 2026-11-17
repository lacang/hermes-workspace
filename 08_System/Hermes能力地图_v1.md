---
title: Hermes 能力地图 v1
date: 2026-11-16
type: audit
project: PROJ-2026-001
author: Hermes
status: v1
audience: 机器
permalink: vault/08-system/hermes-能力地图-v1
---

# Hermes 能力地图 v1

> 审计时间：2026-11-16 05:45–06:00 CST
> 环境：Hermes v0.23.1（Docker，`/opt/hermes`）+ `/opt/data` 数据目录 + uid 999
> 方法：**只读为主**。除在 `/opt/data/cache/scratch/` 写探针文件外，未改 `config.yaml`、未重启网关、未动模型路由。
> 证据级别：【实测】本轮真跑；【日志】带时间戳；【历史实测】有报告路径与日期；【未验证】没跑过。

---

## 相对上版多出了什么

上版 = `05_Reports/2026-11-15_能力边界自测报告.md` + `05_Reports/2026-11-15_自我建设与能力边界审计报告.md`。

1. **新增 8 项本轮实测**（其中 5 项首次：SSH 宿主机 `SSH_OK`、`gh` CLI 2.104.0、API Server 8642/401、CIW 看板公网 200/483,947 B、FTS 实查 1,087 命中）；浏览器打开 Google（`document.title`）、视觉读图（精确读回测试文本）、`execute_code`（17×23=391）为复验。
2. **修正 3 条旧结论**：旧报告写“`~/.ssh` 不存在、无任何密钥”→ 实际 `/opt/data/.ssh/id_vault` 存在且 SSH 可用；旧报告写“Skills 0 个”→ 实际 8 个已启用；旧报告写“gh MISSING”→ 实际已装 2.104.0（未登录）。
3. **新增 6 条故障并量化**：夜间微信投递 9 次失败、Dashboard 登录 17 条警告 + 401、TTS `No TTS provider`、`install out of sync` 每次命令必现、Skills Hub 未初始化、git 直连 GitHub 3 次中 2 次超时。
4. **一处结论反转**：`A-13 看板对外访问` 原写“卡在宿主机端口映射”，实测 CIW 看板已通过 GitHub Pages 公网可访问（`https://lacang.github.io/ciw-dashboard/legacy.html` → 200 / 483,947 B）。
5. **给出可 diff 的计数基线**：**28 项可用 / 4 项已配置未验证 / 25 项缺失或故障或需授权**，下版直接比数字与逐行状态。

---

## 怎么复跑（不依赖本报告）

```bash
bash /opt/data/workspace/08_System/scripts/capability_selftest.sh   # 本轮 PASS 31 / WARN 6 / FAIL 0
hermes doctor                                                       # 工具可用性总表
hermes cron doctor                                                  # 投递类故障
python3 /opt/data/cache/scratch/probe_all.py                        # 本轮写的环境探针（只读）
python3 /opt/data/cache/scratch/probe_delivery.py                   # 近 10 小时投递结果
```

> 探针文件在 `cache/scratch/`，属临时物；要长期用应移进 `08_System/scripts/` 并纳入版本管理（v2 的验收项之一）。

---

## 一、已验证可用（28 项）

| # | 能力 | 证据（命令 → 输出 / 路径） | 边界与备注 |
|---|---|---|---|
| A1 | 终端命令执行 | `date` → `2026-11-16 05:45:14 CST`；`id -u` → `999`；`nproc` → `4` | 无 sudo、非 root |
| A2 | 文件读写（中文/空格名） | `capability_selftest.sh` §1 全 PASS；本轮 `write_file` 写入 3,033 B 并 `verified: true` | `/opt/data` 可写 |
| A3 | 全文检索 | `rg --version` → `ripgrep 15.2.0`；本轮多次 grep/rg 定位配置与日志 | — |
| A4 | 网页搜索 | `web_search("Hermes Agent v0.23 release notes")` → 3 条结果（含 GitHub Releases） | 后端 Perplexity；无独立 key 仍可用 |
| A5 | 网页正文提取 | `web_extract("https://example.com/")` → `title: Example Domain` + 全文 | — |
| A6 | 浏览器自动化 | `hermes -z "用浏览器工具打开 https://www.google.com/ 读取 document.title"` → `🐴 Google` | 走 `browser.chromium_args` 的 7890 代理（config.yaml:632） |
| A7 | 图像理解 | 生成 520×180 图片后 `hermes -z` 用 vision 读取 → 原样返回 `HERMES VISION TEST 42` | 中文渲染仍受缺 CJK 字体限制，读 `textContent` 不靠截图 |
| A8 | 代码执行沙箱 | `hermes -z "用 execute_code 计算 17*23"` → `391` | 沙箱内无 pyyaml/pandas |
| A9 | 子代理委派 | 2026-11-15 报告：单任务 3.76 s / 2 次 API / $0.0017，输出经独立核对正确（`05_Reports/2026-11-15_能力边界自测报告.md`） | 属【历史实测】；本轮 cron 会话未暴露该工具 |
| A10 | 定时任务调度 | `hermes status` → `Jobs: 16 active, 23 total`；`hermes cron status` → `Ticker heartbeat: 7s ago`；`executions.db` 近 7 天 315 completed / 2 failed / 3 running | 成功率 98.4%（315/320） |
| A11 | CIW 情报采集 | `apps/ciw/logs/health.json` → `rounds: 234, healthy: true, max_gap_minutes: 3.4, gaps: []`（05:46:23） | 每 2 分钟一轮 |
| A12 | CIW 看板（本地） | `curl 127.0.0.1:8765/` → `200 / 51,942 B / 1.3 ms`；进程 `dashboard.py --port 8765` 已跑 7h47m | 仅容器内/宿主机回环可达 |
| A13 | CIW 看板（公网） | `https://lacang.github.io/ciw-dashboard/legacy.html` → `200 / 483,947 B / 1.42 s`（05:56） | GitHub Pages；每 30 分钟由 `f6b86b8a00d2` 发布 |
| A14 | 微信收发 | `gateway.log` 05:49:54 inbound → 05:50:08 `response ready 13.8s` → `Sending response (685 chars)` | 依赖用户先发消息打开会话窗口（见 D1） |
| A15 | 工作台手机页（公网） | `http://120.53.91.20/sleep-radio/vault/` → `200 / 1,668 B / 3.5 ms` | 加密打包后 scp，内容无变化则跳过 |
| A16 | SSH 到宿主机 | `ssh -i /opt/data/.ssh/id_vault ag@120.53.91.20 'echo SSH_OK; uptime'` → `SSH_OK` + `up 2 days, 1:03` | 用户 `ag`，非 root；可传文件、不能改系统服务 |
| A17 | GitHub REST API | `GET /repos/lacang/hermes-workspace/commits/main` → `200`，SHA `c1cb94dd33…` = 本地 `git rev-parse HEAD` | 用 `/opt/data/.github_token`（40 B，600） |
| A18 | gh CLI | `gh --version` → `2.104.0`；`GH_TOKEN=$(cat .github_token) gh api user --jq .login` → `lacang` | 未做 `gh auth login`，默认匿名 |
| A19 | Git 本地版本管理 | `git log --oneline -5` 5 条；HEAD `c1cb94d`（05:04） | 工作区有 2 个未提交改动（见文末） |
| A20 | 本地备份 | `workspace-20261116-033047.tar.gz` 782,229 B；sha256 `4b9470b6…` 与 `.sha256` 文件一致 | 每日 03:30 |
| A21 | 备份异地恢复 | 2026-11-16 05:00：17,543,746 B 拉回，digest 一致，解压 131,473,408 B，`integrity_check=ok`，17 表齐全，快照点 03:38:48（`05_Reports/2026-11-16_夜间自动化链核验_05时.md`） | 属【历史实测】；只验过 CIW 库 |
| A22 | SQLite 读写 | 5 个库 `pragma integrity_check` 全 `ok`：state.db 27.9 MB/45 表、ciw 179.8 MB/17 表、cron 0.2 MB、kanban、projects | 无 sqlite3 CLI，用 Python 标准库 |
| A23 | Skills | `hermes skills list` → `8 local — 8 enabled, 0 disabled` | 含 ops/diagnostics/reporting 三类 |
| A24 | 长期记忆 | 本轮注入：个人笔记 691/2,200 字符，用户画像 989/1,375 字符 | 记忆不替代落盘文档 |
| A25 | 主模型调用 | `session_model_usage`：deepseek-flash 输入 2,174,694 / 输出 1,329,426 / 估算 $2.0188 / 24 次 | 本轮无 429；历史 429 全部来自已弃用 SiliconFlow |
| A26 | API Server | `/proc/net/tcp` 监听 `127.0.0.1:8642`；`GET /v1/models` → `401`；日志 `API server listening on http://127.0.0.1:8642` | 有鉴权，未持 key 调用 |
| A27 | mihomo 代理 | `curl -x http://127.0.0.1:7890 https://www.google.com/generate_204` → `204 / 0.23 s`；`api.github.com` 直连 `200 / 0.36 s` | 浏览器走 7890；7891/9090 亦在听 |
| A28 | 会话历史检索 | `state.db` FTS：`messages_fts` 3,898 行，`match 'Hermes'` → 1,087 行 | 含 trigram 索引 |

---

## 二、已配置未验证（4 项）

| # | 项 | 现状证据 | 缺哪一步 |
|---|---|---|---|
| B1 | 上下文压缩 | `config.yaml:687-810`：`enabled: true`、`threshold: 0.50`、`max_attempts: 3` | 截至今未触发过压缩，**没有一次真实压缩日志**可证明生效 |
| B2 | 语音转文字 STT | `config.yaml:1735`：`stt.enabled: true`；`hermes tools list` 中 `stt` 为 disabled | 未装/未选 provider，未跑过转写 |
| B3 | Kanban | `hermes kanban list` → `(no matching tasks)`；`kanban.db` 8 表 integrity ok；CLI 工具集中 `kanban` 为 disabled | 有库无任务，工具未启用 |
| B4 | 文档解析（docx/xlsx/pdf） | `import docx / openpyxl / PIL` 全 OK；`read_file` 声明支持 Office/PDF | 本轮没有真实文档可解析，未验证抽取质量 |

---

## 三、缺失（11 项）

| # | 缺什么 | 证据 | 影响 |
|---|---|---|---|
| C1 | 模型降级链 `fallback_providers` | `grep -n fallback config.yaml` → 仅注释（285/1322/1913 行），无有效配置 | 主模型/主 provider 故障时无自动切换 |
| C2 | MCP 服务 | `config.yaml` 无 `mcp_servers` 有效段；doctor 未列任何 MCP | 外部系统集成只能手写 REST |
| C3 | `GITHUB_TOKEN` 环境变量 | `hermes doctor` → `⚠ No GITHUB_TOKEN (60 req/hr)`；`.env` 无该键；`gh auth status` → not logged in | GitHub API 限 60 次/小时；脚本各自读文件 |
| C4 | 图像生成 | `hermes doctor` → `⚠ image_gen (image generation unavailable…)`，无 FAL key | 不能生成配图 |
| C5 | 视频分析 / 视频生成 / X 搜索 | `hermes tools list`：`video`、`video_gen`、`x_search` 均 disabled，doctor 报依赖/Key 缺失 | 视频与 X 数据不可用 |
| C6 | Python 包 pyyaml / bs4 / pandas / numpy | 探针输出 `mod MISS yaml/bs4/pandas/numpy` | frontmatter 解析只能正则；数据分析受限 |
| C7 | sqlite3 CLI / jq | `command -v sqlite3 jq` → 均空；自测脚本 2 条 WARN | 查库要写 Python；JSON 处理靠 Python |
| C8 | pnpm | `command -v pnpm` → 空；每条 hermes 命令都打印 `install out of sync` | 不能重建安装产物，告警常驻 |
| C9 | 图形界面 Obsidian | 容器无 X11/Wayland，纯 headless | 客户端只能在用户设备装（硬边界，不可补） |
| C10 | 第二异地备份目的地 | 工作台 push 到 `lacang/hermes-workspace`，CIW 资产发到同一账号 release；无第二目标 | 账号级故障 = 全部异地副本同时失效 |
| C11 | 夜间告警落盘/早报通道 | `定时任务总览.md` §3 已写明 03:00–08:00 投递失效；无 outbox 目录、无早报任务 | 夜里出事只能等 02:00/05:00 自查 |

---

## 四、故障（6 项）

| # | 故障 | 证据（时间戳/原文） | 当前影响 |
|---|---|---|---|
| D1 | 夜间微信投递整段失效 | `executions.db`：03:00–05:30 共 **9 次** `delivery_outcome=failed`；`hermes cron doctor` 点名 4 个任务；`gateway.log` 原文 `iLink sendmessage session not ready: ret=-2 … the user must send the bot a message first` | 业务产出正常但无人收到；夜里故障 = 无告警 |
| D2 | Dashboard 登录关死 | `curl 127.0.0.1:9119/` → `302 → /login`；`POST /auth/password-login`（admin/任意口令）→ `401`；`errors.log` 17 条 `username is set but neither password_hash nor password is configured`（最近 05:46:05） | 9119 活着但没人能登录，手机入口无法落地 |
| D3 | TTS 不可用 | `hermes -z "用 tts…"` → 26.9 s 后 `TTS chunk 1 failed (edge): No TTS provider available. Enable Edge TTS with: hermes pm install --extra edge-tts`；`/opt/data/audio_cache/` 为空 | 语音播报/语音早报都做不了 |
| D4 | `install out of sync` 常驻告警 | 每条 `hermes` 命令首行：`⚠ install out of sync (pnpm: not installed or outdated)` | 噪音；可能掩盖真正的安装损坏 |
| D5 | Skills Hub 未初始化 | `hermes doctor` → `⚠ Skills Hub directory not initialized (run: hermes skills list)`；实际本地 8 个技能可用 | 不能从 Hub 安装/更新第三方技能 |
| D6 | git 直连 GitHub 不稳定 | 同一命令 3 次：`git ls-remote` → exit 124（25 s）、exit 124（50 s）、exit 0（57 B）；`ALL_PROXY=http://127.0.0.1:7890` 时 1/1 成功 | 备份脚本未设代理，夜间 push 可能静默失败或卡住 |

---

## 五、需授权（8 项）

| # | 事项 | 为什么要授权 | 级别 | 现成做法（已写好的） |
|---|---|---|---|---|
| E1 | 给 Dashboard 设密码 | 改生产配置 + 重启 dashboard 进程 | L3 | `06_Operations/Hermes手机入口方案.md` §4 第 1 步（含回滚与 200 验收） |
| E2 | 启用 Webapp 9120 | 必然重启网关，微信会断几十秒 | L3 | 同上 §5 第 1 条 |
| E3 | 宿主机端口映射（8765/9119） | 容器内无 docker.sock，需宿主机 compose | L3/L4 | 定时任务总览 §4；手机入口方案 §4 第 2 步（A1/A2） |
| E4 | 安装 edge-tts / pyyaml 等 | 装包改变运行环境 | L3 | `hermes pm install --extra edge-tts`；`pip install --user pyyaml` |
| E5 | 把 PAT 写进 `.env` 并重启 | 凭据落盘 + 重启网关 | L4 | 已有 `/opt/data/.github_token`（600），只需接线 |
| E6 | 配 `fallback_providers` | 改模型路由 | L3 | 审计报告 §8.3 已给两套配置与回滚 |
| E7 | 放开 cron 危险命令 | `approvals.cron_mode` 改 approve，等于夜间无人审批也执行 `rm -rf`/`python -c` | L3（不建议） | 本轮 3 次被拦截：heredoc、`python -c`、`rm -rf`；建议改用落盘脚本而非放开 |
| E8 | 删除约 2.0 GB 冗余 | 不可逆删除 | L4 | `BACKLOG D-11` 已列清单（`/opt/node` 595M、双份 616M、悬空镜像 757M） |

---

## 六、计数与结论

| 类别 | 项数 |
|---|---|
| 已验证可用 | **28** |
| 已配置未验证 | **4** |
| 缺失 | **11** |
| 故障 | **6** |
| 需授权 | **8** |
| 合计 | **57** |

**一句话**：工具层是够用的（终端/文件/网页/浏览器/视觉/代码/子代理/定时/备份/SSH/GitHub 都实测通了），真正拖后腿的是**可用性工程**——夜间没人收得到消息、Dashboard 有门无锁、模型没有备用通道、告警没有第二条路。

---

## 附：本轮未提交的工作区改动

```
 M 08_System/Hermes工作规范.md
?? 08_System/自我迭代机制.md
```

这两处不是本轮改的（05:04 夜班遗留），本报告不碰它们；本轮只新增 `08_System/Hermes能力地图_v1.md`、`..._v2.md`、`..._v3.md` 三份文件。