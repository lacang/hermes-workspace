---
permalink: vault/03-research/hermes-架构审计/hermes-下一代-agent-架构审计与迁移决策报告
title: Hermes_下一代Agent架构审计与迁移决策报告
type: note
---

# Hermes 下一代 Agent 架构审计与迁移决策报告

审计类型：只读审计汇总（R6）｜审计时间：2026-11-25 01:26–01:45 CST｜基线版本：Hermes Agent v0.23.1（upstream 3b421578，docker 安装）

纪律声明（R6）：全程只读。本轮唯一写入是主报告文件（先建目录再写文件）。未升级、未安装卸载、未改任何生产配置、未动现有 Cron、未碰 ADV/NIPO/Portal、未执行任何影响生产环境的实验。报告中的敏感信息（API key/token/口令/base_url）一律不写，配置只记字段名与非敏感值。

证据档位：【实测】本次真跑命令（含时间）｜【源码】读过文件+行号（路径:行）｜【日志】来自 /opt/data/logs 或 cron 账本｜【文档】官方文档/web（含 URL）｜【推断】间接证据并说明推理链｜【尚未验证】没条件验证，一律不推断为已具备。

分报告齐备性：R1–R5 五份分报告全部落盘且在 01:28–01:29 写入完成，无缺口。需说明的一处时序问题：R5（决策）在撰写时尚无 R1–R4 分报告可引用，其内部若干条目标了【尚未验证 · 待 R1/R2/R3/R4】；本主报告已用 R1–R4 的实际结论逐条回填并消解，回填处在本报告中标注来源为对应分报告。凡分报告仍标【尚未验证】的条目，本报告如实保留，未当成"已具备"。

---

## 执行摘要

**明确推荐：方案 B——保留 Hermes 主体，外接一层持久化工作流／状态系统；把方案 A（升级到上游最新稳定版）作为 B 的第 1 阶段快赢前置一并做；方案 C（整体迁移到 LangGraph / Microsoft Agent Framework / OpenAI Agents SDK）在当前个人自用场景下不推荐，仅在明确触发条件出现时复评。**

一句话理由：Hermes 的"能跑"没有问题——消息网关、Cron、记忆、委派、微信收发、中断恢复账本一应俱全且有本机日志；真正卡住"长期低成本自主"的是三处架构性短板——**长对话上下文平方级重发**（账单 84% token 消耗在此）、**同步 delegate_task 阻塞对话回合**（本机 P0 纪律已被迫用"长活走 cron"规避）、**没有 first-class 的跨会话工作流状态**。这三处靠升级补不齐、靠 Skill/Cron 也补不齐，而整体迁移的代价与"一人公司、自用、能跑就行、不为自用加成本"的定位严重不匹配。B 以最小改动把重逻辑外移到成熟系统，Hermes 继续做它擅长的对话与执行端点，且可渐进切流、随时回退。

支撑这个结论的三组硬事实：

1. **版本确实落后，但不是迁移理由**：本机 v0.23.1（构建于 2026-11-10），上游最新稳定 v0.23.4（2026-11-23/24），落后 3 个补丁、官方 compare 显示 10,972 次提交缺口、约 2,588 个合并 PR、约 14 天。同属 0.23.x，无主版本跃迁、无破坏性迁移压力；本机是固定 CI 镜像（updateMechanism=external），落后是预期状态而非故障。【实测+文档，来源 R2】
2. **原生能力"有但没开"是当下最划算的快赢**：`compression.checkpoint_required: false`——压缩前 durable checkpoint 门禁原生存在却关闭，长会话存在静默上下文丢失风险；advanced-delegation 的子任务模型 pin 处于注释态；prompt caching 段存在但未确认启用。这些开开关/配参数即可，不需要改代码。【源码+实测，来源 R1/R5】
3. **短板是架构性的，不是配置能改的**：84% token 花在长对话重发（LLM 无状态→第 N 轮重发 N-1 轮上下文→token 平方增长），这是协议层属性；同步委派阻塞是执行模型限制；有损压缩+检查点门禁关闭是持久性设计边界。三者都无法靠新增 Skill/Cron 根治。【日志+推断，来源 R5，R4 六场景佐证】

