---
audience: 机器
project: Hermes Evolution
updated: 2026-11-25 16:45 CST
permalink: vault/09-projects/hermes-evolution/evidence
---

# 证据台账

档位：`实测` > `源码` > `日志` > `文档` > `推断` > `未验证`。每条给出位置，便于复核。

## E-01 版本与目标

- 当前 v0.23.1 / commit `3b421578` / docker / `updateMechanism=external`。`实测`。位置：`hermes --version`、`/opt/hermes/install-stamp.json`。
- 上游 v0.23.4 / commit `8fc0374` / 2026-11-23 发布 / Docker 用 `nousresearch/hermes-agent:stable`。`文档`。位置：https://github.com/NousResearch/hermes-agent/releases/tag/v0.23.4 。
- `hermes update` 在 cron 内被闸门拦截，提示会重启网关、杀在跑的 agent。`实测`。位置：本轮工具返回 `BLOCKED: Command flagged as dangerous (hermes update (restarts gateway, kills running agents))`。

## E-02 备份

- `create_quick_snapshot` 在隔离 HOME 成功，产出 `config.yaml`、`cron/jobs.json`、`manifest.json`。`实测`。位置：`evidence/isolation_results_20261125_163356.json` 用例 A1。
- `backup_keep=5`：造 7 份快照，删 2，留 5。`实测`。位置：同文件用例 A2；源码 `/opt/hermes/hermes_cli/backup.py:2001 _prune_quick_snapshots`。
- 生产 `/opt/data` 下未找到 `state-snapshots` 目录。`实测`。位置：`find /opt/data -maxdepth 4 -type d -name state-snapshots`，输出为空。
- 备份脚本存在不等于可恢复；恢复路径需单独取证。`源码`。位置：`/opt/hermes/hermes_cli/backup.py` 的 `backup_restore` 导入与 `_snapshot_recovery_hint()`（提示只有 CLI 内 `/snapshot restore`）。

## E-03 Cron

- jobs.json 顶层 dict，键 `jobs` + `updated_at`；共 106，启用 23，停用 83；无 `priority` 字段。`实测`。位置：`scripts/inspect_jobs.py` 输出。
- 报告记 92 个（启用 26 / 停用 66），生成时间 2026-11-25 01:41。`文档`。位置：`03_Research/Hermes架构审计/Hermes_下一代Agent架构审计与迁移决策报告.md` §4.5。
- 差异解释：两次取样相隔约 15 小时，停用项持续增长；任务书"约 20"对应启用数 23。`推断`。

## E-04 Checkpoint

- `checkpoint_required=false` 在生产 config.yaml。`实测`。位置：`/opt/data/config.yaml:408`。
- API 版本常量为 2，基类默认 1。`源码`。位置：`/opt/hermes/agent/memory_provider.py:37`、`:106`。
- `supports_pre_compress_checkpoint()` 仅当 provider 声明版本 ≥2 返回 true。`源码`。位置：`/opt/hermes/agent/memory_manager.py:714`。
- 全局无任何 provider 声明版本 2（grep 仅命中核心常量与引用，无实现）。`源码`。位置：`grep -rn "pre_compress_checkpoint_api_version" /opt/hermes /opt/data/plugins --include=*.py`。
- 无 provider 时压缩抛 `BLOCKED_MISSING_PREREQUISITE... no active provider implements checkpoint API v2`。`实测`。位置：隔离用例 B2。
- v1 provider 不算合格、v2 算。`实测`。位置：隔离用例 B3（none=false, legacy_only=false, v2=true）。
- codex_app_server 模式在 init 直接拒绝。`实测+源码`。位置：隔离用例 B4；`/opt/hermes/agent/conversation_compression_checkpoint.py:97`。
- 保存/读取/恢复完整性、死锁/重复写入：无 v2 provider 可测。`未验证`。

## E-05 Delegation

- 本机 delegation 后端只有 `default`；`model_map`/`profile_routes` 未注册，报 "not installed: no enabled plugin provides it"。`实测`。位置：隔离用例 C1；`hermes plugins list` 仅显示 `default`。
- `/opt/data/plugins` 为空。`实测`。位置：`ls -la /opt/data/plugins/`。
- 目录中存在插件 catalog 条目 advanced-delegation v1.1.1，requires `>=0.22.5`。`源码`。位置：`/opt/hermes/plugin-catalog/advanced-delegation.yaml`。
- 成本：deepseek-flash 309 次、计费 22.251660588 美元、cache_read 1,609,081,596 token、cache_write 0；hy4-flash 148 次、单价 unknown、cost 0。位置：`/opt/data/live_billing.db` 表 `snap`/`daily`，`/opt/data/state.db` 表 `session_model_usage`。`日志/实测`。
- 降质对照未做。`未验证`。

## E-06 Prompt Caching

- 日志 `API call #N ... cache=37888/41301 (92%)` 等；当日这类行 923 条，命中率 27%–99%。`日志`。位置：`/opt/data/logs/agent.log`，采样 16:28:28–16:29:37。
- `cache=` 数值来自 `canonical_usage.cache_read_tokens`，即上游返回的 `prompt_tokens_details.cached_tokens`；源码注释明确"not only when we inject cache_control markers"。`源码`。位置：`/opt/hermes/agent/turn_usage.py:198-213`、`:292-296`。
- custom / tokenhub 路由 `anthropic_prompt_cache_policy` 返回 `(False, False)`，不注入标记；原生 Anthropic 返回 `(True, True)`。`实测`。位置：隔离用例 D1、D2；源码 `/opt/hermes/agent/agent_runtime_helpers.py:1741-1860`。
- `effective_cache_ttl("1h", custom)` → `1h`，qwen → `5m`。`实测`。位置：隔离用例 D3；源码 `/opt/hermes/agent/prompt_caching.py:164`。
- 全库当日 `write=` 出现次数 0。`日志`。位置：`grep -c "API call.*write=" /opt/data/logs/agent.log`。
- TokenHub 缓存 TTL 与缓存读取计费口径未知。`未验证`。

## E-07 其他

- 13 个 db 文件已盘点（state.db、cron/executions.db、live_billing.db 等）。`实测`。位置：`find /opt/data -maxdepth 3 -type f -name '*.db'`。
- 微信网关 weixin 平台代码存在。`源码`。位置：`/opt/hermes/gateway/config.py:238`、`gateway/platforms/webhook.py:57`。
- R1–R5 分报告不存在于审计目录，目录只有 R6 汇总报告。`实测`。位置：`ls -la /opt/data/workspace/03_Research/Hermes架构审计/`。