---
title: 创作者情报工作站 · 运维手册
date: 2026-11-15
type: runbook
tags:
- 运维
- 情报工作站
- cron
- runbook
audience: 机器
permalink: vault/06-operations/runbook-情报工作站运维
---

# 创作者情报工作站 · 运维手册

> 部署位置：`/opt/data/apps/ciw`（**不在工作台仓库里**，代码与数据分开）
> 调度：Hermes cron `978091ee867a`，每 2 分钟，`no_agent`（零模型调用）

## 一、它是什么形态

| 项 | 值 |
|---|---|
| 形态 | 常驻服务 + 定时采集（不是静态站） |
| 采集 | 15 个免登录公开源 / 8 平台，分级调度（快线 8 / 慢线 4 / 日更 7） |
| 存储 | SQLite WAL，`database/workstation.db` |
| 看板 | `http://127.0.0.1:8765`（waitress，`tools/maintain.py` 的 `ensure_web()` 负责保活） |
| 快照 | `创作者情报看板.html`（每轮重导，离线可看） |
| 每轮动作 | 采集 → 健康 → 自检 → 导快照 → 清 raw → 清库 → 备份 → 保活 web |

## 二、一条命令看它活没活

```bash
tail -3 /opt/data/apps/ciw/logs/cron.log
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8765/
curl -s http://127.0.0.1:8765/api/version
```

**判活看"轮次/空窗/健康"三个数**，不看进程在不在——进程在但轮次不涨，等于死。

正常一轮长这样（2026-11-15 21:58 实测）：

```
2026-11-15T21:58:03+08:00 | collect:round=...,ran=15,ok=15,skip=0 |
verify:score=90,healthy=True | export:217484bytes | prune_raw:0files |
prune_db:deleted:none | backup:exists | web:alive | 轮次=1 空窗=0 健康=True
```

## 三、为什么不用 `scheduler.py`

`tools/scheduler.py` 文件头自己写着：**它是手动验证工具，不参与生产**。原因：

> 历史教训：用后台任务跑调度器会随 agent 会话结束被清掉，曾造成 329.6 分钟空窗。

所以这里沿用它的生产做法——**外部定时器每 2 分钟调一次 `maintain.py`**，只不过把系统 cron 换成了 Hermes cron（容器里没有 root cron）。

## 四、入口链路

```
Hermes cron（*/2 * * * *，no_agent）
  └─ /opt/data/scripts/ciw_maintain.sh     ← 只有这个能放 cron（必须在 scripts/ 下）
       ├─ py_compile tools/*.py            语法预检，不通过 → skip:code_incomplete（退出 0，不报警）
       └─ ./.venv/bin/python tools/maintain.py   → logs/cron.log
```

**为什么加语法预检**：他们的审计报告记过一次真实事故——代码改到一半 cron 恰好触发，加载半成品导致 `TypeError` + 参数绑定错误。加预检后"宁可少一轮，不可写脏数据"。

## 五、常见故障与处置

| 症状 | 查什么 | 处置 |
|---|---|---|
| 轮次不涨 | `logs/cron.log` 是否有新行；cron 是否停 | `cronjob_manage` 看 job `978091ee867a` 状态 |
| `collect:ERROR` | 数据源侧（对方改版/封 IP） | 单独跑 `./.venv/bin/python tools/collector.py --once` 看哪个源失败 |
| `verify:score` 掉 | 数据质量（空字段、重复、断层） | 看 `logs/quality.json` 的 `warnings` |
| 看板打不开 | 端口 8765 | `ensure_web()` 会自动拉起；手动 `./.venv/bin/python tools/dashboard.py --port 8765` |
| `skip:code_incomplete` | 刚改过代码没编译过 | `./.venv/bin/python -m py_compile tools/*.py` 看报错 |
| 库一片空 | 首次部署 | 正常——第一轮 `maintain.py` 会自己建库（见 §六） |

## 六、我修过的三个"新机器跑不起来"的坑

这个项目在原机器上跑得好好的，**换台机器就死**。三个文件各有一处「假定数据库已存在」：

| 文件 | 问题 | 修复 |
|---|---|---|
| `tools/collector.py` | README 说"首次运行自动建库"，但代码里没人执行 `schema.sql`；`ensure_extra_tables()` 直接 `ALTER TABLE trends` → `no such table: trends` | 新增 `ensure_base_schema()`，判空库后 `executescript(schema.sql)` |
| `tools/audit.py` | 空库时先报"表缺失"，再继续 `SELECT FROM works` 崩栈，审计看不完 | 缺表就打印缺哪几张 + 下一步命令后 `exit 1` |
| `tools/maintain.py` | **死锁**：`last_run()` 查不存在的表 → 抛异常 → `run_once()` 根本没执行 → 建库永远等不到；且末行 `"轮次=%d" % None` 再崩一次 | `last_run()` 捕获 `OperationalError` 返回 `None`；末行改 `%s` |

**教训**：README 承诺的"自动建库"要在**每一个入口**都成立，不能只在其中一个里修。修第一个时只看了 `collector.py`，`maintain.py` 这个真正的生产入口就漏了。

## 七、重启与停止

```bash
# 停调度（不动别的任务）
#   用 cronjob_manage 把 job 978091ee867a 置为 pause

# 停看板
pkill -f "tools/dashboard.py"

# 全量重来（数据不丢，只是重新采一轮）
rm -f database/workstation.db && /opt/data/scripts/ciw_maintain.sh
```

**注意**：删库会丢掉历史轮次，`continuity()` 的空窗统计归零。没有特别理由不要删。

## 八、数据位置与备份

| 内容 | 路径 | 是否进 Git |
|---|---|---|
| 代码 | `/opt/data/apps/ciw` | 独立仓库 `lacang/creator-intel-workstation` |
| 数据库 | `database/workstation.db` | 否（.gitignore） |
| 日志 | `logs/` | 否 |
| 看板快照 | `创作者情报看板.html` | 是（可离线看） |

数据库本身没有异地备份——只有 `maintain.py` 的 `backup_if_needed()` 本地备份。**要不要加异地是待定项**（见 BACKLOG）。