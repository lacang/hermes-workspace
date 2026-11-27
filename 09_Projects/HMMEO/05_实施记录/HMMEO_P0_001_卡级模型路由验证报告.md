---
permalink: vault/09-projects/hmmeo/05-实施记录/hmmeo-p0-001-卡级模型路由验证报告
title: HMMEO_P0_001_卡级模型路由验证报告
type: note
---

# HMMEO_P0_001 卡级模型路由验证报告

阶段：P0 — 多模型路由能力验证（只读检查部分）
日期：2026-11-28
执行方式：只读。未修改配置、未重启容器、未升级、未安装插件、未烧录设备。
环境：Hermes v0.23.1 (2026.9.24, upstream 3b421578)，Docker，容器 dc18d86276bd

证据口径：E0 推测 / E1 文档或源码依据 / E2 实际命令执行 / E3 自动化测试 / E4 真机或生产验证

---

## 一、本阶段目标

回答一个问题：**在这台 0.23.1 上，能不能给「一张任务卡」指定它用哪个模型跑。**

不是「参数是否存在」，而是「指定之后，执行时是否真的用了那个模型」。

---

## 二、八项检查结论

### 检查 1：Kanban 是否支持卡级 model/provider 覆盖
**结论：写入链路完整，读取链路缺失（关键）。**

三条链路分开看：

- CLI 创建：`hermes_cli/kanban_parser.py:199` 定义 `--model` → `dest=model_override`；`:203` 定义 `--provider` → `dest=provider_override`。**E1**
- Agent 工具：`tools/kanban_tools.py:1113` 读 `args.get("model")` / `args.get("provider")`，`:1114` 校验 `provider` 必须同时给 `model`，`:1145` 写入任务。**E1**
- 存储：`hermes_cli/kanban_db_connect.py:876` 建列 `("model_override", "model_override TEXT")`，同处有 `provider_override`。**E1**
- 展示：`hermes_cli/kanban.py:516` `if task.model_override:` 在详情里打印 `model = <值>`。**E1**

**但是**：`grep -rn '\.model_override' /opt/hermes --include='*.py'`（排除 dashboard 前端与 transcription 模块）**返回空** —— 没有任何 Python 侧代码在运行时读取该字段去设置模型。

### 检查 2：`hermes kanban create --help` 真实参数
```
--model MODEL_OVERRIDE
--provider PROVIDER_OVERRIDE
```
**E1**（本机 CLI 实际输出）

### 检查 3：覆盖参数保存在哪里
SQLite 任务库 `tasks` 表，两列：`model_override TEXT`、`provider_override TEXT`。
同表还有 `reasoning_effort TEXT`（每卡推理档位覆盖）。**E1**

### 检查 4：任务执行时是否真正读取（本报告最重要的一条）
**结论：当前实现下，极可能不生效。需 E2 实测裁决。**

证据链：

1. `hermes_cli/kanban_db.py:827-835` 的建表注释明确写：
   > Per-task model override. When set, **the dispatcher passes `-m <model>` to the worker**...
   > Provider the model override belongs to. When set..., **the dispatcher passes `--provider <name>`**
   —— E1（注释）

2. 实际派发代码 `hermes_cli/kanban_db_dispatch.py:2697`：
   ```python
   def _worker_argv(task: Task, profile_arg: str, hermes_home: Optional[str]) -> list[str]:
       """The profile owner executes; this subprocess only waits for its receipt."""
       import sys
       return [sys.executable, "-m", "hermes_cli.kanban_worker_client"]
   ```
   **函数签名收下了 `task`，body 里完全没用它。返回的 argv 不含 `-m`，也不含 `--provider`。** —— E1（源码）

3. `_restart_safe_worker_argv()`（同文件 2716 行）只做 systemd scope 包装，不追加模型参数。 —— E1

4. `hermes_cli/kanban_worker_client.py` 全文无 `model_override` / `provider_override` 字样。 —— E1

**判定**：注释描述的行为与实现不符。写入能存、详情能显示，但派发命令行没有带上模型，worker 侧也没有从库里读回来。**「任务卡显示模型名称」属于展示态，不构成生效证据。**

定级：**E1 源码级「高度可疑失效」**。不能凭源码断言 100% 失效（执行实体是 profile owner，可能另有路径读库），但已足以把「卡级覆盖」从「已具备能力」降级为「待验证假设」。

### 检查 5：delegate_task 是否支持不同模型独立调用
**结论：不支持按调用指定。**

- 入参只有 `goal` / `context` / `output_schema` / `images`。无 `model`、无 `provider`。 —— E1（工具 schema）+ E2（本机实跑）
- 想换模型只有一条路：config 全局 pin `delegation.model` + `delegation.provider`（config.yaml 第 1674-1676 行，当前是注释）。 —— E1
- 实跑证据（本报告 E2 级）：派 1 个只读子代理 `deleg_82778dc5`，4.48s 返回，返回体含 `"model": "deepseek-flash"`、`cost_usd: 0.001818`、`live_transcript: /opt/data/cache/delegation/live/deleg_82778dc5/task-0.log`。 —— E2

### 检查 6：TokenHub 能否被委派任务实际调用
**结论：Provider 侧已装备齐，委派侧未验证。**

- `providers.tokenhub` 已配 `base_url: https://tokenhub.tencentmaas.com/v1`、`key_cmd: cat /opt/data/.hunyuan_key`。 —— E1
- 真实调用 `/v1/models` 成功，返回在线模型：`hy4-flash`（ctx 1,024,000 / out 64,000）、`hy4`（同）、`hy3`、`deepseek/deepseek-flash`、`deepseek-v4-pro-0813`、`glm-5.3` 系、`kimi-k3.1-pro`、`minimax-m3.1-flash` 等。 —— E2
- 委派侧解析走 `resolve_runtime_provider(requested=...)`，该函数梯子里有「named custom provider」一级（`runtime_provider.py:1044-1051`），理论上可吃 `tokenhub`。但 config 注释只列了 `openrouter, nous, zai, kimi-coding, minimax`，两者矛盾。 —— E1（冲突证据），**未验证**