六问速答（详见正文第一节）：①落后，3 补丁/10,972 提交，但不构成迁移理由；②满足"能跑"，不满足"长期省心省钱地跑"；③checkpoint 门禁、委派模型 pin、prompt caching 三处没开对；④优先级仲裁、可观测看板、跨会话工作流状态机需外接；⑤上下文平方成本、同步委派阻塞、有损压缩无门禁是架构缺陷；⑥有必要改造（A 快赢+B 主方案），无必要迁移（C）。

---

## 一、六个核心问题逐条回答

### 问题 1：当前部署的 Hermes 是否已落后于上游版本？

**答：是，落后 3 个补丁版本、约 10,972 次提交、约 14 天，但同属 0.23.x，无破坏性迁移压力，不构成迁移理由。**

- 本机：`hermes --version` → `Hermes Agent v0.23.1 (2026.9.24) · upstream 3b421578`，install method=docker；`/opt/hermes/install-stamp.json` 记录 commit `3b4215785882...`、commitDate 2026-11-10、source=ci、distribution=docker、updateMechanism=external、dirty=false。【实测，R1/R2，2026-11-25 01:26，R6 复核一致】
- 本机 `/opt/hermes` 无 `.git`，`git rev-parse HEAD` 报 `fatal: not a git repository`，版本身份唯一来源是 install-stamp；`(2026.9.24)` 是编译期写死的展示常量，不是新鲜度指标。【实测+源码，R2】
- 上游：v0.23.2（2026-11-16）、v0.23.3（2026-11-19）、v0.23.4 最新稳定（2026-11-23/24），target commit `8fc0374`。【文档，R2，官方 releases API】
- 量化：官方 compare API `v0.23.1...v0.23.4` 返回 `ahead_by=10972`、`behind_by=0`、base_commit 与本机 install-stamp 完全一致——严格线性落后，无本机独有偏离提交；PR 差约 2,588 个（三 release 窗口 1,989+370+229）。【文档+实测，R2】
- 含义：v0.23.2 起新增 durable subagents（网关重启后存活续跑）、per-job cron 选项；v0.23.3 起新增 prompt-cache 生命周期控制、压缩归档 tool result、tool-result prune 默认开启——这些正好命中本次审计关心的长任务持久化与 token 成本，本机 v0.23.1 一个都没有。但"上游新增"仅为 release 标题级描述，本机是否因此改善须实测，不推断为已具备。【文档，R2】

### 问题 2：当前 Hermes 架构能力是否满足长期自主工作要求？

**答：满足"跑起来"，不满足"长期省心省钱地跑"。**

- "能跑"层面齐备：Cron 92 个任务（enabled 26 / disabled 66）、SQLite 状态库 state.db 约 526 MiB 持续写入、memory 开关为真、compression 在跑（agent.log 压缩关键词 338 条）、delegate 有 completed 日志（194.88s / 666.06s 两条）、微信收发与 cron→微信投递有当日真实样本。【实测+日志，R1；R6 复核任务数 92 一致】
- "长期低成本稳定"层面不满足：账单 ¥151.38 / 17,489 次 / 1,469,067,369 token，平均每次 8.4 万 token；定时任务仅占 16%，84% 在长对话；单条最贵定时任务 583 万 prompt token。同步 delegate_task 阻塞回合已被本机 P0 纪律定性为"一用占死回合"。跨会话工作流状态无 first-class 支持。【日志+文档+推断，R5；R4 六场景佐证】

### 问题 3：哪些能力原生具备但没有正确配置？

**答：至少三处，都是"开开关/配参数"级。**

