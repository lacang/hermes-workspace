# 项目总索引

> **这是找项目的唯一入口。** 新建、状态变更、归档，都必须同步更新本文件。
> 最后更新：2026-11-16

## 索引规则

- 编号格式：`PROJ-YYYY-NNN`（年份 + 三位序号，不复用、不回收）
- 目录：`01_Projects/{Active|Paused|Completed}/PROJ-YYYY-NNN-项目名/PROJECT.md`
- 状态：`待开始` / `进行中` / `暂停` / `已完成` / `已归档`
- 优先级：`P0` 必须立即处理 / `P1` 重要 / `P2` 普通 / `P3` 暂缓

## 状态流转

```
待开始 → 进行中 → 已完成 → 已归档
              ↘ 暂停 ↗
```

`已完成` 的项目目录移到 `01_Projects/Completed/`；`已归档` 的移到 `99_Archive/`。移动后同步改本表路径。

---

## 全部项目

| 编号 | 名称 | 状态 | 优先级 | 目录 | 最近更新 |
|---|---|---|---|---|---|
| PROJ-2026-001 | Hermes 工作台建设 | 进行中 | P1 | `01_Projects/Active/PROJ-2026-001-Hermes工作台建设/` | 2026-11-15 |
| PROJ-2026-002 | 钦天监 | 进行中 | P2 | `01_Projects/Active/PROJ-2026-002-钦天监/` | 2026-11-15 |
| PROJ-2026-003 | 观心（钦天监内模块） | 待确认 | P2 | `01_Projects/Active/PROJ-2026-003-观心思想体系/` | 2026-11-15 |
| PROJ-2026-004 | 创作者情报工作站 | 进行中 | P2 | `01_Projects/Active/PROJ-2026-004-创作者情报工作站/` | 2026-11-15 |
| **PROJ-2026-005** | **个人IP与一人公司** | **启动** | **P0** | `01_Projects/Active/PROJ-2026-005-个人IP与一人公司/` | 2026-11-15 |

> **待确认** 说明：PROJ-2026-003 已查明是钦天监内的《论语》阅读模块（见 CHANGELOG v123/v128），建议合并进 PROJ-2026-002，等用户确认。

---

## 相关报告索引

| 报告 | 位置 | 关联项目 |
|---|---|---|
| GitHub 仓库清单 | `08_System/GitHub仓库清单.md` | 全部（资产盘点） |
| Hermes 自我建设与能力边界审计报告 V1 | `/opt/data/reports/Hermes_自我建设与能力边界审计报告_V1.md` | PROJ-2026-001 |
| Skill 验收报告 2026-11-15 | `/opt/data/reports/Skill验收报告_2026-11-15.md` | PROJ-2026-001 |
| Hermes 工作台建设报告 | `05_Reports/Hermes工作台建设报告.md` | PROJ-2026-001 |
| 集成测试记录 | `05_Reports/集成测试记录.md` | PROJ-2026-001 |
| 资产核查 sleep-radio 与 ximai-dashboard | `05_Reports/2026-11-15_资产核查_sleep-radio与ximai-dashboard.md` | PROJ-2026-001（A-7） |
| 夜间自动化链核验（备份异地恢复 / 节奏） | `05_Reports/2026-11-16_夜间自动化链核验_05时.md` | PROJ-2026-004（A-12/A-15/D-13） |
| 技能生态扫描与判断力技能实装 | `05_Reports/技能生态扫描.md` | PROJ-2026-001（技能层） |
| 每日阅读系统（书源/阅读器/互动/共享） | `03_Research/每日阅读系统.md` | PROJ-2026-005（内容输入） |

## 知识与手册索引

