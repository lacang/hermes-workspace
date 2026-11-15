---
project_id: PROJ-2026-001
title: Hermes 工作台建设
status: 进行中
priority: P1
created: 2026-11-15
updated: 2026-11-15
owner: 用户 + Hermes
tags: [hermes, workspace, infrastructure]
repo: /opt/data/workspace（本地 Git，无远程）
---

# PROJ-2026-001 · Hermes 工作台建设

> 一句话目标：把 Hermes 从"能执行任务的聊天机器人"变成"有记忆地基、可追踪、可恢复的个人工作系统"。

## 1. 基本信息

| 项 | 内容 |
|---|---|
| 项目目标 | 建立统一工作区（Markdown + Git）、模板与规范、备份机制，使跨会话工作可续接 |
| 验收标准 | ① 目录与索引可用 ② Git 可 diff 可回滚 ③ 备份可恢复 ④ 文档有统一命名与链接规则 ⑤ 三个示范项目登记在册 |
| 关联仓库 | `/opt/data/workspace`（本地，无 remote） |
| 关联决策 | [[../../04_Decisions/ADR-001-Hermes个人工作台架构.md\|ADR-001]] |
| 关联报告 | `05_Reports/Hermes工作台建设报告.md`、`05_Reports/集成测试记录.md`、`/opt/data/reports/Hermes_自我建设与能力边界审计报告_V1.md` |

## 2. 当前进度

**阶段**：第一阶段（地基）完成，进入观察期。

**一句话现状**：工作区、Git、备份、模板、规范、ADR 全部落地并通过集成测试；GitHub 未接入（无凭据），自动备份未启用（需授权）。

## 3. 已完成事项

- [x] 2026-11-15 环境基线复核（版本 0.23.1、Debian 13、4 核 7.5G、无 sudo / 无 docker.sock / 无 gh）—— 产出：`05_Reports/集成测试记录.md`
- [x] 2026-11-15 建立 13 个顶层目录骨架 —— 产出：`/opt/data/workspace/`
- [x] 2026-11-15 根 README + 项目总索引 —— 产出：`README.md`、`PROJECT_INDEX.md`
- [x] 2026-11-15 四套模板（项目/研究/决策/报告）—— 产出：`07_Templates/`
- [x] 2026-11-15 文件命名与链接规范 —— 产出：`08_System/文件命名与链接规范.md`
- [x] 2026-11-15 Obsidian Vault 结构 + 使用说明（含 5 种同步方案对比）—— 产出：`08_System/Obsidian使用说明.md`
- [x] 2026-11-15 Git 初始化 + 首次提交 `529669e` —— 产出：`.git/`
- [x] 2026-11-15 项目管理规范（编号/状态机/索引维护）—— 产出：`08_System/项目管理规范.md`
- [x] 2026-11-15 Hermes 十步作业流程 + 信息分流规则 —— 产出：`08_System/Hermes工作规范.md`
- [x] 2026-11-15 备份脚本 + 实跑 + 恢复验证（93 文件，68 KB，`diff -r` 完全一致）—— 产出：`08_System/scripts/backup_workspace.sh`
- [x] 2026-11-15 GitHub 能力盘点与接入方案（未接入）—— 产出：`08_System/GitHub接入准备.md`
- [x] 2026-11-15 ADR-001 架构决策 —— 产出：`04_Decisions/ADR-001-Hermes个人工作台架构.md`

## 4. 待办事项

- [ ] 修正 `hermes-runtime-diagnostics` Skill 中关于 400 根因的错误结论（现写"会话模型钉住"，实测为 `model.default` 与 `model.provider` 配置矛盾）—— 依赖：无 ／ 预估：30 分钟
- [ ] 给 `hermes_self_snapshot.sh` 的 `EFFECTIVE CONFIG` 段加 `| mask`（当前未脱敏，潜伏泄露风险）—— 预估：5 分钟
- [ ] 给 `audit-report-evidence-discipline` 补 3 条禁令（配置存在≠生效 / 直连≠Hermes 调用 / 落盘≠Skill 已加载）—— 预估：15 分钟
- [ ] 更新 `memories/USER.md`（仍写着"保留 Qwen2.5-72B"，实际为 `deepseek-flash`）—— 预估：5 分钟
- [ ] 每日自动备份（需创建 cron 任务，属 L3，待授权）—— 预估：20 分钟
- [ ] GitHub 私有仓库接入（需 PAT，属 L4，待授权）—— 预估：1 小时

## 5. 阻塞问题

| 问题 | 阻塞原因 | 解除条件 |
|---|---|---|
| 自动备份 | 创建 cron 属 L3 操作，本轮授权未覆盖 | 用户明确批准建 cron 任务 |
| GitHub 接入 | 无 `GITHUB_TOKEN`、无 `gh` CLI、未授权外传 | 用户生成 fine-grained PAT 并批准推送 |
| 异地备份 | 只有一块磁盘，无第二存储 | 用户提供外挂盘或其他目标 |

## 6. 关键决策记录

- [[../../04_Decisions/ADR-001-Hermes个人工作台架构.md|ADR-001 Hermes 个人工作台架构]] —— 选 Markdown + Git，不引数据库、不连 GitHub、不装同步服务

## 7. 风险

| 风险 | 影响 | 缓解措施 |
|---|---|---|
| 工作区变成"又一个没人看的目录" | 建设白做 | `08_System/Hermes工作规范.md` 规定每次会话必须更新索引；每月复审 |
| 备份与源同盘 | 磁盘故障时同时丢失 | 已知限制，待接异地存储 |
| 索引与实际目录漂移 | 找不到项目 | 规范要求"新增项目必须加索引行"，集成测试已验证流程 |
| 文档过度膨胀 | 检索变慢、维护成本升 | 单文件 >500 行拆分；`99_Archive/` 定期归档 |

## 8. 下一步行动

1. 等用户审阅本工作台，确认结构是否需要调整
2. 批准后修正两个 Skill 的错误与安全项（预计 50 分钟）
3. 批准后创建每日备份 cron（预计 20 分钟）

---

## 变更记录

| 日期 | 变更 | 操作者 |
|---|---|---|
| 2026-11-15 | 建立项目，完成第一阶段建设 | Hermes |
