---
audience: 机器
project: Hermes Evolution
updated: 2026-11-25 16:40 CST
permalink: vault/09-projects/hermes-evolution/decisions
---

# 决策台账

格式：编号 / 决策 / 理由 / 被否方案 / 风险 / 状态。状态 `已定` 或 `待批（未执行）`。

## DEC-01 本轮不升级生产

- 决策：只准备，不执行镜像更新、不重启任何服务。
- 理由：生产边界明令禁止；本机是 docker-managed 安装，`updateMechanism=external`，更新必然重启网关并打断正在跑的 cron。〔实测+源码〕
- 被否方案：直接在容器内 `hermes update` —— 被命令闸门判定危险，且会杀在跑的 agent。
- 风险：v0.23.4 的收益本轮拿不到。
- 状态：已定。

## DEC-02 不启用 compression.checkpoint_required

- 决策：保持 `false`，不出生产配置补丁。
- 理由：全局无 provider 声明 checkpoint API v2；启用后压缩直接 fail-closed，会话挂起。隔离测试 B2/B3 已复现。〔实测+源码〕
- 被否方案：直接把配置改 `true` 依赖内置 memory —— 内置 memory 不是 v2 provider，会立刻阻断所有压缩。
- 风险：压缩失败时仍可能丢上下文（当前状态的固有风险，不是本次引入）。
- 状态：已定。

## DEC-03 不把日志中的 cache 命中归功于 prompt_caching 配置

- 决策：记录为"上游自动前缀缓存"，不改 `cache_ttl`。
- 理由：`anthropic_prompt_cache_policy` 对 custom 路由返回 `(False, False)`；`cache=` 来自上游 `prompt_tokens_details.cached_tokens`；全库零 `write=`。〔实测+源码+日志〕
- 被否方案：把 `cache_ttl: "1h"` 当生效证据；或给 custom provider 强行声明 `prompt_caching: true`（上游已自动缓存，收益不明，且有 400 风险）。
- 风险：上游 TTL 不可控，缓存失效时成本与限流同时上升。
- 状态：已定。

## DEC-04 不安装 advanced-delegation 到生产

- 决策：只在隔离环境研究模型路由，生产 `delegation.backend` 保持默认。
- 理由：插件未安装；配置写 `model_map` 会 fail-closed 报错，不会静默降级。〔实测〕
- 被否方案：改生产 config.yaml 写 model_map —— 直接让 delegate_task 不可用。
- 风险：暂时拿不到按任务难度路由带来的省钱效果。
- 状态：已定。

## DEC-05 Cron 数字以实测为准

- 决策：记录 106 个（启用 23 / 停用 83），不用报告的 92。
- 理由：报告生成于 2026-11-25 01:41，实测 16:30，期间数量已增长；任务书"约 20"对应启用数。〔实测+文档〕
- 被否方案：沿用 92 或 20 作为总量。
- 风险：报告与台账数字不一致，需注明时点。
- 状态：已定。

## DEC-06 升级回滚采用"镜像 tag 回退 + 生产配置/数据不改动"策略

- 决策：升级只动镜像 tag，配置与数据卷保持原样；回滚即切回旧 tag。补丁脚本默认 dry-run。
- 理由：容器化安装，配置与数据都在挂载卷，与镜像解耦；这样回滚不需要恢复数据。〔源码+推断〕
- 被否方案：升级时同时改 config.yaml 和 Cron —— 回滚面变大，不符合最小可回滚。
- 风险：若 v0.23.4 需要配置迁移，纯 tag 回退不足以覆盖，需补 schema 迁移验证。
- 状态：待批（未执行）。

## 生产变更清单（全部待批，本轮零执行）

| 变更 | 目标 | 前置条件 | 回滚 | 状态 |
|---|---|---|---|---|
| 镜像 v0.23.1 → v0.23.4 stable | 生产容器 | 用户批准 + A5/A7 补测 | 切回旧 tag | 未执行 |
| `compression.checkpoint_required: true` | config.yaml | 找到 v2 provider 并全流程实测 | 改回 false | 已否决，不提交 |
| `prompt_caching.cache_ttl` 调整 | config.yaml | 无（当前上游自动缓存） | 原值 1h | 无收益，不提交 |
| 安装 advanced-delegation + 配置 model_map | 生产插件/config | 隔离路由矩阵 + 降质验证 | 卸载插件 + backend 回 default | 未执行 |
| Cron 由 106 清理停用 83 个 | jobs.json | 用户批准 + 备份 | 恢复 jobs.json 备份 | 未执行，且本轮明令禁止触碰 |

## 落地纪律

每一次改动必须同时留下：改了什么文件、为什么、怎么测、怎么回滚。写进 CHANGELOG.md。