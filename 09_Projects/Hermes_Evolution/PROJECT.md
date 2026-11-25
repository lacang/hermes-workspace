---
audience: 机器
project: Hermes Evolution
phase: 第一阶段（控制台 + 总指令 1-7、9、10）
updated: 2026-11-25 16:40 CST
permalink: vault/09-projects/hermes-evolution/project
---

# Hermes Evolution · 项目总纲

## 目标

把《Hermes 下一代 Agent 架构审计与迁移决策报告》的审计结论落成可验证的改进，而不是再写一份分析报告。本轮只做隔离验证与生产变更准备，不碰生产。

## 本轮范围

- 控制台与 6 本台账（PROJECT / TASKS / DECISIONS / CHANGELOG / EVIDENCE / BLOCKERS）
- 任务 A：升级前置检查，目标 v0.23.4，只准备不升级
- 任务 B：compression.checkpoint_required 门禁调查
- 任务 C：advanced-delegation 模型路由调查
- 任务 D：Prompt Caching 调查
- 第九项：第一版目标架构与隔离测试方案
- 第十项：隔离验证实际执行

## 总体架构 v0.1（四项调查共同收敛）

- **L0 生产只读层**：`/opt/data/config.yaml`、`/opt/data/cron/jobs.json`、`/opt/data/state.db`、`/opt/data/logs/`。本轮只读取，不写。
- **L1 隔离验证层**：项目内 `.testhome`，`HERMES_HOME` 指向它；`scripts/isolation_tests.py` 一次跑完 A/B/C/D 的可判定点。全部可删可回滚。
- **L2 候选补丁层**：`reports/` 与 `生产变更清单.md`。只写补丁草案，不应用到生产。
- **L3 门禁层**：任何生产变更同时满足三条才放行——实测证据、可执行回滚脚本、用户明确批准。缺一条即停在 BLOCKERS。

## 现状基线

- 版本 v0.23.1（2026.9.24），commit `3b421578`，安装方式 docker，`updateMechanism=external`。〔实测：`hermes --version`、`cat /opt/hermes/install-stamp.json`〕
- 上游目标 v0.23.4，commit `8fc0374`，发布 2026-11-23/24，patch 汇总版本，Docker 走 `nousresearch/hermes-agent:stable`。〔文档：GitHub Release v0.23.4〕
- Cron 实测 106 个任务：启用 23、停用 83；无 `priority` 字段。〔实测：`scripts/inspect_jobs.py`〕
- `compression.checkpoint_required: false`，`prompt_caching.cache_ttl: "1h"`，`backup_keep: 5`。〔实测：`/opt/data/config.yaml`〕
- 生产 provider：`model.provider=tokenhub`，`runtime_provider=deepseek`，`default_model=deepseek-flash`，fallback 两个 ark；当前会话日志显示 `provider=custom model=hy4-flash`。〔实测：config + agent.log〕

## 阶段与出口条件

- **P0 基线+台账**：本轮完成（6 本台账已建）。
- **P1 四项审计**：本轮完成（A/B/C/D 报告已落盘，10 项隔离测试全通过）。
- **P2 架构+隔离测试方案**：本轮完成。
- **P3 生产变更**：阻塞。需用户批准升级、配置补丁、插件安装。
- **P4 回归+归档**：未开始，等 P3 放行。

## 证据档位约定

`实测`=本环境执行命令并有输出；`源码`=读到实现代码；`日志`=agent.log / usage_audit 等原始记录；`文档`=官方发布说明；`推断`=基于已有证据的判断；`未验证`=尚无证据，不得当结论用。

## 生产边界

允许只读审计、源码研究、选型、写脚本/补丁/测试、隔离环境安装实验、离线性能与成本分析、文档台账。禁止升级或替换生产容器、改生产 config.yaml、重启停止服务、改生产 Cron、改生产模型/Provider/Fallback、可能造成数据丢失或外部消息发送的实验、新增预算或不可逆变更。