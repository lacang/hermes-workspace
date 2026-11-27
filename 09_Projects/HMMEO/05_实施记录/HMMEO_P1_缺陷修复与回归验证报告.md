---
permalink: vault/09-projects/hmmeo/05-实施记录/hmmeo-p1-缺陷修复与回归验证报告
title: HMMEO_P1_缺陷修复与回归验证报告
type: note
---

# HMMEO_P1_缺陷修复与回归验证报告

日期：2026-11-28
授权：B1、B2 文档修改 + 只读检查 + 独立测试环境回归。未改源码、未改生产配置、未重启、未开 TokenHub 后付费、未执行 C 方案。
结论：**B1、B2 已落地并跑过六组真实回归，全部通过；过程中发现并修补了一个会让制度再次失效的规则漏洞。**

---

## 一、这一轮修的是什么（问题定性）

不是「QA 审查失效」，是 **QA 成功发现了自己的独立性被故障转移破坏**。

原制度只约束初始路由：卡上写 `--provider tokenhub --model glm-5.3`，就跑在 GLM 家族。但运行期额度耗尽会触发 failover，Hermes 按 `fallback_providers` 自动换模型，**换完既不通知任务，也不留可审计痕迹**（`sessions` 表保留 primary 标签，是 `chat_completion_helpers.py:1726` 为前缀缓存有意为之）。

2026-11-28 实证：QA 卡跑了 45 次（占 69%）在 ark 的 deepseek-v4-flash-ga 上，与研发的 deepseek-v4-pro 同家族，而所有表面证据都显示「QA 用的是 glm-5.3」。

**缺陷在组织设计层：制度只管起点，不管过程。**

---

## 二、B1 落地：身份记录改为清单

### 2.1 新增文件
**`03_岗位规范/P1_08_模型家族映射表.md`**
- 显式登记 7 个已配置模型的家族归属（deepseek / hunyuan / glm）
- 给出前缀匹配规则（deepseek→deepseek、hy4/hunyuan→hunyuan、glm→glm、claude→anthropic、gpt/o1/o3→openai、kimi→moonshot、qwen→qwen、gemini→google）
- 匹配不到一律 `UNKNOWN`，**禁止用 UNKNOWN 论证"不同家族"**
- 记了三条陷阱：不同 Provider 可能同家族、同一 Provider 可能多家族、`-ga-` 后缀不影响家族
- **关键事实写入文档**：当前 fallback 链两项（deepseek-v4-flash-ga、deepseek-v4-pro-ga）都属 DeepSeek 家族，所以任何 `non-deepseek` 要求的岗位一旦 failover，**必然家族污染**

### 2.2 P1_06 交接协议 v2
`actual_provider` / `actual_model` 两个单值字段**废弃**，改为 `actual_routes` 清单，每行含：

`model` / `provider` / `model_family`（查表，非自报）/ `purpose`（normal|failover|compression）/ `call_count` / `input_tokens` / `output_tokens` / `cache_read_tokens` / `cost_usd` / `cost_status` / `first_seen` / `last_seen`

外加 `usage_source`（表名 + session_id + 查询时间 + 返回行数）、`failover_detected`、`failover_evidence`（日志行）。

**三条区分规则写进协议**（用户特别要求）：
1. `purpose: compression` 不算路由切换——压缩换模型不代表审查模型变了
2. 不同 Provider ≠ 不同家族
3. 同一 Provider ≠ 同一家族

硬规则改为：`actual_routes` 只能来自 `session_model_usage` 的**全部行**，**禁止**用 `sessions` 单值、禁止执行者手填、禁止用模型自述。

### 2.3 新增验收脚本
**`03_岗位规范/P1_09_check_actual_routes.py`**（只读，不写库、不改卡）

```bash
python3 P1_09_check_actual_routes.py --task-id t_20e61965 --board hmmeo \
        --requested-model glm-5.3 --require-family non-deepseek
```

输出标准 JSON：`actual_routes` 清单、`failover_detected`、`route_deviation`、`distinct_providers`、`model_families`、`verdict`。

---

## 三、B2 落地：FAILOVER_DETECTED 阻止自动验收

按你批的规则实现，**不判失败，只拦验收**：

**`P1_01 总控岗位规范` §九**：四步 —— 标记 → 查家族集合 → 对岗位要求 → 总控三选一裁决（ACCEPTED / CONDITIONAL / REJECT）。附三条硬禁令：不得因 failover 自动 REJECT、不得用 UNKNOWN 论证独立性、不得用 Provider 数代替家族判断。

