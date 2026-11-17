---
title: Hermes 工作台建设报告
date: 2026-11-15
type: report
project: PROJ-2026-001
author: Hermes
audience: 机器
permalink: vault/05-reports/hermes-工作台建设报告
---

# Hermes 工作台建设报告

- 完成时间：2026-11-15 16:20（UTC+08:00）
- 执行方式：自主建设，未逐项请示
- 工作区：`/opt/data/workspace`
- 版本库：本地 Git，3 次提交，34 个跟踪文件
- 交付副本：~~`/opt/data/reports/2026-11-15_Hermes工作台建设报告.md`~~（2026-11-16 按 A7 清理重复副本，已删除；备份 `/opt/data/backups/deleted_copies_2026-11-16.tar.gz`）

---

## 1. 结论

工作台建成并经过 14 项集成测试，**全部通过**。

三条核心链路已可用：**内容落盘 → 版本回滚 → 整块备份与恢复**。
GitHub 未接入（无凭据），自动备份未启用（需授权），这两项是明确的未完成项，不是遗漏。

**这个工作台现在的实际价值**：下次会话遇到同类问题，不用从零查——结论在 `02_Knowledge/`，决策在 `04_Decisions/`，项目进度在 `PROJECT_INDEX.md`。

---

## 2. 交付清单（14 项逐条核对）

| # | 要求 | 状态 | 实际路径 |
|---|---|---|---|
| 1 | 工作区完整目录 | ✅ | `/opt/data/workspace/`（11 个顶层目录，23 个目录） |
| 2 | README | ✅ | `README.md` |
| 3 | PROJECT_INDEX | ✅ | `PROJECT_INDEX.md` |
| 4 | 三个示范项目 | ✅ | `01_Projects/Active/PROJ-2026-00{1,2,3}-*/PROJECT.md` |
| 5 | Obsidian 使用说明 | ✅ | `08_System/Obsidian使用说明.md` |
| 6 | Git 版本管理说明 | ✅ | `08_System/Git版本管理说明.md` |
| 7 | GitHub 接入准备 | ✅ | `08_System/GitHub接入准备.md` |
| 8 | 项目管理规范 | ✅ | `08_System/项目管理规范.md` |
| 9 | 备份脚本 | ✅ | `08_System/scripts/backup_workspace.sh` |
| 10 | 备份与恢复说明 | ✅ | `08_System/备份与恢复说明.md` |
| 11 | Hermes 工作规范 | ✅ | `08_System/Hermes工作规范.md` |
| 12 | ADR-001 | ✅ | `04_Decisions/ADR-001-Hermes个人工作台架构.md` |
| 13 | 集成测试记录 | ✅ | `05_Reports/集成测试记录.md` |
| 14 | 最终建设报告 | ✅ | 本文件 |

额外交付（要求中隐含但未单列）：
- `08_System/文件命名与链接规范.md`
- `07_Templates/` 四套模板 + 说明
- `02_Knowledge/` 五个分类子目录的说明页
- 实测备份归档：`/opt/data/backups/workspace/workspace-20261115-161704.tar.gz`（112 KB）

---

## 3. 分类说明（按要求的五档）

### 3.1 已完成且测试通过

| 项目 | 测试证据 |
|---|---|
| 目录骨架（11 顶层 / 23 总目录） | `find . -type d` 实际输出 |
| 根 README + 项目索引 | 文件存在，索引表格与目录一一对应 |
| 四套模板 | 集成测试中用项目模板建了测试项目，可用 |
| 命名与链接规范 | 规范文档已写；双链语法在测试文件中使用过 |
| Git 初始化与提交 | 3 次提交：`529669e` / `3d70507` / `de79a86` |
| Git diff | 实测输出见测试记录 §2.1 |
| Git 历史恢复 | `git checkout HEAD --` 实测还原成功（§2.3） |
| 备份脚本 | 两轮实跑（93 文件 / 125 文件），退出码 0 |
| 备份完整性校验 | `tar -tzf` + 条目数比对 + `sha256sum -c` → `OK` |
| 备份恢复 | 两轮 `diff -r --brief` → 完全一致，含 `.git` 历史 |
| 敏感信息过滤 | `git ls-files` 无 `.env/.db/.log`；`git grep` 无凭据串 |
| 项目管理规范 | 规范已写，索引流程在测试中走通（建项目→加索引→改状态→提交） |