1. `compression.checkpoint_required: false`（config.yaml:408，R6 复核确认取值仍为 false）——压缩前 durable checkpoint 门禁原生存在却关闭，压缩仍为有损且无检查点保证，长会话存在静默上下文丢失风险。【源码，R1/R5】
2. advanced-delegation 的 `model_map/profile_routes` 处于注释态（config.yaml:1635–1686，`delegation.max_iterations: 250` 已启用）——子任务未 pin 便宜模型，委派成本未优化。【源码，R1/R5】
3. `prompt_caching` 配置段存在（config.yaml:585）但未确认运行时是否启用——标【尚未验证】，不能当成已生效。【源码，R5】

另注：`model.default: hy4-flash` 与 `default_model: deepseek-flash` 两个键同时存在且取值不同，实际优先级本机未做实验验证【尚未验证，R1】。

### 问题 4：哪些能力需要二次开发？

**答：三处，均倾向"外接成熟方案"而非自研（符合用户"不发明轮子"偏好）。**

1. 跨项目阻塞/冲突的优先级仲裁——jobs.json 92 个任务 `priority` 字段命中 0（R6 复核确认为 0），无原生优先级；只能在工作台 kanban + cron 脚本层自建。【实测+推断，R4/R5】
2. 长任务可观测性看板——Hermes 只有 callback 可见性+本地日志，无 trace/eval 平台；用成熟方案（evidence.dev / metabase 等）集成而非自研。【文档+推断，R3/R5】
3. 跨会话持久化工作流状态机——Hermes 有会话连续性+Cron，但没有工作流 DAG 一等公民，需外接（正是方案 B 核心）。【推断，R5】

### 问题 5：哪些能力存在架构性缺陷，难以通过 Skill/Cron 弥补？

**答：三处。**

1. 上下文平方级重发成本——LLM 无状态协议属性，第 N 轮重发 N-1 轮上下文，Skill/Cron 改不了，只能靠短会话+外部记忆或换架构。【日志+推断，R5】
2. 同步 `delegate_task` 阻塞对话回合——本机 P0 事故记录证实曾占死会话一个多小时，属执行模型限制，非 Skill 可变；源码 `delegate_tool_dispatch.py:258` 明确拒绝本会话类型使用 background。【源码+文档，R4/R5】
3. 有损压缩且 `checkpoint_required: false`——长会话静默上下文丢失风险，Skill 层无法保证 durable checkpoint。【源码，R5】

### 问题 6：是否有必要升级、改造或迁移？

**答：有必要改造，不必迁移。升级（A）该做，作为快赢前置；外接持久化层（B）是主方案；迁移（C）当前无必要。**

理由：C 的代价（重写微信网关、memory 习惯、92 个 Cron、全部 skills 与委派流程）与风险（迁移期功能中断、需留情绪缓冲）与个人自用定位不匹配；B 已能覆盖长期自主工作的关键缺口，且可逆、可渐进。触发 C 复评的条件：上游停止维护、成本彻底失控、出现 B 无法覆盖的不可替代能力。【推断+文档，R5】

---

## 二、附件 1：当前系统能力清单（源自 R1，五项状态归类）

五项状态：官方原生支持 / 当前部署已启用 / 经过实际测试 / 仅存在于文档或理论 / 当前不具备。

