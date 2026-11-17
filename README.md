---
audience: 人
permalink: vault/readme
---

# Hermes 个人工作台

> 这里是 Hermes 与用户共用的**唯一工作区**。所有长期有价值的东西都放这里，不再散落在 `/opt/data/home/`、`/opt/data/reports/` 或各个对话里。

- 建立日期：2026-11-15
- 维护者：Hermes（v0.23.1）+ 用户
- 版本控制：本地 Git（`git log` 可查全部历史）
- 知识库形态：Obsidian 兼容 Markdown Vault（无需安装客户端）

---

## 这个工作台解决什么问题

以前的状态是：报告写在不同目录、结论留在对话里、下次会话从零开始。

现在改成：**先查索引 → 再查项目 → 再动手 → 做完落盘 → 更新索引**。
一次建设的成果，下一次直接可用。

---

## 目录职责

| 目录 | 放什么 | 不放什么 |
|---|---|---|
| `00_Inbox/` | 未分类的临时资料、待判断的碎片 | 已经能归类的文档 |
| `01_Projects/` | 每个项目一个子目录，含 `PROJECT.md` | 报告正文（放 `05_Reports/`） |
| `02_Knowledge/` | 长期有效的知识、方法论、踩坑总结 | 一次性排查过程 |
| `03_Research/` | 外部资料研究、方案对比、调研笔记 | 已定的结论（提炼进 `02_Knowledge/`） |
| `04_Decisions/` | ADR 决策记录，**只追加不修改** | 计划、待办 |
| `05_Reports/` | 审计报告、验收报告、建设报告 | 决策理由（放 ADR） |
| `06_Operations/` | 操作手册、runbook、应急处置 | 一次性日志 |
| `07_Templates/` | 四套可直接填写的模板 | 实际内容 |
| `08_System/` | 系统说明、规范、脚本 | 业务内容 |
| `99_Archive/` | 归档的旧文档 | 还在用的东西 |

**判断口诀**：想不清放哪 → 先扔 `00_Inbox/`，别卡住。

---

## 快速开始

```bash
cd /opt/data/workspace

# 看这块地在干什么
cat PROJECT_INDEX.md

# 查某个项目
ls 01_Projects/Active/

# 提交一次改动
git add -A && git commit -m "更新项目状态"

# 备份
bash 08_System/scripts/backup_workspace.sh
```

---

## 三个入口文档

1. **[PROJECT_INDEX.md](PROJECT_INDEX.md)** —— 所有项目的总目录，按编号索引。找项目从这里进。
2. **[08_System/Hermes工作规范.md](08_System/Hermes工作规范.md)** —— Hermes 处理任务时必须遵守的十步流程与信息分流规则。
3. **[08_System/文件命名与链接规范.md](08_System/文件命名与链接规范.md)** —— 文件怎么起名、文档之间怎么互相链接。

---

## 必须遵守的三条底线

1. **不把凭据写进工作区**：API Key、Token、密码、私钥一律不进这里，也不进 Git。配置只引用 `key_env` 变量名。
2. **不删历史**：旧文档进 `99_Archive/`，不 `rm`。修改已有文件前先 `git commit` 或复制一份。
3. **不虚报**：报告里"已完成"必须有对应文件和测试输出；没跑过的写"未测试"。

---

## 与 Hermes 运行时的关系

- 工作区是**内容区**，`/opt/data`（`HERMES_HOME`）是**运行区**（`config.yaml`、`state.db`、`logs/`）。
- 工作区**不参与** Hermes 启动，改坏它不会影响服务运行。
- 两个区的关系：运行区出问题 → 诊断报告进 `05_Reports/` → 结论提炼进 `02_Knowledge/`。