### 检查 7：日志能否确认真实 Provider 和模型身份
- `delegate_task` 返回体自带 `model` 字段 + `live_transcript` 路径，可直接作为模型身份证据。 —— E2（已验证）
- transcript 实测可读：`/opt/data/cache/delegation/live/deleg_82778dc5/task-0.log`。 —— E2
- Kanban worker 有 per-task append 日志（`_open_worker_log`，`kanban_db_dispatch.py:2704`），但日志里是否打印 provider/model 未验证。 —— E1 / 未验证

### 检查 8：`model.default` 与 `default_model` 不一致的实际影响
- `config.yaml:81` `model.default: "deepseek-chat"`
- `config.yaml:2195` `default_model: deepseek-flash`
- `deepseek-chat` 已不在 DeepSeek API 的 `/v1/models` 返回清单中（现存：`deepseek-flash`、`deepseek-v4-pro`）。 —— E2
- 实际生效路径走 `runtime_provider: deepseek` + `default_model: deepseek-flash`，实跑子代理返回 `model: deepseek-flash` 佐证。 —— E2
- 影响面：任何读 `model.default` 的路径（含 `--model` 不传时的某些分支）会拿到一个不存在的 ID。属**静默隐患**，会让「改了没效果」的排查指向错误方向。 —— E1

---

## 三、最小对照测试设计（待授权执行）

### T1 卡级覆盖实测（唯一能裁决检查 4 的测试）
- 建两张卡，内容完全相同：让子代理读 `/opt/data/workspace/09_Projects/HMMEO/00_项目总览.md`，输出总行数与末行前 20 字、写到固定路径。
- A 卡：不带 `--model`（走 profile 默认 deepseek-flash）
- B 卡：`--model hy4-flash --provider tokenhub`
- 采集证据：
  1. 建卡后 `ps -ef | grep kanban_worker` 抓 worker 实际 argv
  2. 卡跑完读 per-task 日志，找 provider/model 标识
  3. 产出文件对比（内容应一致，证明是同任务不同模型）
- **通过判据（三选一即可，缺一不算通过）**：argv 出现 `hy4-flash`；或日志出现 `hy4-flash`/`tokenhub`；或运行时返回体 model 字段为 `hy4-flash`。
- 反判据：只在 `hermes kanban show` 里看到 `model = hy4-flash` —— 那是展示态，**不算**。
- 成本：两卡各一次短任务，按已验证量级估算合计 < $0.01。
- 授权需求：无需改配置。仅新建任务卡。

### T2 委派侧调 TokenHub（备用路线，需改配置）
- 把 `delegation.provider: tokenhub` + `delegation.model: hy4-flash` 取消注释 → 重启 gateway 生效。
- 跑一次 `delegate_task`，看返回体 model 字段是否变 `hy4-flash`。
- **风险**：全局生效，所有子代理（含固件类）一起切混元；需重启容器/网关。
- 授权需求：**需单独授权**（生产配置变更 + 重启）。仅在 T1 判定失败时启动。

### T3 三档对照（T1 通过后）
- 同一任务分别用 `deepseek-flash` / `hy4-flash` / `hy4`，记录：耗时、token、成本、输出质量人工判分。
- 产出《02_模型能力矩阵.md》的初始数据。

---

## 四、潜在风险

1. **P1 路线可能被迫改道**：若 T1 证明卡级覆盖不生效，「卡级手工路由」这条零成本路线作废，按岗位分模型只能靠 `delegation` 全局 pin（一刀切）或建多个 profile（真隔离但重）。
2. **全局 pin 的连带伤害**：把所有子代理切到混元，包括固件这类它已经翻车两次的活。
3. **混元在本项目内的历史包袱**：M5 ADV 固件、C152 固件两次产出不可用（用户实测，E4 级证据）。这不影响它做研究岗，但一旦被全局 pin 波及研发岗，会重复踩坑。
4. **`model.default` 残留**会持续制造「配置改了不生效」的假象，属排查噪音源。
5. **成本不可控点**在并发子代理数量，不在单价。一次 4.5 秒委派 = $0.0018，10 个并行跑一小时仍在分钱级；真正烧钱的是无证据的循环重试。

---

## 五、已完成 / 未完成

**已完成并验证（E1-E2）**
- 八项检查全部完成，均给出源码或命令出处
- 委派能力实跑验证（deleg_82778dc5）
- TokenHub 与 DeepSeek 真实模型清单实拉
- HMMEO 项目档案目录建立

**已完成但未验证**
- 卡级覆盖「可能失效」的判断（E1，需 E2 裁决）
- `delegation.provider: tokenhub` 能否解析（E1 推断，未试）

**方案已准备但未执行**
- T1 / T2 / T3 三个测试
- P1 岗位规范与交接协议文件（等 P0 裁决后再写，避免白写）

**受环境限制无法执行**
- 设备侧（M5/C152）真机验证：需用户按电源键、需烧录授权

---

## 六、需要总控决策的三件事

1. 是否授权执行 T1（新建两张卡实跑，不改配置，成本 < $0.01）。
2. 是否授权 T2（改 delegation 两行 + 重启 gateway），仅在 T1 失败时。
3. 是否授权先修 `model.default` 残留（改一行注释掉或统一为 `deepseek-flash`，需重启生效）。