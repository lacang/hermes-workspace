---
permalink: vault/09-projects/hmmeo/05-实施记录/hmmeo-p1-缺陷修复-身份链路审计报告
title: HMMEO_P1_缺陷修复_身份链路审计报告
type: note
---

# HMMEO P1 缺陷修复：模型身份链路审计报告

日期：2026-11-28
授权：只读审计。未改 config.yaml、未改源码、未重启、未升级、未装插件。
结论：**原定缺陷「系统提示渲染取备用链首项」不成立。真实缺陷是故障转移导致的静默降级 + 审计数据源选错。**

---

## 零、结论先行（这一段推翻了上一份报告的判断）

上一份试运行报告写的是：system prompt 的模型身份行从 `config.yaml:2190` 的 `fallback_providers[0]` 推断而来，导致模型认错自己。

**这个判断是错的。** 我查完整链路后确认：

1. 系统提示的身份行取的是 `agent.model` / `agent.provider`（`agent/system_prompt.py:530-532`），是运行时真实值，不是从备用列表推断的。
2. failover 发生时会主动改写这两行（`agent/chat_completion_helpers.py:1726` `rewrite_prompt_model_identity`），所以屏幕上显示的 ark 是**当时的真实路由**。
3. 真正发生的事：QA 卡跑到第 16 分钟，TokenHub 返回 `401008 免费体验额度已耗尽且未开启后付`，Hermes 自动切到 ark 的 `deepseek-v4-flash-ga-260731`，之后 45 次调用全在这个模型上。
4. **QA 自述「我是 ark 的 deepseek-v4-flash-ga」是准确的，它主动上报的「我可能跟研发同家族」也是对的。** 我上一份报告说它「说的身份是假的」，这个指控错了。
5. 失真的是 `sessions` 表：它只存 primary 标签（glm-5.3 / tokenhub），看不出中途换过模型。我上一份报告「63 次调用全在 tokenhub」也是错的。

一句话：**显示层是诚实的，审计层是残缺的，我上一轮的结论是拿残缺数据下的判断。**

这是本项目第二次同类错误（第一次是 P0_001 凭源码判路由断链）。共同点：用单一数据源下结论。已记入失败案例。

---

## 一、系统提示生成入口与数据流（用户要求 1）

### 入口
`agent/system_prompt.py:530-532`

```python
trailer = (("Session ID", agent.session_id if agent.pass_session_id else None),
           ("Model", agent.model),
           ("Provider", agent.provider),
           ("Platform", agent.platform))
return timestamp_line + "".join(f"\n{label}: {value}" for label, value in trailer if value)
```

### 完整数据流
1. **卡级覆盖写入**：`hermes kanban create --model X --provider Y` → `tools/kanban_tools.py:1113-1145` 写 `model_override` / `provider_override`
2. **gateway 读取**：`gateway/session_kanban.py:52-55` 把三个 override 塞进 `params_policy`
3. **策略构建**：`:57` `build_policy(params_policy, config, ...)`；若 model 为空则 `:58-60` 用 `_resolve_gateway_model` 兜底
4. **会话创建**：`:102` `create_local_session(..., trusted_policy=policy, ...)`
5. **agent 属性**：policy 的 model/provider 落到 `agent.model` / `agent.provider`
6. **prompt 渲染**：`system_prompt.py:530` 读这两个属性写进 trailer
7. **failover 改写**：`chat_completion_helpers.py:2067` 触发 → `:1726` 用正则替换 `^Model: .*$` / `^Provider: .*$` 的**最后一次**出现
8. **切回 primary**：`route_binding.py:137` 同样调用改写，恢复 primary 标签，保证 prefix cache 命中

### 关键设计（注释原话）
`rewrite_prompt_model_identity` docstring：*"Not persisted: the stored row keeps the primary's labels so a restored primary replays a byte-identical prompt (prefix cache intact)."*

即：**为了让前缀缓存命中，数据库故意保留 primary 标签**。这是有意设计，不是 bug。代价是审计看不到 failover。

---

## 二、为什么 ark 进入系统提示（用户要求 2）

不是「从备用链首项推断」，是**真的切过去了**。

日志铁证（`/opt/data/logs/agent.log:1486`）：
```
2026-11-28 01:37:37,616 WARNING [local-7f39ebbd...] agent.chat_completion_helpers:
Profile default: glm-5.3 via tokenhub refused for billing/credits —
using fallback deepseek-v4-flash-ga-260731 via ark.
Top up credits, or run `hermes model` to pick a model this account can use.
```

TokenHub 原始错误（我直连复现，E2）：
```
401008 permission_error
服务免费体验额度已耗尽，且未开启后付付费，无法访问。
请去 Console > 在线推理服务 开启后付费。
```

同一时刻 `hy4-flash` 调用正常返回 → **同一账号下 hy4-flash 的免费额度还有，glm-5.3 的已耗尽**。

`config.yaml:2190` 的 `ark.model = deepseek-v4-flash-ga-260731` 只是「备用链第一站是谁」，切换后 agent.model 被设为该值，prompt 如实显示。**取值路径正确，问题是它切了。**

