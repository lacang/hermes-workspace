# GitHub 接入准备

> **当前状态：完全没有接入。** 本文是能力盘点 + 方案设计 + 接入步骤，不含任何已执行动作。
> 按本次任务边界：**不创建仓库、不上传任何内容、不索取凭据**。

---

## 一、能力盘点（全部实测）

| 检查项 | 结果 | 证据 |
|---|---|---|
| `gh` CLI 是否存在 | ❌ 不存在 | `command -v gh` → 无输出 |
| `GITHUB_TOKEN` 环境变量 | ❌ 未设置 | `hermes status --full` 显示 `GitHub ✗ (not set)` |
| GitHub MCP 是否已连接 | ❌ 未连接 | `mcp_servers` 整段在配置中被注释 |
| git 是否可用 | ✅ 可用 | `git version 2.47.3` |
| 能否访问 api.github.com | ⚠️ 未测试 | 未发起任何外部请求（避免无谓外联） |
| 现有仓库 | 本地裸仓库一个，**无 remote** | `git remote -v` 为空 |

**结论：今天无法执行任何 GitHub 操作。** 这不是故障，是没有凭据，属预期状态。

---

## 二、本地仓库与远程的关系设计

### 2.1 定位

| 角色 | 承担什么 |
|---|---|
| 本地仓库（已有） | 唯一真相源（source of truth）。所有提交先落本地 |
| GitHub 私有仓库 | **异地备份 + 跨设备同步通道**，不承担"协作"职责 |

**关键决策**：GitHub 不是主库，是镜像。本地永远可独立工作，断网不影响任何事。

### 2.2 推送粒度

| 内容 | 推送吗 | 说明 |
|---|---|---|
| `02_Knowledge/` | ✅ | 知识是最值得备份的 |
| `04_Decisions/` | ✅ | 决策历史必须留 |
| `05_Reports/` | ✅ | 但先过一遍脱敏 |
| `01_Projects/` | ✅ | 项目文档 |
| `08_System/` | ✅ | 规范与脚本（脚本里不能有硬编码凭据） |
| `.env` / `*.db` / `logs/` | ❌ | 已被 `.gitignore` 挡住 |
| 大附件（>5MB） | ⚠️ 视情况 | 考虑 Git LFS 或干脆不入库 |

### 2.3 仓库清单规划

建议**一个私有仓库装整个工作台**，不要按项目拆。

理由：单人使用，拆成多仓库后跨项目链接（`[[../04_Decisions/...]]`）会全部失效，维护成本远大于收益。

仓库命名建议：`hermes-workspace`（私有）。

---

## 三、接入步骤（未来执行，需用户授权）

### 3.1 最小权限方案（推荐）

1. 用户在 GitHub 网页上创建**私有**仓库 `hermes-workspace`（空仓库，不要初始化 README）
2. 生成 **fine-grained PAT**：
   - 仅授权该**单个仓库**
   - 权限只要 `Contents: Read and write`
   - 有效期设 90 天（到期强制复审）
3. 凭据**只放环境变量或 git credential helper**，不写进任何文件：
   ```bash
   # 推荐：用 credential helper 存，不落明文
   git config --local credential.helper store   # 会写到 ~/.git-credentials，注意权限 600
   ```
   更稳的做法是用 `gh auth login` 走 OAuth（需先装 gh）。
4. 添加 remote：
   ```bash
   cd /opt/data/workspace
   git remote add origin https://github.com/<user>/hermes-workspace.git
   git branch -M main
   git push -u origin main
   ```
5. 首次推送后**立刻验证**：
   - 仓库可见性确实是 Private
   - 网页上看不到 `.env`、`*.db`、`logs/`

### 3.2 另一条路：安装 `gh` CLI

```bash
# 无 sudo，只能用用户级安装（下载二进制到 ~/.local/bin）
# 未执行，仅记录方案
curl -sL https://github.com/cli/cli/releases/latest/download/gh_*_linux_amd64.tar.gz | tar xz -C /tmp
cp /tmp/gh_*/bin/gh ~/.local/bin/
```

