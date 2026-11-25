---
audience: 机器
project: Hermes Evolution
updated: 2026-11-25 16:40 CST
permalink: vault/09-projects/hermes-evolution/tasks
---

# 任务台账

状态：`完成` / `已验证待批` / `阻塞` / `未开始`。依赖只列硬依赖。

## A · 升级前置检查（目标 v0.23.4）— 状态：已验证待批

- A1 版本/镜像/上游目标核对 — 完成。v0.23.1 → v0.23.4，Docker stable tag。〔实测+文档〕
- A2 官方更新流程梳理 — 完成。Docker 换 tag，CLI 才用 `hermes update`；本机 docker-managed，更新会重启网关。〔文档+源码〕
- A3 quick backup 是否真可用 — 完成。隔离环境创建成功，捕获 config.yaml / cron/jobs.json / manifest.json。生产 `state-snapshots` 目录不存在，不能证明生产曾执行。〔实测〕
- A4 backup_keep=5 实际效果 — 完成。隔离测试 7 份→保留 5 份，删 2。〔实测〕
- A5 数据库兼容性 — 部分。13 个 db 已盘点，目标版本迁移未试跑。〔实测+未验证〕
- A6 Cron 迁移兼容性 — 完成。实测 106 个（启用 23 / 停用 83），报告写 92 已过时；无 priority 字段；任务书"约 20"对应启用数。〔实测〕
- A7 微信网关 / Skills / Provider / Memory / 委派兼容性 — 部分。源码存在性已核对，目标版本逐项未实测。〔源码+未验证〕
- A8 回归测试清单 — 完成（见 A 报告），尚未在生产执行。〔推断〕
- A9 升级与回滚脚本 — 完成草案，默认 dry-run，未执行。〔产物〕
- 验收：不升级生产、有回滚脚本、差异逐条说明 = 通过。
- 依赖：用户批准（P3）。

## B · Checkpoint 门禁调查 — 状态：完成，结论为不可启用

- B1 provider 真实实现（v2 契约、能力探测、fail-closed 路径）— 完成。〔源码〕
- B2 当前生产 provider 判定 — 完成。〔实测〕
- B3 durable checkpoint 支持性 — 完成。全局无任何 provider 声明 v2；本机 memory 插件仅 byterover/retaindb 且未启用。〔源码+实测〕
- B4 保存/读取/恢复完整性 — 阻塞于 B3，无 v2 provider 可测。〔未验证〕
- B5 fail-closed 实测 — 完成。无 provider 抛 `BLOCKED_MISSING_PREREQUISITE`，codex_app_server 模式 init 拒绝。〔实测〕
- B6 死锁/重复写入/状态不一致 — 未验证，无 v2 provider 可测。
- 验收：只有证明完整可用才准备生产补丁。当前不满足 → 不出补丁。

## C · Delegate 模型路由调查 — 状态：完成，结论为缺插件

- C1 路由矩阵 — 完成（见 C 报告）。〔实测配置+推断〕
- C2 测试样本 — 完成（采样任务已列，未在生产跑）。〔产物〕
- C3 成本对照 — 完成。deepseek-flash 计费 22.25 美元 / 1.68B token；hy4-flash 单价未知，不能做金额对比。〔日志+实测〕
- C4 插件可用性 — 完成。advanced-delegation 未安装，model_map / profile_routes 未注册且 fail-closed。〔实测〕
- 验收：主模型不变、简单任务低成本、复杂任务保留高能力、不显著降质。降质验证未做 → 只能上线后置观察。

## D · Prompt Caching 调查 — 状态：完成，结论为上游自动缓存

- D1 Provider 支持 — 完成。上游返回 `cached_tokens`。〔日志+源码〕
- D2 Hermes 是否启用 — 完成。custom 路由策略返回 `(False, False)`，不注入标记。〔实测+源码〕
- D3 请求实际命中 — 完成。当日 923 条 `cache=X/Y`，命中 27%–99%。〔日志〕
- D4 缓存生命周期 — 未验证。Hermes 1h 仅对显式标记路由生效；上游 TTL 未知。
- D5 命中与账单 — 部分。命中来自上游计费字段；全库零 `write=`，未见显式写入计费；上游折扣单价未验证。〔日志+未验证〕
- 验收：不把配置段存在当缓存生效 = 通过。

## 第九项 · 第一版目标架构与隔离测试方案 — 完成，见 `reports/总体架构与隔离测试方案.md`。

## 第十项 · 隔离验证实际执行 — 完成，10/10 通过，结果在 `evidence/isolation_results_20261125_163356.json`。

## 下一轮任务（按优先级）

1. P3-A：用户批准后才可执行镜像升级；先补目标版本逐项兼容性实测。
2. P3-B：找一个真正实现 checkpoint API v2 的 provider，在隔离环境验证保存/读取/恢复，再谈生产补丁。
3. P3-C：隔离安装 advanced-delegation，跑 model_map 路由矩阵与降质对照。
4. P3-D：向 TokenHub 核实自动前缀缓存 TTL 与缓存读取计费口径。
5. 补 R1–R5 分报告或记录其永久缺失（见 BLOCKERS B-01）。