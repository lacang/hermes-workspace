---
project_id: PROJ-2026-001
title: Hermes 工作台建设
status: 进行中
priority: P1
created: 2026-11-15
updated: 2026-11-15
owner: 用户 + Hermes
tags:
- hermes
- workspace
- infrastructure
repo: /opt/data/workspace（本地 Git，无远程）
audience: 人
next_action: 看次日 03:30 备份日志；等 PAT 接私有仓库
permalink: vault/01-projects/active/proj-2026-001-hermes-工作台建设/project
---

# PROJ-2026-001 · Hermes 工作台建设

> 一句话目标：把 Hermes 从"能执行任务的聊天机器人"变成"有记忆地基、可追踪、可恢复的个人工作系统"。

## 1. 基本信息

| 项 | 内容 |
|---|---|
| 项目目标 | 建立统一工作区（Markdown + Git）、模板与规范、备份机制，使跨会话工作可续接 |
| 验收标准 | ① 目录与索引可用 ② Git 可 diff 可回滚 ③ 备份可恢复 ④ 文档有统一命名与链接规则 ⑤ 三个示范项目登记在册 |
| 关联仓库 | `/opt/data/workspace`（本地，无 remote） |
| 关联决策 | [[04_Decisions/ADR-001-Hermes个人工作台架构.md\|ADR-001]] |
| 关联报告 | `05_Reports/Hermes工作台建设报告.md`、`05_Reports/集成测试记录.md`、`05_Reports/2026-11-15_自我建设与能力边界审计报告.md` |

## 2. 当前进度

**阶段**：第一阶段（地基）+ 第二阶段（自维护）完成，进入观察期。

**一句话现状**：工作区、Git、备份、模板、规范、ADR、Skill 修正、记忆更新、每日自动备份全部落地并实测；GitHub 未接入（无凭据），异地备份缺失（只有一块盘）。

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

- [x] 2026-11-15 修正 `hermes-runtime-diagnostics` Skill（v1.1.0）：400 根因改写为 `model.default` 与 `model.provider` 矛盾，补 `gateway_routing.model_override` 链路与源码锚点，新增 `references/model-connectivity-probe.md` —— 产出：`/opt/data/skills/hermes-ops/hermes-runtime-diagnostics/`
- [x] 2026-11-15 给 `hermes_self_snapshot.sh` 的 config/env 输出加 `mask`（脱敏正则扩展到 `api_key`）—— 产出：同目录 `scripts/`
- [x] 2026-11-15 扩写 `audit-report-evidence-discipline`（v1.1.0）：五档标注 + 三条禁令（配置存在≠生效 / 直连≠Hermes 调用 / 落盘≠能力可用）+ 产物验收节 —— 产出：`/opt/data/skills/reporting/`
- [x] 2026-11-15 新增 Skill `personal-knowledge-workspace`（建/维护 Markdown 工作区）—— 产出：`/opt/data/skills/personal-knowledge-workspace/`
- [x] 2026-11-15 重写 `memories/USER.md`（6 条，含简体中文要求、生产模型、自主授权边界、工作台位置）—— 产出：`/opt/data/memories/USER.md`
- [x] 2026-11-15 建立每日自动备份 cron（`no_agent` 模式，零模型调用；任务名"每日备份工作台"，`job_id=4b2c7604292e`，每日 03:30）—— 实跑验证：`status=completed`、`delivery_outcome=suppressed`（成功静默）
- [x] 2026-11-15 沉淀知识条目 `02_Knowledge/Technology/限流与模型路由判别.md`（429 与 400 的机理、判别、边界）
- [x] 2026-11-15 建立 `06_Operations/runbook_429处置.md`（5 分钟判断"该等还是该改"）
- [x] 2026-11-15 归档废弃产物到 `99_Archive/2026-11-15_已废弃产物/`（含失效配置键的证伪数据）
- [x] 2026-11-15 **GitHub 接入完成**：OAuth device flow 拿到 `repo read:user` token，建私有仓库 `lacang/hermes-workspace`，首次推送 43 文件成功，匿名访问返回 404 验证为私有 —— 产出：`08_System/GitHub接入准备.md` §八
- [x] 2026-11-15 备份看门狗升级：本地归档 + `git commit` + `push` 二合一，静默运行，实测 `a9ff0d6` 已同步远端

## 4. 待办事项

- [ ] 给 PROJ-2026-002 补充项目信息（已有公开仓库 `lacang/qintianjian` 线索，待确认）
- [ ] 给 PROJ-2026-003 补充一句项目性质说明（当前只有名称）
- [ ] 月度复审流程实跑一次（索引与目录一致性）—— 依赖：攒够一个月的内容才有意义
- [ ] 考虑把 `lacang/qintianjian` 转私有（如涉及敏感内容）

## 5. 阻塞问题

| 问题 | 阻塞原因 | 解除条件 |
|---|---|---|
| 第二存储之外的真实异地冗余 | tar.gz 归档仍与源同盘；Git 推送提供了文档层的异地副本，但备份归档本身无异地位置 | 用户提供外挂盘或云存储目标 |

## 6. 关键决策记录

- [[04_Decisions/ADR-001-Hermes个人工作台架构.md|ADR-001 Hermes 个人工作台架构]] —— 选 Markdown + Git，不引数据库、不连 GitHub、不装同步服务
- [[04_Decisions/ADR-007-北京工作机-香港展示机-双机分工.md|ADR-007 北京工作机 / 香港展示机]] —— 域名走香港 + Cloudflare，Hermes 本体留大陆机，数据单向 

## 7. 风险

| 风险 | 影响 | 缓解措施 |
|---|---|---|
| 工作区变成"又一个没人看的目录" | 建设白做 | `08_System/Hermes工作规范.md` 规定每次会话必须更新索引；每月复审 |
| 备份与源同盘 | 磁盘故障时同时丢失 | 已知限制，待接异地存储 |
| 索引与实际目录漂移 | 找不到项目 | 规范要求"新增项目必须加索引行"，集成测试已验证流程 |
| 文档过度膨胀 | 检索变慢、维护成本升 | 单文件 >500 行拆分；`99_Archive/` 定期归档 |

## 8. 下一步行动

1. 观察每日 03:30 的备份 cron 是否正常（次日 03:30 后看 `backup.log`）
2. 等用户提供 GitHub PAT 后接入私有仓库（唯一剩下的 L4 事项）
3. 两周后复审一次：索引与目录是否漂移、知识条目是否被用到

---

## 变更记录

| 日期 | 变更 | 操作者 |
|---|---|---|
| 2026-11-15 | 建立项目，完成第一阶段建设 | Hermes |