### 3.2 已完成但未测试

| 项目 | 为什么没测 |
|---|---|
| Obsidian Vault 的客户端呈现效果 | 服务器无 GUI，无客户端；**文本结构与语法已验证，渲染未验证** |
| 双链在 Obsidian 内的解析与图谱 | 需要客户端 |
| 命名规范的实际长期可维护性 | 需要时间检验，不是当次能测的 |
| `99_Archive/` 归档流程 | 没有真实待归档内容，流程正确性未实证 |
| 每月复审流程 | 同上 |

### 3.3 已准备但尚未接入

| 项目 | 已完成部分 | 缺什么 |
|---|---|---|
| GitHub 远程仓库 | 能力盘点、角色设计、Issue 命名规范、安全方案、接入步骤 | `GITHUB_TOKEN`、用户授权、容器外网连通性未验证 |
| 自动备份（cron） | 脚本可用、说明完整 | 创建 cron 任务属 L3，未授权 |
| 异地备份 | 方案已列（外挂盘 / 私有仓库 / 加密外传） | 无第二存储、无授权 |
| 多设备同步 | Obsidian 说明里列了 5 种方案及优缺点 | 需用户选择并配置客户端 |
| 备份加密 | 给了 `age` 示例命令 | 未装工具、未授权外传 |

### 3.4 因权限不足而无法完成

| 项目 | 限制 | 影响 |
|---|---|---|
| 安装系统级软件 | 无 sudo（uid 999） | 只能用户级安装（`pip --user`、二进制放 `~/.local/bin`）；本次未装任何软件 |
| 管理宿主机容器 | 无 `/var/run/docker.sock` | 无法备份/监控其他容器 |
| 修改生产配置 | 本轮明确禁止 | 未动 `config.yaml`、未动模型路由、未重启服务 |
| 修正两个 Skill | 本轮任务范围外（本次只要工作台） | 两个已知缺陷仍在（见 §5） |

### 3.5 建议后续建设

| 优先级 | 事项 | 预估 | 前置 |
|---|---|---|---|
| P1 | 修正 `hermes-runtime-diagnostics` 的 400 根因错误 | 30 min | 用户批准改 Skill |
| P1 | 给 `hermes_self_snapshot.sh` 的 config 段加 `\| mask` | 5 min | 同上 |
| P1 | 更新 `memories/USER.md`（仍写 Qwen，实际 deepseek-flash） | 5 min | 无 |
| P1 | 补 `audit-report-evidence-discipline` 三条禁令 | 15 min | 同上 |
| P2 | 每日自动备份 cron | 20 min | L3 授权 |
| P2 | 把 429 / 400 两次事故写成 `02_Knowledge/Technology/` 知识条目 | 40 min | 无 |
| P3 | GitHub 私有仓库接入 | 1 h | PAT + 授权 |
| P3 | `06_Operations/runbook_429处置.md` | 30 min | 无 |

---

## 4. 关键设计决策（摘要，详见 ADR-001）

| 决策 | 理由 |
|---|---|
| 选 Markdown + Git，不引数据库 | 零新依赖、人类可读、不被软件锁定、Git 天然版本化 |
| 不装在服务器上装 Obsidian | Vault 就是文件夹，服务器只负责写对格式 |
| GitHub 只做镜像，不做主库 | 断网可用，避免"网络依赖型工作台" |
| 不引向量检索 | 126 个文件用 `rg` 毫秒出结果，向量库是纯成本 |
| 备份不打包 `/opt/data` | 里面有 `.env`、`state.db`、`auth.json`，打进去等于给凭据多做副本 |
| 备份和 Git 分工 | Git 管"某文件改错了"，备份管"整块地没了" |

