---
permalink: vault/09-projects/hermes-evolution/approval-ui/readme
title: README
type: note
---

# 审批点选原型（隔离，不碰生产）

## 这是什么

微信逐条刷屏看不过来时的**交互层原型**：把「待你拍板的事」和「cron 任务状态」集中到一个本地网页，每项有「批准 / 拒绝」按钮，点了立刻把决定写进本地 state 文件，页面能看到历史决定。只解决"能点选、点完生效、看得见"，不产生任何内容稿子。

## 边界（读前必看）

- **只写本地** `approval-decisions.json`。
- **不遥控**生产审批流程、`hermes approvals`、gateway。
- **不发**任何外部消息（微信/Telegram/邮件）。
- **不改**生产 config.yaml / cron / 模型 / Provider / nginx。
- 数据源全部**只读**：`jobs.json`、`TASKS.md`、`B-项目总台账.md`。
- 绑定 `127.0.0.1`，**未配公网、未备案、未开新域名、零新增预算**。

## 怎么打开

```bash
cd /opt/data/workspace/09_Projects/Hermes_Evolution/approval_ui
python3 collect.py                       # 重新采集只读数据源 -> items.json
APPROVAL_UI_PORT=8791 python3 server.py  # 默认 127.0.0.1:8791
# 浏览器打开 http://127.0.0.1:8791/
```

默认端口 8791（8765 已被别的 dashboard 占用）。改端口：`APPROVAL_UI_PORT=xxxx python3 server.py`。

## 实测证据（2026-11-25 16:56 CST）

| 环节 | 结果 |
|---|---|
| GET / | HTTP 200，页面 8862 字节，浏览器确认中文无乱码、按钮齐全 |
| POST /api/decide 批准 | `{"ok":true,...}` 写入 ledger-6572c51f |
| POST /api/decide 拒绝 | `{"ok":true,...}` 写入 ledger-08608b6d |
| state 文件 | `approval-decisions.json` 出现 2 条带时间戳决定 |
| GET /api/state | 返回同样 2 条 |
| 页面可见 | 抓到「已批准 3 / 已拒绝 3 / 备注文本」，历史决定区渲染成功 |

链路「列出项 → 点批准/拒绝 → state 变化 → 页面可见」**已跑通**。但按钮只写本地 state，**未接任何生产审批接口**——这是刻意边界，不是缺陷。

## 将来怎么接官方安全接口（只说明，未接）

调研确认（出处见下）：

1. Hermes 原生**没有**"任务看板点选审批"页面。原生 `approvals` 子系统是**危险命令运行时审批**（HITL）：agent 执行命令时弹 prompt，终端/Desktop/聊天按钮点 once/session/always/deny。CLI 只有 `hermes approvals suggest`（挖历史做 allowlist）和 `test`（dry-run），无队列 UI。
2. 官方 Web Dashboard（9119）的 Chat 标签只是嵌入 TUI，审批 prompt 随 TUI 出现；没有独立"审批收件箱"列表页。
3. 社区插件 `ultimate-dashboard` 有"approvals waiting"卡片，`needs-you` 有"审批队列全页"，但两者审的都是**危险命令**的 `approval.pending` / `approval.respond`，且依赖 Hermes Desktop/Webapp，不是"项目/任务拍板"。

**结论**：用户要的"任务/项目拍板点选"没有现成官方接口可直连。真要接，正道是：

- 把本原型的 state 文件作为**授权信号源**（谁在何时批了什么，有时间戳可审计）；
- 由用户在**明确批准**后，另行授权一个受控桥接器去读取 state 并执行对应动作（改 cron / 发消息等）。
- 危险命令场景若要接，官方通道是 gateway RPC `approval.pending`（列出）+ `approval.respond`（带 request_id 和 choice），但这些是**有时效的运行时会话**，不是持久任务队列，语义与本项目标不同。

**本任务不实施任何桥接。** state 文件目前只是记录，不影响任何生产行为。

## 文件

- `collect.py` — 只读采集器（jobs.json / TASKS.md / B-项目总台账.md → items.json）
- `server.py` — 本地 HTTP 服务（GET 页面 / GET state / POST decide）
- `items.json` — 采集快照（可重新生成）
- `approval-decisions.json` — 决定 state（唯一被写入的文件，含时间戳）
- `README.md` — 本文件

## 出处

- 官方文档 Web Dashboard：https://hermes-agent.nousresearch.com/docs/user-guide/features/web-dashboard
- 插件 ultimate-dashboard：https://hermes-agent.nousresearch.com/marketplace/ultimate-dashboard
- 插件 needs-you：https://hermes-agent.nousresearch.com/marketplace/needs-you