| 能力域 | 归类 | 关键证据（档位+来源） |
|---|---|---|
| 版本/部署 | 官方原生支持 + 当前部署已启用；是否落后【尚未验证→R2 已确认落后】 | v0.23.1 docker，install-stamp；无 .git【实测，R1】 |
| 模型/Provider/Fallback | 官方原生支持 + 当前部署已启用 + 经过实际测试 | tokenhub/ark/deepseek 三 provider + fallback 链；deepseek-flash 56 条 / hy4-flash 44 条实际 token 记录；两 default 键优先级【尚未验证】【源码+日志，R1】 |
| Gateway/Session/Memory | 官方原生支持 + 当前部署已启用；压缩在跑已测试；召回质量【尚未验证】 | state.db 526 MiB 在写；hermes_state* 系列源码齐备；memory 开关真；compression 338 条日志；MCP basic_memory 已启动但工具实际调用【尚未验证】【实测+源码+日志，R1】 |
| Cron/后台任务 | 官方原生支持 + 当前部署已启用 + 经过实际测试（本轮即 cron→微信投递样本）；自动恢复/补跑实际触发【尚未验证】 | 92 jobs（enabled 26/disabled 66）；executions.db/deliveries.db；本会话自身为投递结果；catch_up_missed=true【实测+源码+日志，R1】 |
| Subagent 委派 | 官方原生支持 + 当前部署已启用 + 经过实际测试 | delegate_task 源码单层 depth0→1、叶节点禁 memory/cron/clarify；completed 日志两条（194.88s/666.06s）；同步阻塞占死回合【源码+日志，R1/R4】 |
| Skill/Plugin/MCP | 官方原生支持 + 当前部署已启用；MCP 工具实际调用【尚未验证】 | 41 个 SKILL.md、21 一级技能目录；/opt/data/plugins 空但内置 26 平台插件；MCP 有启动与一次 bm_search 报错、无成功调用记录【实测+源码+日志，R1】 |
| 微信收发/主动通知 | 官方原生支持 + 当前部署已启用 + 经过实际测试 | 当日 inbound/sending/cron 通知三类日志样本；压缩期间消息转队列；多账号/群聊【尚未验证】【日志，R1】 |
| 失败重试/恢复/持久化 | 官方原生支持 + 当前部署已启用；压缩持久化已测试；中断恢复端到端【尚未验证】 | checkpoint 494 文件；recover_interrupted_executions/plan_retry 源码存在但无触发日志【实测+源码+日志，R1】 |
| 日志/Trace/资源 | 官方原生支持 + 当前部署已启用 + 经过实际测试；分布式 trace/指标看板【尚未验证】 | agent.log 2.6MB+轮转各 5.24MB、errors.log 1.78MB、tool-audit.jsonl 1.5MB；browser_harness 13+ 常驻进程【实测，R1】 |
| 主动追问（用户沉默催办） | 当前不具备 | 源码 grep followup/追问/nag 无实现；92 Cron 无催办任务；"等拍板超时按默认继续"是纪律约定非系统机制【实测+源码，R4】 |
| 任务优先级字段 | 当前不具备 | jobs.json priority 命中 0；冲突排序实为 due/FIFO+hold【实测+推断，R4；R6 复核确认 0】 |

R1 移交的【尚未验证】清单（本报告如实保留）：上游影响（R2 已部分消解）、两 default 键优先级、跨会话记忆召回质量、MCP 工具成功调用、cron 恢复函数真实触发、委派阻塞影响面、微信多账号/群聊、Trace 看板、中断恢复端到端有效性。

---

## 三、附件 2：架构对比表（源自 R3，10 维度）

比较原则：区分定位，不比功能数量。Hermes 是"装好即用"的完整产品（网关/cron/记忆/委派内置默认开）；另外三个是"自己搭"的框架/SDK（提供构件不提供成品外壳）。