---

## 三、实际生效顺序（用户要求 3）

```
卡级 override（最高）
  ↓ 无则
profile/config 的 runtime_provider + default_model
  ↓ 请求失败且判定可 failover
fallback_providers[0] → [1] → ...
  ↓ 主链路恢复
route_binding 切回 primary，prompt 同步改回
```

本次实测顺序（E2）：
- 研究/设计/研发：卡级 override 直接生效，全程无切换
- QA：卡级 override 生效（glm-5.3）→ 01:37 被拒 → fallback[0] ark → 直到任务结束

---

## 四、其他身份信息来源及其一致性（用户要求 4）

| 来源 | 记录什么 | 本次实际值 | 可信度 |
|---|---|---|---|
| `agent/system_prompt.py:530` 系统提示 | 当前路由的 model/provider | QA 后半段 ark | **准确**，但只反映「当下」，不反映历史 |
| `sessions.model` / `billing_provider` | **primary 标签**，不随 failover 变 | glm-5.3 / tokenhub | **不准**，缺 failover |
| `session_model_usage` | 按 model+provider 分行聚合 | 见下表 | **最准**，但要主动去查 |
| `agent.log` | failover 事件（WARNING 行） | 1 条，01:37:37 | 准确，但非结构化、不在 DB |
| 模型自述 | 读 system prompt 后的复述 | QA 说 ark | 在其自述时点准确，**不可作审计证据** |
| CLI `hermes model` / 卡面 | 配置值 | glm-5.3 | 只反映意图 |

### `session_model_usage` 实测（E2，本次唯一可信的分布数据）

| 岗位 | model | provider | 调用 | 输入 | 输出 | cache_read | 成本 | 状态 |
|---|---|---|---|---|---|---|---|---|
| 研究员 | hy4-flash | tokenhub | 33 | 206,159 | 27,008 | 2,373,376 | 0.0 | unknown |
| 设计师 | deepseek-v4-pro | deepseek | 41 | 184,935 | 31,631 | 2,603,392 | 0.2420 | estimated |
| 研发 | deepseek-v4-pro | deepseek | 50 | 222,264 | 53,828 | 3,701,248 | 0.3347 | estimated |
| 研发（压缩） | deepseek-v4-pro | deepseek | 1 | 7,646 | 13,095 | 0 | 0.0310 | — |
| **QA 前段** | **glm-5.3** | **tokenhub** | **18** | **575,703** | **8,116** | 462,336 | 0.0 | unknown |
| **QA 后段** | **deepseek-v4-flash-ga** | **ark** | **45** | **298,122** | **43,381** | 4,258,560 | 0.0 | unknown |
| QA 压缩 | deepseek-v4-flash-ga | ark | 2 | 10,043 | 31,068 | 2,048 | 0.0 | unknown |

**QA 实际是 18 次 GLM + 45 次 DeepSeek 家族的混合体**，45 次占 69%。ark 的 deepseek-v4-flash-ga 与研发的 deepseek-v4-pro **同属 DeepSeek 家族**。

→ 「QA 与研发使用不同模型家族」这个前提，在 01:37 之后**不再成立**。

---

## 五、修复方案设计（不实施，待批）

### 方案 A：改 prompt 渲染 —— **不采纳**
因为渲染本来是对的。改了反而错。

### 方案 B：让 failover 留痕（推荐，主修）
三处改动，按侵入程度从低到高：

**B1（必做，零风险）**：把任务卡的 `actual_*` 定义从「单值」改为「清单」。
`P1_06` 的 `actual_provider` / `actual_model` 改为可重复字段：
```
actual_routes:
  - {model: glm-5.3, provider: tokenhub, calls: 18, in: 575703, out: 8116, cost: 0.0, cost_status: UNKNOWN}
  - {model: deepseek-v4-flash-ga-260731, provider: ark, calls: 45, in: 298122, out: 43381, cost: 0.0, cost_status: UNKNOWN}
failover_detected: true
```
数据源固定为 `session_model_usage`，禁止用 `sessions` 表的单值。

**B2（建议，需授权，低风险）**：总控验收时加一条硬检查——
`session_model_usage` 里该 session 出现 ≥2 个 provider → 自动标记 `FAILOVER_DETECTED`，该任务不得直接 ACCEPTED，总控必须重新判定「该任务的独立性前提是否仍成立」。
本次若执行此规则，QA 卡会被拦下并要求说明，而不是我事后才发现。

**B3（可选，需评估）**：在系统提示里加一行历史事实，例如
```
Route switches this session: 1 (glm-5.3→deepseek-v4-flash-ga @ 01:37:37)
```
让模型知道自己不是一开始就是当前模型。副作用：破坏 prompt 字节稳定性、影响 prefix cache。**建议只在 prompt 重建时（压缩边界）写入，不逐轮刷新。**

### 方案 C：禁止静默降级跨家族（需你拍板，风险中等）
当前策略是「能跑就跑」，对聊天没问题，但对「QA 必须与研发不同家族」这种制度性要求是致命的——它会在无人知情的情况下破坏制度前提。