| 类型 | 文档 | 用途 |
|---|---|---|
| 知识 | `02_Knowledge/Technology/限流与模型路由判别.md` | 429 与 400 的机理、判别、边界 |
| runbook | `06_Operations/runbook_429处置.md` | 遇 429 时 5 分钟内判断该等还是该改 |
| 规范 | `08_System/Hermes工作规范.md` | 十步作业流程 + 信息分流 |
| 规范 | `08_System/项目管理规范.md` | 编号、状态机、索引维护 |
| 规范 | `08_System/项目文档与版本规范.md` | 入口三件套、指针原则、版本留痕、文件分层 |
| 规范 | `08_System/Hermes能力地图_v1.md`（v2 缺口与验收、v3 路线图与禁则） | 57 项能力现状、8 条可判定验收、12 周排期与 8 条禁则 |
| 规范 | `08_System/知识库定位与边界.md` | 什么进 Vault、什么留仓库、新增东西的判断流程 |
| 手册 | `06_Operations/runbook_情报工作站运维.md` | 情报工作站的判活、排障、重启、数据位置 |
| 手册 | `06_Operations/定时任务总览.md` | 七个定时任务在跑什么、日志在哪、怎么改 |
| 手册 | `06_Operations/runbook_代理mihomo.md` | 代理服务的部署、安全收紧、节点切换、排障 |
| 环境 | `08_System/已安装工具清单.md` | 装了哪些二进制/venv、怎么装的、校验过没有 |
| 知识 | `02_Knowledge/Technology/在容器里跑别人仓库的测试.md` | 不 clone 全量也能跑测试的方法 |
| 个人 | `02_Knowledge/Personal/用户画像.md` | 我是谁、怎么配合、忌讳什么（**每次接任务先看**） |
| 个人 | `02_Knowledge/Personal/命盘多系统合参.md` | 八字/紫微/西占/印占/梅花 五盘交叉（标记：高敏感） |

## 决策索引

| 编号 | 标题 | 状态 |
|---|---|---|
| ADR-001 | [Hermes 个人工作台架构](04_Decisions/ADR-001-Hermes个人工作台架构.md) | 已采纳 |

## 自动化索引

> 与 `jobs.json` 实测输出对齐（2026-11-16 05:00 核对，共 **18** 条 = 常驻 12 + 一次性 6）。逐个任务说明见 [[06_Operations/定时任务总览]]。

| 任务 | 调度（Asia/Shanghai） | 模式 | job_id |
|---|---|---|---|
| 夜间自主推进 | 每日 02:00 | agent（skill `project-runtime-verification`） | `a89d4293ff49` |
| 每日备份工作台 | 每日 03:30 | `no_agent`（零模型调用，成功静默） | `4b2c7604292e` |
| 情报工作站数据库异地备份 | 每日 03:40 | `no_agent` | `5c38e046236e` |
| mihomo 订阅刷新 | 每日 04:00 | `no_agent` | `669ef8cb3148` |
| 夜间自主推进 | 每日 05:00 | agent（skill `project-runtime-verification`） | `6b2400ca5efe` |
| 三个 PWA 冒烟测试 | 每日 08:00 | `no_agent` | `49f3d449764a` |
| 工作台死链检查 | 每周一 09:00 | `no_agent` | `31cc1c94390e` |
| 创作者情报工作站维护 | 每 2 分钟 | `no_agent` | `978091ee867a` |
| mihomo 看门狗 | 每 10 分钟 | `no_agent` | `2347eb5defed` |
| 情报看板快照发布 | 每 30 分钟 | `no_agent` | `f6b86b8a00d2` |
| 工作台手机页同步 | 每 15 分钟 | `no_agent` | `a838dd609817` |
| 情报看板上用性审计 | 一次性（00:55） | agent | `fb2d40fa4321` |
| 夜班A·服务器与项目盘点 | 一次性（01:54） | agent | `7ed033d0e4e2` |
| 夜班B·数据面板三轮迭代 | 一次性（01:55） | agent | `0c34a85797c2` |
| 夜班C·项目巡查与文件整理 | 一次性（01:56） | agent | `98faaa580f56` |
| 夜班D·博主复刻能力规划 | 一次性（01:57） | agent | `f971d9fc30cb` |
| 夜班E·Obsidian 手机入口 | 一次性（02:02） | agent | `ad54ddbc49da` |
| 夜班F·Hermes iPhone 客户端 | 一次性（02:03） | agent | `fcd63b49432e` |

备份任务做两件事：① 本地 tar.gz 归档 ② `git commit` + `push` 到远程私有仓库。

## 远程仓库

| 项 | 值 |
|---|---|
| 仓库 | `lacang/hermes-workspace`（**私有**，已用匿名访问返回 404 验证） |
| 用途 | 异地副本 + 版本历史，不做协作 |
| 认证 | OAuth device flow，token 在 `/opt/data/.github_token`（600，工作区之外） |
| 手动推送 | `git push`（凭据已配，无需密码） |
| 说明 | `08_System/GitHub接入准备.md` |

---

## 新增项目时怎么做

1. 复制 `07_Templates/项目文档模板.md`
2. 建目录 `01_Projects/Active/PROJ-2026-00N-项目名/`，文件存为 `PROJECT.md`
3. 填编号、目标、下一步
4. **在上表加一行**
5. `git add -A && git commit -m "新增项目 PROJ-2026-00N"`

漏掉第 4 步，这个项目就等于不存在——因为下次没人能找到它。