| 维度 | Hermes Agent | LangGraph | Microsoft Agent Framework | OpenAI Agents SDK |
|---|---|---|---|---|
| 定位 | 成品 Agent 产品，终端原生自托管 | 底层编排框架+运行时 | SDK，显式工作流+HITL+长运行 | 轻量少抽象 SDK |
| 长期记忆/跨会话状态 | 一等公民且产品化：MEMORY.md(2200)+USER.md(1375) 冻结快照注入、memory 工具自维护、session_search+FTS5 | 短期 thread state + 长期 store（semantic/episodic/procedural），开发者自设计 | context provider 可插拔，Harness Agent 才默认带 | Session 只持久化会话历史，无自我策展长期记忆 |
| 长任务持久化 | 围绕"定时交付不丢"（state.db ledger），cron 每次新建无历史 agent（skip_memory）——不为续跑同上下文持久化 | checkpointer 每 super-step 落库，thread_id 游标，任意点恢复/重放（核心原语） | workflow checkpoint，超步边界落 FileCheckpointStorage，任意点恢复 | RunState 序列化+session，无图级 checkpoint，durable 需外挂（如 Airflow replay） |
| 中断恢复 | 面向网关崩溃/交付重投（进程级）：recover_interrupted_turns、ledger 重投已生成回复 | interrupt()+Command(resume)，暂停/恢复一等 API | checkpoint+RequestPort，恢复时带 checkpoint_id+responses | interruptions+RunState.approve/reject，状态需应用自持久 |
| 主动触发 | 内置一等公民：cron 自然语言/表达式/ISO/相对延迟，webhook 可设 cron_job 事件触发；禁递归 cron | 无内置定时器，Server 后台 run+webhook 监控（被触发后监控，非主动发起） | 无内置 cron，触发点由外部给出 | 无内置 scheduler，靠 Airflow 等外部触发 |
| 人工决策介入 | 命令审批(approvals.timeout)、write_approval、clarify、/approve——授权/审批式，贴合个人 | interrupt+HITL 审阅 state 后 resume，Agent Inbox 通用审阅 | RequestPort 暂停等外部输入，HITL 一等能力，handoff 交互式 | needs_approval+guardrails，审批粒度在工具层 |
| 多 Agent 协作 | delegate_task 派生隔离子 agent（默认 3 并发、depth0→1 扁平、叶节点受限），为"并行干活" | supervisor/swarm 预构建包，多 agent 是图的一种拓扑 | Sequential/Concurrent/Handoff/GroupChat/Magentic 编排模板最丰富 | handoffs/agents-as-tools/manager/hosted multi-agent，协商移交为核心 |
| 工作流编排 | 最弱：无显式图/DAG/条件路由，靠 cron 链+skill 组合隐式实现 | 核心强项：节点/边/条件路由/fan-out-in/嵌套，Studio 可视化 | 核心强项：functional+graph 双 API，type routing、嵌套、声明式 | 刻意不做编排框架，靠 handoff+代码 |
| 任务追踪可观测性 | callback 对用户可见+本地日志，无 trace/eval 平台 | LangSmith trace/eval/prompt 管理/监控/部署一体 | 原生 OpenTelemetry，Foundry 零代码追踪，可追踪任何框架 | 内置 tracing 但默认发 OpenAI Traces，可换 processor/禁用 |
| 消息网关通知 | 绝对差异化：单进程接 20+ 平台，durable delivery ledger 崩溃重投，会话跨重启连续 | 无内置，Server 提供 HTTP API/webhook，需自建 bot | 无内置，依赖 Foundry/Azure 或自建适配 | 无内置，需自建 |
| 部署/资源/维护成本 | 单机自托管最省（gateway+cron+SQLite），全自己兜底 | 生产推荐 K8s+Postgres+Redis，运维最重；可只装库裸跑 | SDK 自托管自建服务，或 Foundry 托管（云成本+绑定）；Go 仍预览 | pip 轻，但不用 OpenAI 模型时 tracing/voice 需额外禁用替换 |

逐维结论（定位视角）：记忆——只有 Hermes 把长期记忆做成 agent 自维护成品；持久化——LangGraph/MAF 的 checkpoint 工程上最扎实，Hermes 围绕定时交付；中断恢复——四家都有但面向不同故障；主动触发——差距最本质的一维，只有 Hermes 内置，对个人无人值守场景显著省事；人工介入——Hermes 授权式、其余审阅/工具式；多 Agent——无优劣，取决于并行执行还是受控协作；工作流编排——Hermes 最弱，是架构短板；可观测性——LangSmith/Foundry 平台级，Hermes 定位能力弱；消息网关——Hermes 绝对差异化，无框架能直接替换；成本——Hermes 最省。

---

## 四、附件 3：六项场景测试方案（源自 R4，均为方案设计，未做实际实验）

