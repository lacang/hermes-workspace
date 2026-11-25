---
audience: 人+机器
性质: 验收记录——每条交付物必须有证据来源，六档验收状态，不许仅凭 Agent 自说成功
最后更新: 2026-11-25T09:08+08:00
permalink: vault/06-operations/总经理经营机制/e-验收记录
---

# E · 验收记录

六档验收状态：已完成未验证 / 已通过验证 / 验证失败 / 部分通过 / 等待真机验证 / 等待用户现场操作。每条附证据来源（命令输出 / 日志 / 文件路径 / commit / 端到端结果）。

## 一、最高优先级：主动推送端到端验证 —— 已通过验证

**验收要求**（用户原话）：确认消息真的到了微信，不是只看 cron 配置存在、status=completed；已知坑是"凌晨用户没发言时投递失败"，必须看 gateway.log 或端到端实验。

**验证时间**：2026-11-25 09:04-09:07（用户 08:58 刚发过言，微信会话窗口开启）。

**完整证据链（逐条可核对）**：

1. 【实测】`python3 /opt/data/scripts/nag_watch.py` → `ledger=34388c13638d|due=D13-微信夜间投递坑`（到期事项进入唤醒列表）。
2. 【实测】`/opt/hermes/bin/hermes cron run 183c795ebffe` → `Triggered job ... Ran now: succeeded`。
3. 【实测】`/opt/data/cron/output/183c795ebffe/2026-11-25_09-06-32.md` 显示 diff：`due=` 从空变为 `D13-微信夜间投递坑`，agent 被唤醒，生成 187 字追问："D-13 微信夜间投递坑还没拍板……你要我怎么定？推 / 先不推 / 给个时间线"。
4. 【日志】`agent.log` 09:06:32：`Turn ended ... response_len=187 session=local-8875d8...` + `cron.scheduler: Job '主动追问台账-到点追问未决事项' completed successfully`。
5. 【日志】`agent.log` 09:06:34：`cron.scheduler: Job '183c795ebffe': delivered to weixin:o9cq805knPfIiJt61RudxKGW9MHo@im.wechat via live adapter — message_id=hermes-weixin-dcf835b032ca4842b5612caa0868ee28`。**这是消息真正投递到微信的硬证据**（live adapter + message_id）。
6. 【实测】台账回写：`grep 下次追问/已问次数` → `下次追问: 2026-11-25T11:05+08:00`、`已问次数: 1`（原为 09:00 / 0），证明 agent 追问后按规则推后一个 2h 间隔并计数。
7. 【日志】deliveries.db 09:06:33 行：`status=delivered`、`finished_at=09:06:34.353`、`error=None`。

**关于 gateway.log 没有 [Weixin] Sending 的说明**：【实测】grep gateway.log，`[Weixin] Sending` 最后一条停在 08:59:08（那是我发给用户的上一条对话回复），09:06 之后无记录。**这不代表投递失败**——gateway.log 的 `[Weixin] Sending` 只记录 gateway.run 的对话回复路径；cron 主动推送走的是 live adapter 独立路径，证据在 `agent.log` 的 `delivered to weixin ... via live adapter — message_id=...`（第 5 条）。技能里"必须看 gateway.log 的 [Weixin] Sending"是针对对话回复路径；cron 主动推送的对应证据是 agent.log 的 delivered + message_id。两者是不同代码路径，不能互相否定。deliveries.db 的 `status=delivered` 单独看不够（content 为空是设计如此），但与 agent.log 的 live adapter 投递记录 + message_id 合起来构成完整证据。

**结论**：主动推送真的发出并到达微信，**已通过验证**。前提：用户在微信会话窗口内（刚发言过）。凌晨无发言时段的历史失败（86 次 session not ready，最近 11-23 09:00）仍然存在，见 `G-后续运行机制与技术缺口.md`，属真实缺口不掩盖。

## 二、持续维护机制 —— 已通过验证（含一个修复）

| 项 | 状态 | 证据 |
|---|---|---|
| cron 每 30 分钟真跑 | 已通过验证 | 【日志】`hermes cron runs 183c795ebffe` 15 条 completed，01:46/02:17/02:48…09:00，间隔 30m；gateway PID 131337 心跳 57s |
| 台账被改后 monitor 输出变化信号 | 已通过验证 | 【实测】改台账前后 `nag_watch.py` 输出从 `ledger=029218...\|due=` 变为 `ledger=a8b248...\|due=`，09:06 output 文件有 diff 块 |
| 到期事项能被识别 | 已通过验证（修复后） | 【实测】修复时区 bug 后 `due=D13-微信夜间投递坑`；修复前因 TypeError 永远为空（DEC-01） |
| agent 自动回写台账 | 已通过验证 | 【实测】已问次数 0→1、下次追问 09:00→11:05 |
| 无到期事项时零打扰 | 已通过验证 | 【实测】01:46 基线 due=空 → 响应 [SILENT]；09:00 output 显示 `no_change (agent run suppressed)` |
| 01:46 那次唤醒 | 部分通过 | 【实测】是 monitor 首次基线（baseline），due=空 → [SILENT]，非真实到期触发；真实到期触发是 09:06 这次 |

## 三、其余交付物验收

| 交付物 | 状态 | 证据 |
|---|---|---|
| A 管理制度 | 已完成未验证（制度本身靠执行验证） | 文件已落盘 `A-总经理经营管理制度.md` |
| B 项目总台账 | 部分通过 | 覆盖 6 PROJ + 6 工作线；"钦天监固件状态"标"待核实"，未逐项真机核验 |
| C 未决事项台账 | 部分通过 | 15 项 BACKLOG D 类 + 3 项外部条件；状态来自 BACKLOG 快照，未逐条回访用户确认最新 |
| D 决策记录 | 已通过验证 | 4 条本轮决策，每条有依据命令/备选/授权判定；历史 ADR 索引存在 |
| F 系统能力审计 | 已通过验证（就本轮范围） | 命令实跑输出逐条可核对，证据档位标注 |
| G 后续机制与缺口 | 已通过验证 | 缺口每项带根因，非现象罗列 |
| Vault 读写安全 | 已通过验证 | 【实测】本轮用 read_file/patch/write_file 真实读写 Vault，commit 见下方 |
| Git 提交 | 已通过验证 | 见最终回复 commit 号 |

## 四、未通过/未验证项（不掩盖）

- **凌晨投递缺口**：86 次 session not ready（最近 11-23 09:00），凌晨用户未发言时段 cron 主动推送仍会失败。本轮验证选在用户刚发言后成功，**不等于缺口已消除**。
- **T3 真机验证**：ADV-T3恢复任务 last_status=ok，但真机是否补验成功未独立确认 → 等待真机验证。
- **文档漂移**：定时任务总览 §一 18 行 vs 实际启用 21，failure_streak=9，本轮未修（授权内但未纳入本次 A-G 范围，列 G 待办）。
- **本轮端到端验证的 message_id 对应内容**：agent.log 只记 message_id，未记录消息正文是否=187 字追问正文（正文在 output 文件里）。两者时间紧邻（09:06:32 生成、09:06:34 投递），推断为同一条，标【推断】。
