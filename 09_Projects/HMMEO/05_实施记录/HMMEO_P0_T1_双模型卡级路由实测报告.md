---
permalink: vault/09-projects/hmmeo/05-实施记录/hmmeo-p0-t1-双模型卡级路由实测报告
title: HMMEO_P0_T1_双模型卡级路由实测报告
type: note
---

# HMMEO_P0_T1 双模型卡级路由实测报告

阶段：P0-T1（总控 2026-11-27 授权执行）
执行时间：2026-11-28 00:30:36 — 00:33:10（容器时区 CST）
环境：Hermes v0.23.1 (2026.9.24, upstream 3b421578)，Docker，容器 dc18d86276bd
授权范围：仅 T1 两张测试卡 + 必要的只读追踪。未改全局配置、未重启、未装插件、未烧录、未动生产任务。

---

## 一、最终判断：**通过（PASS）**

两张卡的**实际 Provider 与实际模型 ID** 均与卡面指定一致，且证据来自运行时计费与模型字段，不是 CLI 显示、不是任务成功返回。

| 卡 | 指定 Provider / Model | 实际 Provider / Model | 是否一致 |
|---|---|---|---|
| t_8de7660b（A） | `deepseek` / `deepseek-flash` | `deepseek` / `deepseek-flash` | ✅ |
| t_75f688a8（B） | `tokenhub` / `hy4-flash` | `tokenhub` / `hy4-flash` | ✅ |

---

## 二、两张任务卡

- **t_8de7660b** — 标题「T1-A 对照卡：DeepSeek官方 deepseek-flash」，`--model deepseek-flash --provider deepseek`，状态 done，run_id=1
- **t_75f688a8** — 标题「T1-B 对照卡：TokenHub hy4-flash」，`--model hy4-flash --provider tokenhub`，状态 done，run_id=2

两卡正文完全相同：读 `00_项目总览.md`、报总行数、写三行到指定路径。唯一变量是模型与 Provider。

---

## 三、链路逐段证据

### 1. 任务卡创建 → 数据库保存
`task_events` 表 `created` 事件 payload 原样保存了覆盖字段：

```
t_8de7660b  created  {"model_override": "deepseek-flash", "provider_override": "deepseek", ...}
t_75f688a8  created  {"model_override": "hy4-flash",      "provider_override": "tokenhub",  ...}
```

`tasks` 表对应行：
```
t_75f688a8 | model_override=hy4-flash      | provider_override=tokenhub
t_8de7660b | model_override=deepseek-flash | provider_override=deepseek
```
证据等级 **E2**（直接读库）

### 2. dispatcher 派发
```
00:30:44  hermes kanban dispatch
00:30:49  Spawned: 2
  - t_8de7660b -> default @ .../workspaces/t_8de7660b
  - t_75f688a8 -> default @ .../workspaces/t_75f688a8
```
`task_events` 记录 `claimed`（lock dc18d86276bd:1685557）→ `spawned`（pid 1685598 / 1685599）。
证据等级 **E2**

### 3. worker 实际启动命令（关键反差）
`ps -eo pid,args` 实测：
```
1685598  /opt/hermes/.venv/bin/python -m hermes_cli.kanban_worker_client
1685599  /opt/hermes/.venv/bin/python -m hermes_cli.kanban_worker_client
```
**命令行里没有 `-m hy4-flash`，也没有 `--provider tokenhub`。**

这与 `kanban_db.py:827` 的建表注释「the dispatcher passes `-m <model>` to the worker」**不符**，与 `_worker_argv()`（`kanban_db_dispatch.py:2697`）的实际实现一致（该函数收下 `task` 却完全没用）。

**但模型覆盖依然生效了。** 证据见下一节。这证明生效路径不在 worker 命令行，而在 `owner_admitted` 之后的 profile owner 侧（gateway 进程 pid 1629941 内部按任务记录解析）。该消费点的具体代码位置本轮未定位。
证据等级 **E2**（进程实测）+ **E1**（实现不一致）

### 4. worker 接收与绑定
```
t_8de7660b  owner_admitted  session_id=local-cbe09ec6..., pid=1629941
t_75f688a8  owner_admitted  session_id=local-ed5784c6..., pid=1629941
t_8de7660b  worker_bound    pid=1685673
t_75f688a8  worker_bound    pid=1685676
```
两卡被分到**两个不同的 session**，各自独立上下文。
证据等级 **E2**

### 5. 实际模型调用证据（本节是判定的核心）
来自 `state.db` 的 `sessions` 表，字段是运行时计费与模型身份，不是配置回读：