**风险提示**：`curl | tar` 属于"来源可验证但未校验哈希"的安装方式。更稳的是先下载、核对 SHA256、再解压。**当前不建议为这点便利引入外部二进制。**

---

## 四、项目管理方案（GitHub 侧）

### 4.1 Issue 命名规范

```
[PROJ-2026-001] 建立工作台备份机制
[PROJ-2026-002] 钦天监数据源梳理
```

- 前缀**必须是项目编号**，这样 GitHub 搜索结果天然按项目聚簇。
- 中文描述，不用 `feat:` / `fix:` 这类英文前缀 —— 单人项目不需要 Conventional Commits 的机器解析价值。
- 类型标签（Labels）承担分类职责：`bug` / `task` / `decision` / `blocked`。

### 4.2 什么时候开 Issue

**只在"这件事需要跨会话跟踪"时才开。** 当次能做完的，直接做，不建 Issue。

理由：Issue 的价值是"防止遗忘"，不是"记录工作量"。单人使用时，低价值 Issue 会迅速变成噪音。

### 4.3 Projects（看板）用不用

**建议暂不用。** 理由：
- 单人项目，状态字段在 `PROJECT.md` 里已经维护；
- 同一状态存在两处（Markdown + 看板）必然漂移；
- 等真的有 5 个以上并行项目再考虑。

---

## 五、GitHub 与 Obsidian 的关联规则

| 信息 | 存哪 | 为什么 |
|---|---|---|
| 项目目标、进度、待办 | Obsidian `PROJECT.md` | 人类可读，随知识库版本化 |
| 代码、脚本、配置模板 | GitHub 仓库 | 需要 diff、需要可执行 |
| 跨会话待跟踪事项 | GitHub Issue（未来） | 有状态、有提醒 |
| 决策理由 | Obsidian `04_Decisions/ADR-*.md` | 决策要长期可查，不是任务 |
| Issue ↔ 项目 | Issue 标题带 `[PROJ-YYYY-NNN]` | 唯一可靠的关联方式 |

**不要做的事**：把项目进度同时写进 GitHub Projects 和 `PROJECT.md`。两处更新必然有一处落后,然后没人知道哪个是真的。

---

## 六、远程同步的安全方案

| 风险 | 措施 |
|---|---|
| PAT 泄露 | fine-grained + 单仓库 + 90 天有效期；只走 credential helper，不进 `.gitignore` 白名单外 |
| 误推敏感文件 | 推送前跑 `git diff --cached \| grep -iE 'sk-\|token\|password'` |
| 仓库被误建为公开 | 创建后第一件事：确认 Private 徽章；再检查 `https://github.com/<user>/<repo>` 未登录能否访问 |
| 历史里混入密钥 | 一旦发生，必须用 `git filter-repo` 重写历史 + **立刻吊销该密钥**（重写历史不等于密钥安全） |
| 强推覆盖 | 单人仓库不 `push --force`；需要时先 `git branch backup-$(date +%F)` |

---

## 七、尚未解决的问题

1. **容器内是否可直连 github.com**：未测试（未发起请求）。若网络受限，需要代理配置，属生产网络变更，需单独授权。
2. **PAT 存哪里**：`.env` 是 Hermes 的配置载体（已被 `.gitignore` 挡住），但把 GitHub PAT 塞进 Hermes 的 `.env` 会让凭据暴露面变大。更稳妥是用独立的 `~/.git-credentials`（`chmod 600`）。**未定，需用户选择。**
3. **是否需要 Git LFS**：取决于未来是否要放图片/PDF。当前无大文件，暂不需要。
4. **gh CLI 装还是用 REST**：REST 零安装（Python `requests` 可用），gh 更顺手但要引外部二进制。倾向 REST。

---

## 八、今天实际完成的部分

- ✅ 能力盘点（全部实测）
- ✅ 本地/远程角色设计
- ✅ Issue 命名规范
- ✅ 与 Obsidian 的职责边界
- ✅ 安全方案
- ❌ 未创建仓库
- ❌ 未配置 remote
- ❌ 未上传任何内容
- ❌ 未获取任何凭据
