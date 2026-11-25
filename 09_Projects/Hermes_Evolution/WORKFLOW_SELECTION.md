---
permalink: vault/09-projects/hermes-evolution/workflow-selection
title: WORKFLOW_SELECTION
type: note
---

# Hermes Evolution · 第三阶段：外接持久化工作流系统选型决策

> 调研时点：2026-11-25。全程只读/隔离实验，未碰生产配置、未改 Cron、未发外部消息。
> 证据档位沿用《Hermes 下一代 Agent 架构审计与迁移决策报告》：
> 【实测】本次真跑命令并取到输出｜【GitHub API】官方 API 拉取的元数据｜【文档】官方文档+URL｜【源码】读过文件+行号｜【推断】基于文档缺失的推理｜【尚未验证】本次没跑成或没查到。

---

## 一、结论先行

**推荐：Prefect（自托管 Server，SQLite 后端，3.9.x）作为唯一外接持久化工作流系统。**

一句话理由：在本次实测环境（无 Docker daemon、Python 3.14.9、SQLite 3.53.1、可用内存 4.4G）里，Prefect 是唯一一个「Apache-2.0 许可 + 默认 SQLite 免外部数据库 + 一等公民人工审批 + REST API 可被 Hermes Cron 外部触发 + 纯 pip 安装不依赖 Docker」五项全中的成熟方案。它补的是 Hermes 缺的三件事——长任务生命周期、跨会话运行态、DAG/重试/恢复——而不接管 Hermes 的调度权和对话入口。

**关键设计决定**：Prefect 只做「运行态账本」，不做「未决事项账本」；Hermes Cron 独占「何时触发」的调度权；两者用 `flow_run_id` 单向关联，永不双写。这是避免两个矛盾账本的唯一可行边界（详见第四节）。

---

## 二、调研范围与实证方法

主候选：Prefect、Temporal、n8n。
扩展候选（用户点名可选）：Windmill、Restate、Dagster。
补充观察（不进入主对比）：Kestra、Airflow、Argo Workflows。

实证手段：
1. GitHub REST API 取 stars / license / 最近 push / latest release / 语言 / 是否归档（【实测+GitHub API】，2026-11-25）。
2. 逐家抓官方 LICENSE 原文（raw.githubusercontent.com，HEAD 分支）判真实许可，不用 GitHub 的 `NOASSERTION` 标签糊弄（【实测】）。
3. 官方文档核实存储后端、HITL、恢复语义、资源要求（【文档】）。
4. 本机实跑能力探测：Docker、Python、SQLite、内存、磁盘、CPU、pip 源连通性（【实测】）。
5. Prefect 隔离 venv 真装（进行中，结果如实记录于第六节和 ISOLATION_PLAN.md）。

### 2.1 硬指标（GitHub API，2026-11-25 实拉）

| 方案 | 仓库 | Stars | 许可（LICENSE 原文） | 最近 push | Latest release | 语言 | 归档 |
|---|---|---|---|---|---|---|---|
| Prefect | PrefectHQ/prefect | 24,234 | **Apache-2.0** | 2026-11-25 | 3.9.5 | Python | 否 |
| Temporal | temporalio/temporal | 24,591 | **MIT** | 2026-11-25 | v1.32.2 | Go | 否 |
| n8n | n8n-io/n8n | 212,071 | **Sustainable Use License**（`.ee.` 文件专有） | 2026-11-25 | n8n@2.49.6 | TypeScript | 否 |
| Windmill | windmill-labs/windmill | 18,717 | **AGPLv3 + Apache-2.0 混合 + 企业专有** | 2026-11-25 | v1.884.1 | Rust | 否 |
| Restate | restatedev/restate | 4,742 | **BSL 1.1**（Business Source License） | 2026-11-24 | v1.8.1 | Rust | 否 |
| Dagster | dagster-io/dagster | 16,471 | **Apache-2.0** | 2026-11-24 | 1.13.31 | Python | 否 |
| Kestra | kestra-io/kestra | 30,340 | Apache-2.0 | 2026-11-25 | v2.0.11 | Java | 否 |
| Airflow | apache/airflow | 47,659 | Apache-2.0 | 2026-11-25 | 3.4.0 | Python | 否 |
| Argo Workflows | argoproj/argo-workflows | 17,117 | Apache-2.0 | 2026-11-25 | v4.1.6 | Go | 否 |

