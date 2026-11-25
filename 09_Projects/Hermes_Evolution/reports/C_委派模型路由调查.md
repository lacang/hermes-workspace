---
audience: 机器
project: Hermes Evolution
task: C
status: 完成（缺插件，未上线）
updated: 2026-11-25 16:45 CST
permalink: vault/09-projects/hermes-evolution/reports/c-委派模型路由调查
---

# 任务 C · Delegate 模型路由调查

结论先行：**路由能力还没有装到本机。** 只有 default backend；model_map / profile_routes 未注册，配置写了会 fail-closed 而不是静默降级。路由矩阵与成本基线已给出，但降质验证未做，不具备上线条件。

## 1. 可用性实测

- `list_backends()` 只返回 `default`（available=true）。〔实测：隔离用例 C1〕
- `backend_status("model_map")` / `("profile_routes")` 均 `registered=false`，原因：`not installed: no enabled plugin provides it`。〔实测：同用例〕
- `/opt/data/plugins` 为空；`hermes plugins list` 只显示 default。〔实测〕
- catalog 中存在 `advanced-delegation` v1.1.1，要求 `>=0.22.5`，提供 `model_map`、`profile_routes` 等 backend。〔源码：`/opt/hermes/plugin-catalog/advanced-delegation.yaml`〕
- 关键安全性质：配置一个未注册的 backend 会报工具错误并停止委派，不回退到别的路由。〔源码：`agent/delegation_registry.py` 文件头注释〕

## 2. 模型路由矩阵（设计草案，尚未生效）

| 任务类型 | 候选模型 | 判定 | 证据 |
|---|---|---|---|
| 主 Agent / 对话主线 | 保持当前 `hy4-flash`（custom）或 `deepseek-flash`，不因本项改动 | 不变 | 实测 config + 日志 |
| 简单子任务（检索、格式整理、统计、状态查询） | `deepseek-flash`（runtime_provider=deepseek） | 低成本候选 | 实测配置 + 推断 |
| 复杂推理 / 架构判断 / 代码审查 | `deepseek-v4-pro-ga-260813`（ark fallback 已有） | 高能力候选 | 实测配置 + 推断 |
| 需要联网/聚合的补充 | ark `deepseek-v4-flash-ga-260731` | 备用 | 实测配置 |

- 约束：主 Agent 保持当前模型；简单任务用低成本；复杂推理保留高能力；不因降本显著降质。
- 降质判定方法（未执行）：同一批 10 个委派样本，分别在 default 与 model_map 下跑，由人工盲评答案质量；低于基线 90% 即回退。

## 3. 测试样本（10 条，未在生产跑）

1. 统计 jobs.json 启用数并给出数字
2. 从 agent.log 抽 10 条 API call 计算平均命中率
3. 读取 config.yaml 列出所有 provider 名
4. 检查某路径是否存在并给出布尔值
5. 将一段中文技术描述压缩成 200 字摘要
6. 解释 checkpoint_required 的 fail-closed 语义
7. 对两段方案做优劣对比并给理由
8. 审查一段 Python 脚本的回滚安全性
9. 把 Markdown 表格转成 CSV
10. 根据日志判断是否发生重复执行

其中 1-4、9 归为简单；5-8 归为复杂；10 归为需上下文推理。

## 4. 成本对照（实测数据，不做单价推断）

| 模型 | 调用次数 | 计费 token | 估算成本 | cache_read | cache_write |
|---|---|---|---|---|---|
| deepseek-flash | 309 | 1,679,690,210 | 22.251660588 美元 | 1,609,081,596 | 0 |
| hy4-flash | 148 | 416,334,676 | 单价 unknown（库中记 0） | 377,889,664 | 0 |

- 位置：`/opt/data/live_billing.db` 表 `snap`/`daily`，`/opt/data/state.db` 表 `session_model_usage`。〔日志+实测〕
- deepseek-flash 的 cache_read 占绝对多数（1.609B / 计费 1.68B），说明省钱主要靠上游自动缓存，不是靠模型切换。
- hy4-flash 在库里 `cost_status=unknown`、`actual_cost_usd=0` → 不能得出"hy4-flash 免费"或"hy4-flash 更贵"的结论。
- 结论：模型路由能省多少，当前**无法定量**；先别把降本写进预期收益。

## 5. 上线前置

1. 隔离 HOME 安装 advanced-delegation 插件。
2. 跑通 10 条样本 + 盲评降质。
3. 确认 fallback 链不与 model_map 冲突。
4. 用户批准后才改生产 config（`delegation.backend: model_map`）并安装插件。
5. 回滚：卸载插件 + backend 回 `default`。

## 6. 缺口

- 插件未安装 → 路由矩阵未实跑。
- 降质对照未做。
- hy4-flash 单价未知 → 成本对照只能给 token 分布。