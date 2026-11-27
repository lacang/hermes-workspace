---
audience: 机器
project: Hermes Evolution
task: A
status: 已验证待批（未升级生产）
updated: 2026-11-25 16:45 CST
permalink: vault/09-projects/hermes-evolution/reports/a-升级前置检查
---

# 任务 A · 升级前置检查（目标 v0.23.4）

结论先行：**可以准备，不能升级。** quick backup 与 backup_keep 在隔离环境实测可用；Cron 数字以实测 106 为准；目标版本逐项兼容性尚无实测，缺用户批准。

## 1. 版本 / 镜像 / 上游目标

| 项 | 值 | 证据 |
|---|---|---|
| 当前版本 | v0.23.1（2026.9.24） | 实测：`hermes --version` |
| 当前 commit | `3b421578`，branch main，dirty=false，source=ci | 实测：`/opt/hermes/install-stamp.json` |
| 安装方式 | docker，`updateMechanism=external`，payload=bootstrap | 实测：同上 |
| 上游目标 | v0.23.4，commit `8fc0374`，发布 2026-11-23/24 | 文档：GitHub Release |
| 目标性质 | patch 汇总版本，229 PR / 1122 commit / 1316 文件，完整说明要等 v0.24.0 | 文档：Release 正文 |
| Docker 目标 tag | `nousresearch/hermes-agent:stable`（或 `:latest`） | 文档：Release "Updating" 段 |

注意：本机容器是 2026-11-10 构建的镜像（install-stamp builtAt `2026-11-10T00:28:53Z`），而 v0.23.1 的 displayVersion 与 baseVersion 一致，说明并非落后小版本，而是落后整个 11 月的补丁窗口。

## 2. 官方更新流程与本机差异

- 文档流程：Docker / Cloud 走 `nousresearch/hermes-agent:stable`；CLI 走 `hermes update`；安装器安装的重跑 one-liner。〔文档〕
- 本机差异：`updateMechanism=external` + docker-managed 安装 → `hermes update` 不是正确路径，正确路径是换镜像 tag 并重建容器。
- 实测：在本会话调用 `hermes update --help` 被命令闸门拦截，理由是 "restarts gateway, kills running agents"。这本身就是不能由 cron 执行升级的硬证据。

## 3. quick backup 是否真可用

- 隔离实测：`create_quick_snapshot(label="TEST", hermes_home=<隔离 HOME>, keep=5)` 返回 `20261125-083354-TEST`，快照目录含 `config.yaml`、`cron/jobs.json`、`manifest.json`。〔实测，用例 A1〕
- 源码设计：原子 staging 目录 + manifest + 锁 `_backup_operation_lock`，失败数据库单独记录并抑制清理。〔源码：`/opt/hermes/hermes_cli/backup.py:1251-1470`〕
- 生产状态：`find /opt/data -maxdepth 4 -type d -name state-snapshots` 无输出 → 生产从未生成过 quick 快照，或不在该路径。〔实测〕
- 判定：能力可用（隔离实测），但**生产是否已有备份未被证明**；备份可恢复性另行取证，不能因为"生成了"就说"能恢复"。

## 4. backup_keep=5 实际效果

- 实测：隔离造 7 份快照，调用 `_prune_quick_snapshots(root, keep=5)`，删 2 留 5，保留的是最新的 5 份。〔用例 A2〕
- 源码：`backup.py:2001`，按目录名倒序排序删除 `dirs[keep:]`；默认常量 `_QUICK_DEFAULT_KEEP=20`，生产 config 显式设 `backup_keep: 5`。
- 判定：配置值确实会被用到，保留 5 份。注意快照名含 UTC 时间戳，同秒内多次会加 `-2/-3` 后缀，倒序排序仍按预期工作。

## 5. 数据库兼容性

