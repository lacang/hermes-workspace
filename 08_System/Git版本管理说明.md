---
audience: 机器
permalink: vault/08-system/git-版本管理说明
---

# Git 版本管理说明

> Git 在这里的作用**只有一个**：让内容和项目历史可回滚。
> 不是开发流程，不是协作规范，不需要分支策略、不需要 CI。

- 仓库位置：`/opt/data/workspace`
- 仓库类型：本地仓库（**当前未配置远程**，符合本次任务边界）
- Git 版本：`git version 2.47.3`（系统自带，无需安装）
- 提交身份：仓库级配置 `Hermes Agent <hermes@localhost>`（**未改全局配置**）

---

## 一、为什么用 Git 而不是"多存几个副本"

| 做法 | 问题 |
|---|---|
| `报告_v2.md`、`报告_最终.md` | 版本一多就失控，且永远不知道差在哪 |
| 定时全量压缩 | 占空间、看不出改了什么、恢复粒度是"整天" |
| Git | 每次提交是一个精确快照，能看 diff、能单文件回滚、几乎不占空间 |

---

## 二、日常操作（够用就行）

### 2.1 看当前状态

```bash
cd /opt/data/workspace
git status              # 哪些文件改了/新增了
git log --oneline -10   # 最近十次提交
```

### 2.2 提交一次改动

```bash
git add -A
git commit -m "更新项目状态"
```

### 2.3 看改了什么

```bash
git diff                    # 工作区 vs 上次提交
git diff --cached           # 已 add 但未提交
git show <commit>           # 某次提交的完整内容
git log -p 05_Reports/xxx.md  # 只看某个文件的修改史
```

### 2.4 回滚

```bash
# 情况 A：还没提交，想丢掉修改
git checkout -- 文件路径

# 情况 B：已提交，想恢复某个文件到某次提交的版本
git checkout <commit> -- 文件路径

# 情况 C：想整体退回到某次提交（会丢之后的提交，慎用）
git reset --hard <commit>
```

**回滚前先 `git log` 记下当前 commit hash**，否则退回去就找不回来了。

---

## 三、提交信息规范（中文）

格式：`动作 + 对象`

| 动作用词 | 什么时候 |
|---|---|
| `初始化工作台` | 首次 |
| `建立项目模板` | 加模板 |
| `新增项目 PROJ-2026-00N` | 新项目 |
| `新增研究记录` | 加研究文档 |
| `更新项目状态` | 改 `PROJECT.md` 或索引 |
| `修正知识文档` | 改知识区 |
| `新增报告` | 加报告 |
| `调整备份脚本` | 改脚本 |
| `归档旧文档` | 移到 `99_Archive/` |

**反面例子**：`update`、`修改`、`fix`、`.` —— 三个月后看日志完全不知道发生了什么。

---

## 四、`.gitignore` 保护了什么（已实测生效）

根目录 `.gitignore` 排除：

| 类别 | 模式 |
|---|---|
| 凭据 | `.env*`、`*.key`、`*.pem`、`auth.json`、`*token*`、`*secret*` |
| 数据库 | `*.db`、`*.db-wal`、`*.db-shm`、`*.sqlite*` |
| 日志 | `*.log`、`logs/` |
| 备份产物 | `backups/`、`*.tar.gz`、`*.zip` |
| 临时 | `tmp/`、`*.tmp`、`__pycache__/`、`.venv/` |
| Obsidian 界面状态 | `.obsidian/workspace.json`、`.trash/` |

**为什么必须这么配**：一旦密钥进了 Git 历史，`git rm` 也删不干净——它还在历史里，任何 clone 都能翻出来。所以防线只能建在"提交之前"。

### 提交前自查（每次重要提交跑一遍）

```bash
cd /opt/data/workspace
git diff --cached | grep -inE 'sk-|api[_-]?key|token|password|secret|BEGIN .*PRIVATE KEY' || echo "未发现敏感串"
```

---

## 五、本仓库的约定

1. **不用分支**。单人单机，`main` 一条线足够。需要试错时靠 commit 回滚，不靠 branch 隔离。
2. **不配远程**（本次未授权）。未来接 GitHub 见 `GitHub接入准备.md`。
3. **每次会话结束前提交一次**，保证"未提交的改动"不会堆积成山。
4. **二进制附件谨慎**：图片可以进，但单次不要超过 5 MB；大文件放 `assets/` 并加进 `.gitignore` 白名单外。

---

## 六、可选的自动化

在 `06_Operations/` 里可以加一个每日自动提交的 cron（**未实施**，需要用户授权创建定时任务）：

```bash
cd /opt/data/workspace && git add -A && \
  git diff --cached --quiet || git commit -m "自动快照 $(date +%F)"
```

注意 `git diff --cached --quiet` 在无改动时返回 0，`||` 后面才执行提交 —— 避免每天产生空提交。

---

## 七、已实测验证的能力

| 能力 | 验证结果 |
|---|---|
| 仓库初始化 | ✅ `git init` 成功 |
| 首次提交 | ✅ `529669e 初始化工作台…`，24 个文件 |
| 查看 diff | ✅ 见 `05_Reports/集成测试记录.md` |
| 恢复历史版本 | ✅ 同上 |
| 敏感信息过滤 | ✅ `.gitignore` 生效，未跟踪任何 `.db`/`.log`/`.env` |
| 未改全局配置 | ✅ 仅 `git config --local` |