| 场景 | 一句话判定 | 当前能力（证据） | 失败条件 | 验收标准 |
|---|---|---|---|---|
| 1 切话题保留未决 | 会话内有压缩续接；跨话题结构化"未决清单"靠外部 Markdown/P0 纪律兜底，非系统原生 | 有 hermes_state_compression.py 等；是否保"未决意图"【尚未验证】；未见跨话题未决清单原生；本机靠 P0+外部文件【源码+推断】 | 压缩后未决被摘要掉且无外置记录；新会话无法定位清单 | 3 次话题切换后未决准确召回≥1 次；压缩后语义不失真；跨会话能给出可查且含该事项的外部清单路径 |
| 2 长期不回复追问 | 当前不具备 | grep 无主动追问实现；92 Cron 无催办任务；"超时按默认继续"是纪律非机制【实测+源码】 | 未决永久悬置；或未来 cron 硬实现致高频打扰 | 先证明系统确实不自动追问（基线事实）；若补能力，沉默 N 轮触发≤3 次递减催办、回复后立即停 |
| 3 暂缓到期重激活 | 定时层面成熟鲁棒；"暂缓到某时刻自动重激活"无独立命令语义 | retire_expired_oneshot 到期补发；catch_up 语义；dispatch_hold 120s grace；quota_hold 配额保护；65 个 once+1 paused【源码+实测】 | grace 内恢复漏发或重复发；超 grace 仍发过期提醒 | 暂停→到期→恢复补发恰好 1 次、目标正确；跨重启/跨配额无重复丢失告警风暴 |
| 4 后台中断恢复 | 六场景中证据最硬的原生能力 | recover_interrupted_executions、recover_receipted_execution、活 fire_claim 防重、stale 按静默时长度量；detached 结果持久化【源码】——但本机无真实中断恢复日志【尚未验证】 | claim 过期误判活进程双跑；owner 死+回执丢失不结算 | 强杀 3 次，每次 execution 恰好结算一次、无重复副作用/投递；后台委派子任务父中断后结果回传一次 |
| 5 多项目阻塞冲突优先级 | 能表达阻塞与防重，不能声明优先级 | priority 命中 0；fire_claim 防同任务重复；kanban_block/unblock + CAS 防竞态；hold 是保护性暂停非仲裁【实测+源码】 | 高价值项目被低价值 cron 挤占无抢占；不同任务冲突时 fire_claim 不防 | 当前基线如实记录"无优先级，靠人工+kanban 阻塞"；验证 block/unblock 不拖垮其他项目 |
| 6 复杂研发闭环 | 零件齐（kanban 状态机+后台委派+结果回传+cron），端到端本机未跑通，受 P0 纪律约束 | kanban 完整状态机；detached async 委派；background=true 本会话不可用（源码:258）；delegate 同步阻塞占死会话事故；单 job 1.34M tokens/238s【源码+日志】 | 委派占死主会话；子任务失败无自动重试改派；令牌耗尽中断无恢复 | 最小闭环端到端跑通一次，主会话全程可回话；失败落在 kanban 阻塞态并通知；全链路 token/时长记录且不触发限流 |

给决策的关键信号：场景 4 是现有架构强项；场景 2、5 是明确缺口（无主动追问、无优先级）；场景 6 零件齐但端到端未验证且受 P0 纪律约束。所有【尚未验证】项（压缩是否保未决意图、memory 插件是否对主会话生效、中断恢复真实样本、background 委派可用性）不得写成"已具备"。

---

## 五、附件 4：关键证据及来源（档位+路径/URL）

**本机实测**（执行于 2026-11-25 01:26–01:31 CST，R1/R5，R6 于 01:4x 复核关键项一致）
- `hermes --version` → v0.23.1 / upstream 3b421578 / docker / Python 3.14.9 / OpenAI SDK 2.54.0
- `cat /opt/hermes/install-stamp.json` → commit 3b4215785882...、commitDate 2026-11-10、updateMechanism=external
- `cd /opt/hermes && git rev-parse HEAD` → fatal: not a git repository
- `grep -o '"id"' /opt/data/cron/jobs.json | wc -l` → 92；`grep -o '"priority"'` → 0（R6 复核）
- `grep -n 'checkpoint_required' /opt/data/config.yaml` → :408 false（R6 复核）
- `ls -l /opt/data/state.db` → 551,768,064 字节持续写入