来源：[Prefect](https://api.github.com/repos/PrefectHQ/prefect)｜[Temporal](https://api.github.com/repos/temporalio/temporal)｜[n8n](https://api.github.com/repos/n8n-io/n8n)｜[Windmill](https://api.github.com/repos/windmill-labs/windmill)｜[Restate](https://api.github.com/repos/restatedev/restate)｜[Dagster](https://api.github.com/repos/dagster-io/dagster)
许可原文：[n8n](https://raw.githubusercontent.com/n8n-io/n8n/HEAD/LICENSE.md)｜[Windmill](https://raw.githubusercontent.com/windmill-labs/windmill/HEAD/LICENSE)｜[Restate](https://raw.githubusercontent.com/restatedev/restate/HEAD/LICENSE)｜[Prefect](https://raw.githubusercontent.com/PrefectHQ/prefect/HEAD/LICENSE)｜[Dagster](https://raw.githubusercontent.com/dagster-io/dagster/HEAD/LICENSE)
判断：全部候选近 24 小时内有 push，活跃度不是筛选维度。真正的分水岭是**许可、存储后端、调度权归属、部署形状**。

---

## 三、12 维度逐项评价

评分口径：✅ 强项 / ⚠️ 有条件满足 / ❌ 不满足。每行给出主证据档位与来源 URL。

| # | 维度 | Prefect | Temporal | n8n | Windmill | Restate | Dagster |
|---|---|---|---|---|---|---|---|
| 1 | 跨进程持久化 | ✅ SQLite 单 worker 够用；多进程须换 Postgres+Redis【文档】[1] | ✅ 外部 DB 必须【文档】[6] | ⚠️ SQLite 并发写锁，生产须 PG【文档】[9] | ⚠️ 必须 Postgres【文档】[10] | ✅ 单二进制内嵌 RocksDB，无外部 DB【文档】[11] | ⚠️ SQLite 默认，多进程写锁【文档】[12] |
| 2 | 长任务中断恢复 | ✅ 状态机 + 任务结果缓存续跑；有 reboot stuck 已知 issue【文档】[4][8] | ✅ 最强，event-sourcing replay【文档】[6] | ⚠️ 执行记录可查，无 durable replay【推断】[9] | ⚠️ 依赖 PG 状态，无 replay 语义【推断】[10] | ✅ durable replay，日志+RocksDB【文档】[11] | ⚠️ 重跑整 job 为主【推断】[12] |
| 3 | 任务依赖 DAG | ✅ task 依赖链（命令式，非声明式 DAG）【文档】[3] | ⚠️ 代码即工作流，无声明 DAG【文档】[6] | ✅ 可视化节点连线【文档】[9] | ✅ flow 编辑器【文档】[10] | ⚠️ 服务/对象/工作流，非 DAG【文档】[11] | ✅ 一等资产 DAG【文档】[12] |
| 4 | 条件分支 | ✅ Python 原生 if【文档】[3] | ✅ 代码原生【文档】[6] | ✅ 可视化 IF 节点【文档】[9] | ✅ 代码+可视化【文档】[10] | ✅ 代码原生【文档】[11] | ✅ 代码原生【文档】[12] |
| 5 | 重试失败恢复 | ✅ task retries + `flow-run retry` 保留原 ID 重跑【文档】[5] | ✅ activity retry 一等【文档】[6] | ⚠️ 节点级重试有，语义弱【推断】[9] | ✅ 有重试策略【文档】[10] | ✅ durable step 自动重试【文档】[11] | ✅ op 级重试【文档】[12] |
| 6 | 人工审批 | ✅ **`pause_flow_run(wait_for_input=Approval)` + `resume_flow_run()` 一等公民，类型化、可超时、可编程驱动**【文档】[7] | ⚠️ signal/query 自建【文档】[6] | ⚠️ 需 webhook+表单自建【推断】[9] | ✅ 有 approval 步骤【文档】[10] | ⚠️ 自建 signal【推断】[11] | ⚠️ 需自建【推断】[12] |
| 7 | API / CLI 调用 | ✅ REST + CLI + Python SDK 三全【文档】[1][13] | ✅ 强 API/多语言 SDK【文档】[6] | ✅ REST API【文档】[9] | ✅ REST+CLI【文档】[10] | ✅ HTTP 端点 + 多语言 SDK【文档】[11] | ✅ REST+CLI【文档】[12] |
| 8 | SQLite / 现有 DB 兼容 | ✅ **默认 `~/.prefect/prefect.db`，SQLite 3.24+（本机 3.53.1）**【文档】[1][2]【实测】 | ❌ SQLite 仅开发测试，生产须 PG/MySQL/Cassandra【文档】[6][14] | ⚠️ 默认 SQLite 但并发锁，>1000 执行/天须 PG【文档】[9] | ❌ 必须 PG 14+【文档】[10] | ⚠️ 内嵌 RocksDB，非 SQLite，自有格式【文档】[11] | ⚠️ 默认 SQLite 但 daemon/webserver 并发写会 locked【文档】[12][15] |
| 9 | 资源消耗 | ✅ 单进程+SQLite，本机 4.4G 可用足够【实测+推断】 | ❌ 多服务+DB+Visibility，最重【文档】[6] | ❌ 最低 2C/2G，生产 8–16G + PG + Redis【文档】[9] | ⚠️ 最低 2C/4G + PG【文档】[10] | ✅ 单二进制，RocksDB 内存可配【文档】[11] | ⚠️ 三长驻服务，生产建议 4G+【文档】[12][15] |
| 10 | 部署维护复杂度 | ✅ `pip install` + `prefect server start`，**无 Docker 依赖**【文档】[1]【实测】 | ❌ 4 服务+DB+UI，最复杂【文档】[6] | ❌ Node + 前端 + DB，重【文档】[9] | ❌ Docker Compose 6 组件 + Caddy + PG【文档】[10] | ✅ 单二进制，无外部依赖【文档】[11] | ⚠️ webserver+daemon+code server 三件套【文档】[12] |
| 11 | 与 Hermes Cron 协同（不争调度权） | ✅ **可不设任何 schedule，由 Cron 调 `create_flow_run` API 外部触发**【文档】[13][16] | ⚠️ 自带调度，需显式禁用【文档】【推断】 | ❌ 自带 timer/webhook 触发器，双调度源【推断】[9] | ❌ 自带 schedule，双调度源【推断】[10] | ✅ 由外部调用驱动，无内置 cron【文档】[11] | ❌ 自带 schedules/sensors，双调度源【文档】[12] |
| 12 | 数据导出迁移 | ✅ SQLite 文件可直接备份 + REST API 导出【文档】[1][13] | ⚠️ DB+Visibility 双份，导出复杂【推断】[6] | ⚠️ DB+加密凭据，迁移需重装【推断】[9] | ⚠️ PG 全状态，依赖 pg_dump【推断】[10] | ⚠️ 日志+RocksDB+快照，自有格式【文档】[11] | ✅ SQLite 文件 + 资产定义即代码【文档】[12] |

来源索引：
[1] https://www.prefect.io/docs/v3/concepts/server
[2] https://www.prefect.io/docs/v3/how-to-guides/self-hosted/server-cli
[3] https://www.prefect.io/docs/v3/concepts/flows
[4] https://www.prefect.io/docs/v3/concepts/states
[5] https://www.prefect.io/docs/v3/how-to-guides/workflows/retry-flow-runs
[6] https://docs.temporal.io/temporal-service/persistence
[7] https://www.prefect.io/docs/v3/advanced/interactive
[8] https://github.com/PrefectHQ/prefect/issues/17955
[9] https://docs.n8n.io/deploy/host-n8n/deploy-as-an-oem-integration/prerequisites ; https://www.cherryservers.com/blog/n8n-self-hosting-requirements
[10] https://www.windmill.dev/docs/advanced/self_host ; https://www.windmill.dev/platform/self-host-content
[11] https://docs.restate.dev/server/overview ; https://restate.dev/
[12] https://docs.dagster.io/guides/deploy/dagster-instance ; https://docs.dagster.io/guides/deploy/dagster-yaml
[13] https://www.prefect.io/docs/v3/api-ref/rest-api/server/deployments/create-flow-run-from-deployment
[14] https://docs.temporal.io/self-hosted-guide/embedded-server
[15] https://ramnode.com/guides/dagster （第三方实操，档位低于官方文档）
[16] https://github.com/PrefectHQ/prefect/discussions/20212

### 补充实证：Prefect 的 Python 版本兼容

本机 Python 3.14.9。PyPI 元数据明确 `Requires-Python >=3.11,<3.16`，classifier 含 3.14；GitHub `pyproject.toml` 亦列出 3.14【文档+实测】。来源：https://pypi.org/project/prefect/ ｜ https://github.com/PrefectHQ/prefect/blob/main/pyproject.toml
注：PyPI 当前最新稳定为 **3.9.4**（GitHub release 标 3.9.5，镜像源未同步 3.9.5），隔离安装按 3.9.4 执行。

---

## 四、关键约束：唯一事实来源与职责边界

### 4.1 唯一事实来源（分层，而非单点）

| 事实类型 | 唯一事实来源 | 其它系统只能做的事 |
|---|---|---|
| **何时触发**（定时点火） | Hermes Cron `jobs.json` | Prefect 不设任何 deployment schedule，只被动接收触发 |
| **运行生命周期状态**（跑没跑、成功/失败/暂停/恢复） | Prefect `prefect.db` 的 flow run state | Cron 不记运行态；工作台不记运行态 |
| **跨会话未决事项 / 项目状态 / 阻塞 / 优先级** | 工作台 Markdown + 独立 SQLite 文件 `workflow_state.db`（文件级，不是新服务） | Prefect 只存 `flow_run_id` 引用，不复制业务状态 |
| **Token / 成本 / 耗时审计** | 现有 `usage_audit.jsonl` | Prefect 只记运行时长和错误，不记 token |
| **人类可读待办与拍板** | 工作台 `06_Operations/主动追问台账.md` 等 | 不把 Prefect UI 当第二待办系统 |

**反矛盾机制**：任何状态只有一个写入方。Cron 脚本触发时把 `flow_run_id` 写进工作台记录；Prefect 结束时通过回调把结果写回 `workflow_state.db`。两边靠 ID 关联，不镜像、不双写。若 Prefect 停掉，Cron 继续跑原有脚本，运行态退回本地日志——可回退。

### 4.2 职责边界（谁做什么、绝不越界）

- **Hermes**：对话、理解、决策、调用工具、消息收发、审批弹窗（微信/Telegram）。
- **Prefect**：长任务生命周期、状态持久化、DAG 依赖、task 重试、失败恢复、HITL 暂停/恢复。**不**做定时触发，**不**做业务未决账本，**不**直接发外部消息。
- **外部状态 DB**：`workflow_state.db`（SQLite 文件）存跨会话未决事项、项目状态、阻塞、优先级、执行记录索引。**不**替代 Prefect 运行态。
- **观测**：Prefect UI/API 看运行时长、错误、成功率；`usage_audit.jsonl` 看 token/成本。**不**引入新观测平台（自用不值得）。
- **消息层**：Prefect 状态变化 → 轻回调脚本 → Hermes 网关回传会话。**不**绕过 Hermes 直接发微信/Telegram。

### 4.3 为什么 Prefect 不会和 Cron 争调度权

Prefect 的 deployment 可以不绑定 schedule；触发走 REST `POST /deployments/{id}/create_flow_run`，由 Hermes Cron 脚本在既定时间点调用，并在 body 里打 `triggered_by=hermes-cron` 标签【文档】[13][16]。这样「何时跑」仍由 `jobs.json` 唯一决定，Prefect 只在被叫到时负责「怎么把这次长任务跑完、跑挂了怎么恢复」。这是与 n8n / Windmill / Dagster 的本质区别——后三者天生自带 timer/sensor，要额外做「关闭内置调度」的逆向配置，反而制造双账本风险。

---

## 五、第一版目标架构

```
[微信 / Telegram / CLI] ──▶ Hermes Gateway（唯一对话与消息入口）
                                  │
              ┌───────────────────┼────────────────────┐
              ▼                   ▼                    ▼
        对话/理解/决策        Cron（jobs.json）      工具调用端点
              │                   │  POST create_flow_run
              │                   ▼  （唯一触发点）
              │        ┌─────── Prefect Server（SQLite: prefect.db）───────┐
              │        │  运行态：Scheduled/Running/Paused/Completed/Failed │
              │        │  task 依赖 · 重试 · 结果缓存续跑 · HITL 审批        │
              │        └───────────────┬────────────────────────────────────┘
              │                        │ flow_run_id 关联（单向，不双写）
              ▼                        ▼
   审批/结果回传 ◀─── 轻回调脚本 ──── workflow_state.db（SQLite 文件）
   （走 Hermes 网关）                 未决事项 / 项目状态 / 阻塞 / 优先级
                                       │
                                       ▼
                          usage_audit.jsonl（token/成本唯一账本）
                          + Prefect 运行时长/错误（成功率）
```

落地原则：先只接一个长任务（建议现有某个「无脚本 agent Cron」的长活），跑通「Cron 触发 → Prefect 执行 → 状态回写 → 消息回传」闭环，验证通过再切第二个。全程可停用外部层回退。

---

## 六、被否决方案、风险与代价

### 6.1 逐家否决理由

- **Temporal**：durable execution 语义最强，但生产必须外部 DB（PG/MySQL/Cassandra）+ Visibility store + 4 服务，SQLite 被官方明示「仅开发测试」【文档】[6][14]。与本机无 Docker、4.4G 可用内存、个人自用「能跑就行」严重不匹配。保留为「未来若出现强 durable replay 刚需」的复评对象。
- **n8n（复核此前「不建议」判断——成立，且理由更硬）**：①许可为 Sustainable Use License，`.ee.` 文件专有，商用授权有边界（【实测】LICENSE 原文）；②最低 2C/2G，生产 8–16G + PG + Redis 队列模式【文档】[9]；③自带 timer/webhook 触发，与 Cron 形成双调度源；④定位是「自动化集成平台」而非 durable workflow engine，长任务恢复语义弱于 Prefect/Temporal【推断】。此前判断成立。
- **Dify / Coze**：本次未做完整实证（不编造）。依据报告既有判断与同类重型平台特征（自带调度、云绑定、许可/部署重），维持「不建议」，不进入本次候选。
- **Windmill**：Rust 单二进制本体很轻，但**必须 Postgres 14+**，官方小部署也是 Docker Compose 6 组件 + Caddy【文档】[10]；AGPLv3/Apache/专有混合许可有合规复杂度；自带 schedule 争调度权。本机无 Docker，直接出局。
- **Restate**：最有意思的备选——单二进制、内嵌 RocksDB、无外部 DB、durable replay 强【文档】[11]，部署形状完美。**否决主因是 BSL 1.1 许可**（【实测】LICENSE 原文）与生态规模（4.7k stars，远小于 Prefect 24k）、SDK 需重写集成代码。若未来 Prefect 的 SQLite 单写者成为瓶颈，Restate 是首选复评对象。
- **Dagster**：一等 DAG + SQLite 默认，但 daemon/webserver/run 并发写 SQLite 会 database locked，生产被建议换 PG【文档】[12][15]；自带 schedules/sensors 争调度权；定位偏数据资产编排，对 Agent 长任务不是最贴。
- **Kestra / Airflow / Argo**：Airflow 最重（PG+Redis+Executor）；Argo 需 K8s（本机无）；Kestra JVM + 自带调度。均不匹配，仅作观察，不展开。

### 6.2 选 Prefect 要付的代价（不粉饰）

1. **新依赖层**：Prefect 本体 + 依赖约数百 MB，随 Python 升级需重装；本机 Python 3.14 已确认兼容【文档】。
2. **SQLite 单写者天花板**：单 worker 自用没问题；若未来多 worker 并发，须迁 Postgres+Redis【文档】[2]。这是明确的分阶段边界，不是隐藏坑。
3. **已知 reboot stuck 风险**：GitHub issue #17955 记录 server 重启后 running/pending flow run 可能卡住【文档】[8]。必须在隔离方案 T4 专门验证，通过后才准上生产。
4. **HITL 入口桥接**：Prefect 原生审批入口在它的 UI；用户实际在微信/Telegram。需用 `resume_flow_run(flow_run_id, run_input=...)` 从 Hermes 脚本驱动【文档】[7]，多写一层适配。
5. **备份面扩大**：`prefect.db` 与 `workflow_state.db` 要纳入现有备份（周日 server_backup.py），不能漏。
6. **安装与 API 冒烟已实证通过**：pip 官方源 15 s 超时、镜像源 pip 380 s 超时，改用本机已有的 `uv 0.13.9` + 阿里云镜像后成功装好 Prefect 3.9.4（Python 3.14.9 / SQLite 3.53.1）。最小 flow 跑通（3→4→8）并把状态落 SQLite（37 张表 / 1 条 flow_run）；独立 server 健康检查 200，REST 外部创建 flow run 成功并带 `triggered_by=hermes-cron` 标签。中断恢复（T4）与 HITL 端到端（T5）尚未执行——见 ISOLATION_PLAN.md，不模拟成功。

---

## 七、证据边界

- 所有版本/许可/活跃度是 2026-11-25 时点快照，各家快速迭代，结论有时效。
- 表中「⚠️/❌ 无 X」类判断凡是标【推断】的，均依据官方文档完整列举核心原语却未列该项；文档缺失不等于能力绝对不存在。
- 隔离安装、最小 flow 持久化、外部触发 API 已在 scratch 隔离环境实测通过（T1–T3），但均**未在生产验证**；中断恢复（T4）与 HITL 端到端（T5）未执行。本轮实证范围见 ISOLATION_PLAN.md 第 5 节。
- 本决策未改变任何生产配置、Cron、模型或预算，不构成上线许可；上线须在隔离全部通过后另行批准。