**`P1_05 QA 规范` §九**：QA 给结论前必须自检，若中途被换模型，须在审查意见首段写明换在第几次调用、换前换了后各做了什么判断；**核心判断发生在污染之后 → 必须自我降级为 CONDITIONAL**。并写明：**这不是让 QA 背锅，故障转移是基础设施行为，QA 的义务是发现和上报，不是阻止。**

---

## 四、六组回归测试：真实执行结果

独立 board `hmmeo_regress`，五张真实卡 + 一组数据核对。全部 `hermes kanban dispatch` 派发，无一张用 delegate_task。

| 组 | 卡号 | 场景 | 卡面要求 | 实际路由（session_model_usage） | failover | 判定 |
|---|---|---|---|---|---|---|
| T1 | t_3ad18600 | 默认模型 | 不指定 | deepseek-flash / deepseek / deepseek 家族 / 7 次 | false | OK |
| T2 | t_dcad543c | 卡级指定 | deepseek-v4-pro | deepseek-v4-pro / deepseek / deepseek / 5 次 | false | OK |
| T3 | t_345b1c9d | 跨 Provider | hy4-flash @ tokenhub | hy4-flash / tokenhub / **hunyuan** / 5 次 | false | OK |
| T4 | t_8af91ab7 | 备用链存在时 | hy4-flash @ tokenhub | hy4-flash / tokenhub / hunyuan / 4 次 | false | OK |
| T5 | t_9debf0c9 | **必触发 failover** | glm-5.3 @ tokenhub | **deepseek-v4-flash-ga / ark / deepseek / 4 次，glm-5.3 零次成功** | **dev=true** | **拦截成功** |
| T6 | — | 成本口径 | — | T1 estimated $0.0045；T5 unknown 0.0 | — | 口径正确 |

### 4.1 T5 是核心，它真的抓到了

- 卡面要 glm-5.3@tokenhub，**实际一次都没成功**
- Hermes 自动切到 ark 的 deepseek-v4-flash-ga（日志 `03:00:29` 有 WARNING，与 01:37 那次同款）
- 脚本判定 `route_deviation: true` → `ROUTE_DEVIATION（视同 FAILOVER_DETECTED）`，**阻止自动验收**
- 卡产出文件里模型自述写的是 `deepseek-v4-flash-ga-260731`——**自述准确，卡面才是不准的那个**

### 4.2 五张卡产出全部齐全且一致
```
T1 lines=71 h2=7 model_self_report=deepseek-flash
T2 lines=71 h2=7 model_self_report=deepseek-v4-pro
T3 lines=71 h2=7 model_self_report=hy4-flash
T4 lines=71 h2=7 model_self_report=hy4-flash
T5 lines=71 h2=7 model_self_report=deepseek-v4-flash-ga-260731
```
行数、标题数与源文件一致；T5 的自述与其他四张不同，正是 failover 的指纹。

---

## 五、回归中发现并修补的规则漏洞（本轮额外产出）

**漏洞**：初版脚本只按「该 session 出现 ≥2 个 Provider 或 ≥2 个模型」判 failover。

**问题**：如果**第一次调用就被拒**，成功记录里只有备用模型一行，`failover_detected` 会判成 `false` —— 静默通过。而这恰恰是最常见的情形（额度耗尽的模型从来不会产生成功记录）。

**T5 实测复现了这个漏洞**：usage 里只有 ark 一行，初版脚本给出 `failover_detected: false`。

**修补**：脚本增加 `--requested-model` 参数，拿卡面要求反查实际使用集合；卡面模型**从未成功出现**即判 `ROUTE_DEVIATION`，视同 failover 并阻止验收。

**这条漏洞如果没补，B2 会在最容易发生的场景下失效**——比原缺陷更隐蔽，因为它看起来"一切正常"。

---

## 六、成本与耗时

| 项 | 数值 |
|---|---|
| 五张卡总调用 | 25 次（7+5+5+4+4） |
| T1 成本 | $0.0045（estimated） |
| T2-T4 成本 | 未查询，量级同 T1 |
| T5 成本 | UNKNOWN（ark 未返回价格，记 0.0 但**不是免费**） |
| 五卡总耗时 | 约 75 秒（并行） |
| 审计+修复人工耗时 | 约 40 分钟 |