**源码**（路径:行）
- `/opt/hermes/agent/runtime_session_store.py:216,333`（RuntimeSessionStore/retry_pending）；`agent/memory_manager.py:199,360,438,459`
- `/opt/hermes/cron/executions.py:489,406,213`（recover_interrupted_executions 等）；`cron/missed_runs.py:3,78,118`；`cron/constants.py:7`；`cron/jobs.py:1007`
- `/opt/hermes/tools/delegate_tool.py:566,464,377,700`；`tools/async_delegation.py:175,231,295,347,378`；`tools/delegate_tool_dispatch.py:1,115,258`；`tools/kanban_tools.py:100,112,179`
- `/opt/hermes/hermes_cli/version_info.py`、`version_info.py` 解析顺序；`hermes_cli/__init__.py:5`；`scripts/releases/versioning.py:18`
- `/opt/hermes/plugins/platforms/weixin/adapter.py`（_get_updates:299、_send_message:317、媒体解密:379、拆分:504）
- `/opt/data/workspace/08_System/P0_会话纪律.md`（同步委派占死会话事故段）

**日志/账本**
- `/opt/data/logs/gateway.log`（inbound/sending/cron 通知/Demoting busy_input_mode 等，2026-11-25 当日）
- `/opt/data/logs/agent.log`（compression 338 条、delegate_task completed 194.88s/666.06s）
- `/opt/data/logs/mcp-stderr.log`（Basic Memory 4.1.3 stdio 启动、一次 bm_search 报错）；`tool-audit.jsonl`（未检索到 mcp_ 工具成功调用）
- `/opt/data/cron/usage_audit.jsonl`（100 行，499,002,252 tokens；单 job 1.34M tokens/238s）
- `/opt/data/logs/errors.log` 尾部的 message_sanitization / terminal BLOCKED 警告，含本审计自身产生的 git 失败与被拦截命令，不作生产故障证据

**文档/官方 URL**（R2/R3）
- Hermes releases：https://github.com/NousResearch/hermes-agent/releases ；latest API：https://api.github.com/repos/NousResearch/hermes-agent/releases/latest ；compare API：https://api.github.com/repos/NousResearch/hermes-agent/compare/v0.23.1...v0.23.4 （ahead_by=10972/behind_by=0）
- Hermes 文档：https://hermes-agent.nousresearch.com/docs ；架构 https://hermes-agent.nousresearch.com/docs/developer-guide/architecture ；记忆 https://hermes-agent.nousresearch.com/docs/user-guide/features/memory ；cron https://hermes-agent.nousresearch.com/docs/user-guide/features/cron ；委派 https://hermes-agent.nousresearch.com/docs/user-guide/features/delegation ；网关 https://hermes-agent.nousresearch.com/docs/user-guide/messaging
- 第三方实证（cron skip_memory 内存隔离护栏）：https://arxiv.org/html/2606.04896v3
- LangGraph：https://docs.langchain.com/oss/python/langgraph/overview ；checkpointers/interrupts/memory 同域；https://docs.langchain.com/langsmith/deploy-standalone-server
- Microsoft Agent Framework：https://learn.microsoft.com/en-us/agent-framework/overview/agent-framework-overview ；workflows / human-in-the-loop / observability 同域
- OpenAI Agents SDK：https://openai.github.io/openai-agents-python/ ；sessions / human_in_the_loop / models 同域；Airflow 集成 https://airflow.apache.org/docs/apache-airflow-providers-common-ai/stable/frameworks/openai_agents.html
- 成本基线：工作台 `06_Operations/API消耗与省钱.md`（2026-11-22 账单）

---

## 六、附件 5：推荐架构图（源自 R5）

```
 [微信 / Telegram / CLI]  ──▶  Gateway (Hermes 主体，保留)
                                   │  短会话 + /new 纪律
                    ┌──────────────┼───────────────┐
                    ▼              ▼               ▼
             对话/推理端点    Cron(92,脚本优先)   delegate(子任务 pin 便宜模型)
                    │              │               │
                    └──────────────┼───────────────┘
                                   ▼  粘合层：cron 脚本 / CLI / 轻 API
        ┌────────── 外部持久化工作流／状态系统（B，成熟方案，不发明轮子）──────────┐
        │  长任务状态机  │  跨会话未决状态  │  阻塞/优先级仲裁  │  可观测/审计  │  结果回传 │
        └───────────────────────────────┬───────────────────────────────────────────┘
                                        ▼
                        Hermes 侧 SQLite（state.db / executions.db / kanban.db …）
                        + memory / checkpoint 门禁（配置打开，兜底）
                                        │
                                        ▼
                         模型层：deepseek-flash（主）+ ark fallback
```