---

## 5. 建设中发现的问题（不在本轮修复范围，但必须记录）

1. **`hermes-runtime-diagnostics` Skill 的 400 根因结论是错的**。
   它写"400 源于会话模型钉住、处置是 `/new`"。实测证据：
   - `gateway_routing` 表 13 条记录的 `model_override` 全为 `null`，**不存在会话钉住**
   - `sessions.model` 至今仍是 Qwen，而请求已成功跑在 `deepseek-flash` 上 → 该列不驱动请求
   - 真正原因是配置备份里 `model.default: "Qwen/..."` 与 `model.provider: "deepseek"` 共存（`config.yaml.pre-fix-20261115-155636`）
   - 源码 `gateway/run.py:2876 _resolve_gateway_model()` 只读 `model.default`，docstring 写 "single source of truth"；顶层 `default_model:` 是**只写不读**的字段

   **这个 Skill 下次被加载会把错误结论当经验复用**，属高风险。

2. **`hermes_self_snapshot.sh` 的 `EFFECTIVE CONFIG` 段未脱敏**，当前配置无内联密钥所以不泄露，但潜伏。

3. **`memories/USER.md` 已过期**：写着"保留 Qwen2.5-72B 模型能力"，实际模型是 `deepseek-flash`。记忆每轮注入，过期内容会持续误导。

4. **`/opt/data/home/config.yaml` 是我早前误写的无效文件**（内容为占位符），没有任何进程读取，**未删除**（未授权删除文件）。

---

## 6. 本次未做的事（明确边界）

| 未做 | 原因 |
|---|---|
| 改 Hermes 生产配置 | 本轮禁止 |
| 改模型路由 / Provider / API Key | 本轮禁止 |
| 重启或重建容器 | 本轮禁止 |
| 装任何软件（含 `gh`、`pyyaml`、`age`） | 未授权安装；且当前功能不依赖它们 |
| 建 cron 任务 | L3 操作，未授权 |
| 创建 GitHub 仓库 / 推送 | 无凭据，且禁止外传 |
| 删除 `/opt/data/home/config.yaml` | 禁止删除文件 |
| 修改两个已存在的 Skill | 本轮范围是建工作台，不是改 Skill |
| 迁移历史报告 | 明确禁止擅自迁移 |

---

## 7. 最终状态核对

```bash
$ cd /opt/data/workspace && git status --short
（工作区干净，无未提交改动）

$ git log --oneline
de79a86 清理集成测试临时文件，更新项目索引
3d70507 建立工作台主体：模板、规范、ADR、三个示范项目
529669e 初始化工作台：目录骨架、四个模板、系统说明

$ git ls-files | wc -l
34

$ ls -lh /opt/data/backups/workspace/
workspace-20261115-161704.tar.gz        109K
workspace-20261115-161704.tar.gz.sha256   99B
backup.log                              148B
```

- 敏感信息进入 Git：**否**（已扫描）
- 生产配置被修改：**否**
- 未授权外传：**否**
- 测试数据残留：**否**

---

## 8. 下次会话怎么用这块地

```
1. cat PROJECT_INDEX.md          ← 看有什么项目
2. cat PROJECT.md（对应项目）     ← 看进度和下一步
3. ls 04_Decisions/ 02_Knowledge/ ← 看已经定过什么、踩过什么坑
4. 干活
5. 写 05_Reports/，更新 PROJECT.md 和索引
6. git commit + bash 08_System/scripts/backup_workspace.sh
```

这六步写在 `08_System/Hermes工作规范.md` 里，是硬要求。

---

*本报告全部数字来自实际命令输出。未测试与未完成项已逐条标注，无虚报。*