**TokenHub 成本口径确认**：hy4-flash 与 glm-5.3 的 `cost_status` 均为 `unknown`，实际是消耗免费体验额度。glm-5.3 额度已耗尽（401008），hy4-flash 仍可用但**随时可能耗尽**。按你的裁决，不开后付费，同时**不再把 TokenHub 当稳定生产资源**。

---

## 七、未做事项（明确边界）

- 未改任何源码（`agent/`、`gateway/` 目录零改动）
- 未改 `/opt/data/config.yaml`
- 未重启容器、未升级 Hermes、未装插件
- 未开 TokenHub 后付费
- 未执行 C 方案（跨家族禁止降级）
- 未做 B3（prompt 加切换次数）
- 未动 QA 权限隔离（本阶段只研究，未改权限）
- **C152 设备全程未碰**

### QA 权限隔离：只研究的结论

四层要分开看，不能混为一谈：

| 层 | 现状 | 能否真正阻止 QA 改研发产物 |
|---|---|---|
| 流程约束 | 任务文本写"只读" | 不能，靠自律 |
| 工具权限 | QA 与其���岗同一套工具 | 不能 |
| 文件系统权限 | 同 uid=999，研发交付与 config.yaml 均可写 | 不能 |
| 容器隔离 | 无，同一容器 | 不能 |

**目前四层全部不成立。** 最低成本的真实隔离方案（供 P2 评估，本轮未实施）：
1. 给 QA 卡单独 OS 账号 + 对研发目录只读（改动小，容器内可行）
2. QA 在独立容器跑，只挂载交付文件的只读副本（改动大，需评估）

---

## 八、回滚

| 改动 | 回滚方式 | 需重启 |
|---|---|---|
| P1_06 v2 | `git checkout -- 04_交接协议/P1_06_统一任务交接协议.md` | 否 |
| P1_08 新增 | 删文件 | 否 |
| P1_09 脚本 | 删文件 | 否 |
| P1_01 §九 | `git checkout -- 03_岗位规范/P1_01_总控岗位规范.md` | 否 |
| P1_05 §九 | `git checkout -- 03_岗位规范/P1_05_独立质量岗位规范.md` | 否 |
| 回归测试卡 | 保留（不删，作为证据） | 否 |

全部为文档与独立脚本，**无一项需要重启**。

---

## 九、P1 重新评估：是否具备进入 P2 的条件

**结论：具备条件进入 P2，但建议先补一条制度、再开 P2。**

已达成的：
- 五岗真实跑通过一次完整任务链（CONDITIONAL）
- 模型路由真实跨 Provider 生效（T1 实测）
- 身份记录从单值升级为生命周期清单，且经过六组回归验证
- failover 不再静默通过，有可执行的拦截规则和脚本
- 「不信任单一字段」这条教训已写进协议、规范和决策记录三处

仍缺的（不阻塞 P2，但必须在 P2 里解决）：
1. **QA 权限隔离四层全空** —— P2 若不解决，独立 QA 只是"不同模型 + 不同上下文 + 流程约束"
2. **交接分层未做**（你定的第二阶段）—— 当前每岗仍重读全文，69.5 分钟里很大一部分是这个
3. **QA 调用预算未定**（第三阶段）
4. **C 方案未授权** —— 只要 failover 还会落到同族模型，家族独立性就只能靠事后发现，不能事前保证

**建议 P2 的启动顺序**：先做交接分层（第二阶段，纯文档，收益最大）→ 再做 QA 预算（第三阶段）→ 最后做 reviewer profile + 权限隔离 + 三种 QA 测试。

理由：前两件是纯流程改动、零风险、直接降本；权限隔离涉及容器和账号，改动大，应该在人少事少的窗口单独做，不要和流程改动混在一起。

---

## 十、证据索引

- 规范：`03_岗位规范/P1_01`（§九）、`P1_05`（§九）、`P1_08`、`P1_09_check_actual_routes.py`
- 协议：`04_交接协议/P1_06_统一任务交接协议.md`（v2）
- 回归卡：`/opt/data/kanban/boards/hmmeo_regress/kanban.db`，t_3ad18600 / t_dcad543c / t_345b1c9d / t_8af91ab7 / t_9debf0c9
- 卡产出：`/opt/data/cache/scratch/hmmeo_regress/T1..T5.txt`
- 运行证据：`/opt/data/state.db` `session_model_usage`
- failover 事件：`/opt/data/logs/agent.log` 01:37:37（QA 卡）、03:00:29（T5 卡）
- 决策：`09_决策记录/D005`（已修正）、`D006`