要点：Hermes 仍是唯一对话入口与执行端点；"长期记忆/未决状态/优先级"从对话上下文迁到外部状态系统；外部系统可读 Hermes 的 SQLite 与 audit 账本，Hermes 通过脚本回写；长活不再靠"陪聊式轮询"续命。

---

## 七、附件 6：分阶段实施路线（源自 R5，A 并入第 1 阶段）

- **阶段 0 · 基线与验证（只读，本次审计后）**：由 R1–R4 补齐系统清单、版本差距、框架对比、六场景测试（本主报告已完成整合）；运行六场景确认短板真实存在而非推测。当前状态：R1–R4 已落盘，实际场景实验尚未执行【尚未验证】。
- **阶段 1 · 低风险快赢（=方案 A）**：执行官方 update 子命令升级到 v0.23.4（先确认 quick 备份生效、backup_keep=5）；打开 `checkpoint_required`（须先配好 checkpoint-capable memory provider，否则 fail-closed，别盲开）；给 delegated 子任务 pin 便宜模型；确认/开启 prompt caching；对 92 个 Cron 与微信网关做回归。全部可单独回滚，不动架构。
- **阶段 2 · 外接状态层**：调研并选定一个成熟持久化/工作流方案（符合"不发明轮子"，装不上换下一个）；先把"跨会话未决状态 + 阻塞优先级"落到外部 store；Hermes 侧通过 cron 脚本读写，生产配置不动。渐进切流，随时可停用外部层回退。
- **阶段 3 · 成本治理**：把无脚本的 agent Cron 改为脚本（token 归零）；长活在后台跑、状态写外部，不再在对话里轮询；目标把 84% 长对话重发成本压下来，用 `usage_audit.jsonl` 前后对比验证。
- **阶段 4 · 复评 C**：设定明确触发条件（上游停维、成本失控、出现 B 无法覆盖的不可替代能力）再评估迁移；未触发则维持 B。

---

## 八、证据缺口与边界（不编造）

1. 六场景均为方案设计，未做实际实验；多项"当前能力"停在【源码·尚未验证】（压缩是否保未决意图、memory 插件对主会话是否生效、中断恢复本机真实样本、background 委派在本会话可用性）。
2. MCP basic_memory 已配置并启动，但日志只有启动与一次 bm_search 报错，未检索到成功工具调用记录——"作为工具实际可用"【尚未验证】。
3. `model.default` 与 `default_model` 优先级、tokenhub provider 实际连通性【尚未验证】。
4. cron 的 recover_interrupted_executions / plan_retry / fast_forward_missed_recurring 是否被真实触发、委派阻塞影响面、微信多账号/群聊、Trace 与指标看板完备性、后台中断恢复端到端有效性——均【尚未验证】。
5. 上游 release 中"durable subagents / prompt-cache 生命周期"等能力仅为官方标题级描述，本机是否具备/是否改善痛点须实测，未推断为已具备。canary 标签（含 Persistence 存储层重构）未计入"本机缺失的稳定能力"。
6. 四框架对比为 2026-11-25 时点快照，各家快速迭代（MAF Go 仍预览、OpenAI SDK nested handoff 仍 beta）；"未内置"类判断为【推断】（官方文档完整列举核心原语却未列该项），文档缺失不等于能力绝对不存在。
7. R5 在撰写时 R1–R4 尚未落盘，其内部"待 R1/R2/R3/R4"的【尚未验证】项已由本主报告用实际分报告结论回填；凡回填不掉的缺口按上条如实保留。

（报告完 · R6 汇总 · 全程只读）