- 已盘点 13 个 db：`state.db`、`cron/executions.db`、`cron/deliveries.db`、`cron/notepad.db`、`live_billing.db`、`response_store.db`、`shared-state.db`、`runs_idempotency.db`、`projects.db`、`kanban.db`、两个 `basic-memory/memory.db`、`apps/mihomo/cache.db`。〔实测〕
- `state.db` 有 `schema_version` 表、会话/消息/压缩锁/异步委派等表；`session_model_usage` 含 cache_read/write 与成本字段。〔实测：只读 PRAGMA〕
- 目标版本 v0.23.4 的 schema 迁移脚本、兼容性矩阵：`未验证`。本机无目标版本源码，未做迁移试跑。
- 判定：升级前必须在隔离 HOME 复制一份 state.db 用目标版本启动，确认无需人工迁移。

## 6. Cron 迁移兼容性（差异说明）

- 实测：jobs.json 共 **106** 个任务，启用 **23**，停用 **83**；没有 `priority` 字段；schedule 三种形态（kind=cron 23、kind=every 4、kind=once 79）。〔用例 `scripts/inspect_jobs.py`〕
- 报告 R6 写 92 个（启用 26 / 停用 66），取样时间 2026-11-25 01:41；本次取样 16:30，中间约 15 小时。〔文档+实测〕
- 任务书"本机 jobs.json 实测约 20 个"对应的是**启用数 23**，不是总量。三者的差异来源：总量增长主要来自停用任务累积；启用数从 26 降到 23，与记忆中"已停夜间自主推进与每周对标扫描"一致。
- 迁移兼容性：`未验证`。源码中未发现 v0.23.4 对 jobs.json 的迁移逻辑变化说明；本机 no priority 字段，需目标版本实测确认不会补写或拒绝旧格式。
- 本轮严格遵守：未修改 jobs.json，未动正在跑的 cron。

## 7. 微信网关 / Skills / Provider / Memory / 委派兼容性

- 微信网关：weixin 平台代码存在（`gateway/config.py:238` 定义 `WEIXIN`，`gateway/platforms/webhook.py:57` 列入平台白名单）。〔源码〕
- Skills：`skills.index_desc_limit` 是 v0.23.4 新增配置项，属于新增能力，不改动现有 skill 格式。〔文档〕
- Provider：本机 provider 定义在 config.yaml（`deepseek` / `ark` / `tokenhub`，含 `key_cmd`），fallback 走两个 ark 模型。v0.23.4 未点名 provider 破坏性变更。〔实测配置+文档〕
- Memory：本机启用 `basic_memory` MCP；核心有 checkpoint v2 契约但无 provider 实现（见 B 报告）。〔实测+源码〕
- 委派：只有 default backend；advanced-delegation 未安装。〔实测〕
- 总判定：以上五项在目标版本下**均未实测**，只能算"存在性已核对"。发布说明明确 229 PR 的完整清单要等 v0.24.0，不能用"未点名破坏性变更"当作兼容性证明。

## 8. 回归测试清单（升级前逐项跑，当前未执行）

1. `hermes --version` 返回 v0.23.4；`install-stamp.json` commit 与 tag 一致。
2. quick snapshot 在生产外路径实跑一次并校验 manifest 文件数。
3. `state.db` 打开、schema_version 可读、最近 10 个 session 可列出。
4. jobs.json 保持不变（106 / 23 启用），`hermes` 能列出启用任务。
5. 微信网关平台白名单含 weixin，发送通道做回环测试（不复盘真实用户消息）。
6. Skills 目录加载数与升级前一致，`skills.index_desc_limit` 保持默认。
7. Provider 解析：deepseek 主、ark fallback 两个，tokenhub custom 路由可解析。
8. `delegate_task` 默认 backend 可用；model_map 未配置时不应被误启用。
9. Prompt caching 日志继续出现 `cache=`，无新增 `write=` 异常。
10. 回滚演练：切回旧 tag 后 1-9 全绿。

## 9. 升级与回滚脚本草案

位于 `scripts/upgrade_plan.sh` 与 `scripts/rollback_plan.sh`。默认只打印计划，不执行 docker 命令。必须在有用户批准、且 5/6/7 项补齐实测后，由人工在宿主机执行。

## 10. 本项缺口

- v0.23.4 逐项兼容性：未验证。
- 生产 quick 快照是否已存在：未验证。
- 数据库迁移试跑：未验证。
- 回归测试：未执行。