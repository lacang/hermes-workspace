---
audience: 机器
project: Hermes Evolution
task: B
status: 完成（结论：不可启用，不出生产补丁）
updated: 2026-11-25 16:45 CST
permalink: vault/09-projects/hermes-evolution/reports/b-checkpoint-门禁调查
---

# 任务 B · Checkpoint 门禁调查

结论先行：**`compression.checkpoint_required` 当前不能打开。** 全局找不到任何实现 checkpoint API v2 的 provider；打开后压缩会直接 fail-closed 抛错，而不是"增强保护"。生产配置补丁不出。

## 1. provider 真实实现

- 契约常量 `PRE_COMPRESS_CHECKPOINT_API_VERSION = 2`，基类 `MemoryProvider.pre_compress_checkpoint_api_version = 1`。〔源码：`/opt/hermes/agent/memory_provider.py:37,106`〕
- `MemoryManager.supports_pre_compress_checkpoint(version)` 只有当某 provider 的版本 ≥ 要求版本才返回 True；v1 不算合格。〔源码：`memory_manager.py:714-722`〕
- 核心流程 `_pre_compress_memory_context(agent, messages, checkpoint_required)`：当 required=True 且无合格 provider，抛 `CompressionCheckpointUnavailable`，消息为 `BLOCKED_MISSING_PREREQUISITE...`。〔源码：`conversation_compression.py:2864-2882`〕
- 边界：gate 绑定所有压缩权限——服务端 native compaction 被抑制、post-turn 微压缩强制关、proactive prune 在调用点被抑制、codex_app_server 模式在 init 直接拒绝。插件 context engine 在 `compress()` 之外改消息的路径不覆盖。〔源码：config.yaml:392-407 注释 + `conversation_compression_checkpoint.py:97-106`〕
- 实测复现：隔离用例 B2 抛错文案与源码一致；B3 得到 `none=false, legacy_only=false, v2=true`；B4 codex_app_server 被拒、chat_completions 放行。〔实测：`evidence/isolation_results_20261125_163356.json`〕

## 2. 当前生产 provider

- 配置文件：`model.provider: "tokenhub"`（映射到 tencent-tokenhub，base_url `https://tokenhub.tencentmaas.com/v1`）；`runtime_provider: deepseek`；`default_model: deepseek-flash`；fallback 为 ark 的 deepseek-v4-flash / pro。〔实测：`/opt/data/config.yaml:92-135, 2176-2200`〕
- 当前会话日志：`model=hy4-flash provider=custom`，说明实际路由解析为 custom（显式 base_url 覆盖）。〔日志：`/opt/data/logs/agent.log` 16:28-16:29〕
- Memory provider：启用 `basic_memory` MCP，目录 `/opt/data/plugins` 为空，另有 `byterover` / `retaindb` 插件目录但未启用。〔实测〕

## 3. 是否支持 durable checkpoint

- 全局 grep `pre_compress_checkpoint_api_version` 只命中核心定义与引用，无任何 provider 赋值为 2。〔源码〕
- 结论：**不支持**。本机没有可保存 durable checkpoint 的 provider。
- 注意：v0.23.4 的发布说明提到新增 Neocore memory provider；是否实现 v2 未验证，且本轮不引入新 provider。

## 4. 保存 / 读取 / 恢复完整性

- 无 v2 provider → 无法构造保存、读取、恢复的闭环测试。`未验证`。
- 现有测试只能证明"没有 provider 时安全失败"，不能证明"有 provider 时能正确恢复"。
- 必须补的测试：写入 checkpoint → 强制压缩 → 从 checkpoint 恢复 → 对比消息数与关键内容；重复压缩两次看是否重复写入；并发压缩看锁行为。

## 5. fail-closed 实测

- 用例 B2：无 provider + required=True → 抛 `BLOCKED_MISSING_PREREQUISITE`，未压缩的原文保留待重试。通过。
- 用例 B3：v1 provider 被判不合格，v2 才通过。通过。
- 用例 B4：codex_app_server 模式下 init 拒绝，避免"无法保证边界却允许压缩"。通过。

## 6. 死锁 / 重复写入 / 状态不一致

- 未验证：没有 v2 provider，无法触发 checkpoint 写入路径。
- 可确认的防护：`compression_locks` 表存在（state.db 实测），核心有 `_with_compression_lock` 与 lease 机制。〔源码+实测〕但这只覆盖压缩本身，不覆盖 checkpoint 写入。

## 7. 生产配置补丁结论

**不准备补丁。** 门槛是"只有证明完整可用才准备生产配置补丁"，当前不满足。若将来找到 v2 provider，需先在隔离 HOME 完成第 4、6 节的全部测试，再提 config 补丁，并附回滚到 `false` 的一条命令。

## 8. 缺口

- v2 provider 候选：未调研完成。
- 保存/读取/恢复闭环：未验证。
- 并发/重复写入：未验证。