建议加一条岗位级约束：卡上可声明 `require_model_family: non-deepseek`，failover 若落到被排除的家族，**该任务直接失败并 BLOCKED**，而不是降级继续。这需要改 failover 策略逻辑，属源码改动，必须单独授权。

### 是否需要重启
- B1：只改文档/流程，**不需要重启**
- B2：若做成验收脚本/命令行检查，**不需要重启**；若做进 gateway，需要重启
- B3：改 prompt 渲染，**需要重启**
- C：改 failover 策略，**需要重启**

---

## 六、哪些身份信息可靠、哪些只能标 UNKNOWN（用户要求 6）

**可靠（E2）**
- 某个 session 用过哪些 model/provider、各多少次、各多少 token：`session_model_usage`
- 是否发生过 failover：`agent.log` 的 WARNING 行（可 grep）
- 当前这一刻的路由：系统提示（与 `agent.model` 一致）

**只能标 UNKNOWN**
- 每一次调用具体用的哪个模型（`session_model_usage` 是聚合，不含时间序列；精确归属只能靠日志时间线推断，不构成证据）
- TokenHub 的真实计费：hy4-flash 与 glm-5.3 均返回成本 0，实际是消耗免费体验额度（会耗尽），**不是免费**；额度余量与折算金额未在 API 返回，只能登录控制台看 → UNKNOWN
- ark 的计费：`cost_status=unknown`，未返回价格 → UNKNOWN

**不可作为审计证据**
- 模型自报身份（本次它恰好是对的，但机制上不可依赖：它只是复述 prompt）
- 卡面显示的 model、CLI 输出、配置文件字段

---

## 七、回归测试设计（用户要求 7）

五组，全部可在不重启的前提下用 Kanban 卡跑：

| # | 场景 | 构造方式 | 通过判据 |
|---|---|---|---|
| T1 | 默认模型运行 | 建卡不指定 model/provider | `session_model_usage` 只有 1 行，等于 default_model |
| T2 | 卡级指定模型 | 指定 deepseek-v4-pro/deepseek | usage 只有 1 行且匹配卡面 |
| T3 | 跨 Provider 卡级覆盖 | 指定 hy4-flash/tokenhub | usage 只有 1 行，billing_base_url 为 tokenhub |
| T4 | 备用链存在时 | 保持现 config 不变，跑 T1-T3 | 不触发 failover，usage 仍为单行 |
| T5 | 实际模型与备用链首项不同 + **强制触发 failover** | 指定一个必然被拒的组合（如已耗尽额度的 glm-5.3/tokenhub），或临时指向不可达 base_url | **必须出现 usage 两行 + 日志有 WARNING + 任务卡标记 FAILOVER_DETECTED 且不得自动 ACCEPTED** |

T5 是本次的核心用例——现有机制在 T5 下是**静默通过**的，这正是要修的。

补充一条 T6（成本口径）：任何 cost_status 为 unknown 或 0 的，交接记录必须写 UNKNOWN，不得写 0。

---

## 八、回滚方案（用户要求 8）

| 修复项 | 回滚操作 | 是否需重启 |
|---|---|---|
| B1 交接协议字段变更 | `git checkout -- 04_交接协议/P1_06_统一任务交接协议.md` | 否 |
| B2 验收检查脚本 | 删除脚本文件，移除调用点 | 否 |
| B3 prompt 历史行 | 还原 `agent/system_prompt.py` 改动（保留改前 diff），重启 | 是 |
| C failover 家族约束 | 还原 failover 策略文件，重启 | 是 |

所有改动执行前必须先 `git diff > 改动前快照.patch` 并存档。

---

## 九、附带查清的两件事

1. **TokenHub 成本 0 的真实含义**：hy4-flash 与 glm-5.3 都在消耗「免费体验额度」，额度耗尽后未开后付费即 401008。所以成本 0 **不是免费，是会耗尽的试用资源**。上一份成本矩阵里「UNKNOWN」的标注是对的，但现在知道了它的物理含义，建议补注。
2. **为什么研究岗没被拒**：hy4-flash 的免费额度仍在。这条额度什么时候耗尽不可知，意味着**任何依赖 tokenhub 的岗位随时可能被静默切到 ark**。这是个定时炸弹，不是一次性事故。

---

## 十、需要总控裁决

1. B1（交接协议改多路由清单）——建议直接批，纯文档，零风险。
2. B2（FAILOVER_DETECTED 硬拦）——建议批，但要定「拦下之后怎么办」：重新指定模型重跑，还是允许 CONDITIONAL 通过。
3. B3（prompt 加切换历史）——**建议缓**，收益不抵 prefix cache 损失。
4. C（跨家族禁止静默降级）——这是唯一能真正保证「QA 独立性」的机制，但改 failover 逻辑属源码修改，需要单独授权 + 重启。
5. **TokenHub 后付费是否开启**：不开启的话，tokenhub 系模型随时会掉。要么开，要么把这些岗位换到别的 Provider。