| 卡 | session | model | billing_provider | billing_base_url | api_calls | in/out tokens | 成本 |
|---|---|---|---|---|---|---|---|
| A t_8de7660b | local-cbe09ec6… | **deepseek-flash** | **deepseek** | https://api.deepseek.com/v1 | 15 | 20,760 / 2,648 | **$0.00726** |
| B t_75f688a8 | local-ed5784c6… | **hy4-flash** | **tokenhub** | https://tokenhub.tencentmaas.com/v1 | 9 | 27,826 / 1,646 | **$0.00** |

两项关键交叉验证：
- **billing_base_url 不同**：一个打到 api.deepseek.com，一个打到 tokenhub.tencentmaas.com。这不是「换个模型名」，是真的换了服务端。
- **计费口径不同**：A 卡产生了真实美元成本；B 卡成本为 0（TokenHub 该模型在账户下未计价或免费额度内）。

证据等级 **E2**

### 6. 真实返回结果
两卡产出文件均生成、内容正确：

```
t1_A_deepseek.md → lines=41 / reader=subagent / done=yes
t1_B_hy4.md      → lines=41 / reader=subagent / done=yes
```
（两文件均被 vault 钩子自动加了 frontmatter，不影响三行内容）

`task_runs.metadata`（B 卡）：
```json
{"line_count": 41, "wc_l": 40, "note": "末行无换行符，实际行数 41；wc -l 仅数换行符得 40",
 "output_file": "/opt/data/workspace/09_Projects/HMMEO/05_实施记录/t1_B_hy4.md", "verified": true}
```
证据等级 **E2**

### 7. 执行日志
`task_events` 完整记录 created → claimed → spawned → owner_admitted → worker_bound → heartbeat → worker_result → completed，两卡时序完整，无中断、无重试。
证据等级 **E2**

---

## 四、失败链路

**无。** 两张卡均一次跑通，无重试、无超时、无崩溃。

但保留一条**实现层面的不一致**（不是本次失败，是隐患）：
- 建表注释声称 dispatcher 会向 worker 传 `-m <model>` / `--provider <name>`
- 实测 worker argv 完全不含这两个参数
- 模型却确实生效了

结论：**注释描述的机制与真实机制不是一回事。** 真实机制藏在 profile owner 侧，本轮未定位到具体代码行。这意味着——任何未来对 worker 启动参数的阅读式修改，都可能改在一个根本不起作用的点上。

---

## 五、成本实测

- A 卡（DeepSeek 官方）：$0.00726
- B 卡（TokenHub Hy4 Flash）：$0.00
- 合计：**$0.0073**（约 5 分钱人民币以内）

B 卡 9 次 API 调用、27,826 输入 token，成本计 0。若长期如此，研究员岗放 hy4-flash 的实际成本接近零，但**不能据此认定永久免费**——计费信息为 `cost_status` 未标 actual，属估算口径。

---

## 六、对我上一份 E1 推断的更正（必须记录）

P0_001 报告里我依据源码判定卡级覆盖「高度可疑失效」，并把「卡级手工路由」路线降级。

**实测推翻了那个推断。** 源码里看到的 argv 缺失、全局 grep 无消费点，只说明「消费点不在我搜到的地方」，不等于不生效。

教训入库：**E1 推断不能替代 E2 裁决；反过来的方向同样成立——源码看起来不通，也必须实测才能判死。** 这条写入项目红线执行记录。

---

## 七、遗留问题（不影响 T1 通过判定）

1. 模型覆盖的真实消费点未定位（profile owner 侧，pid 1629941 内部）。后续若要改路由逻辑，必须先定位这里。
2. `delegation.provider` 能否吃 `tokenhub`（T2 范畴）仍未验证。T1 的通道是 kanban，不是 delegate_task，两者机制不同，**不能互相证明**。
3. B 卡 `cost_status` 为估算口径，TokenHub 长期计费规则未知。
4. `model.default`（`deepseek-chat`）残留未动，按总控裁决暂缓。

---

## 八、下一阶段建议（等总控裁决，不自动进入）

1. **T2 是否仍需要**：T1 已证明「按卡指定模型」可行。若后续岗位分工全部走 kanban，T2（全局 pin delegate_task）可能根本不需要做。建议先明确「岗位任务是否一律通过 kanban 派发」——若是，T2 可直接取消。
2. **批准定位消费点**（只读）：花 15 分钟把 profile owner 侧读 `model_override` 的代码路径找出来，写进 `09_决策记录`，避免后人改错地方。
3. **P1 可以先动**：卡级路由已验证，P1 的五岗规范与交接协议可以开工，模型分配规则按「卡级 override」写，不再依赖全局 pin。

**本阶段到此停止。**