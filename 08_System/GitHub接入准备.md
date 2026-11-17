---
audience: 机器
permalink: vault/08-system/git-hub-接入准备
---

# GitHub 接入准备

> **当前状态：已接入（2026-11-15 16:50 完成）。** 私有仓库 `lacang/hermes-workspace` 已建，首次推送成功（43 文件），匿名访问返回 404 验证为私有。
> 认证方式：GitHub OAuth **device flow**（等同 `gh auth login`），token 存在 `/opt/data/.github_token`（600），git 凭据在 `/opt/data/.git-credentials`（600）。二者都在工作区之外，永不进 Git。

---

## 一、能力盘点（实测，2026-11-15）

| 检查项 | 结果 | 证据 |
|---|---|---|
| `gh` CLI 是否存在 | ❌ 不存在 | 二进制 15 MB，从 GitHub release CDN 下载仅 ~14 KB/s，4 轮续传停在 35.9%，已放弃 |
| `GITHUB_TOKEN` 环境变量 | ❌ 未设置 | `hermes status --full` 显示 `GitHub ✗` |
| GitHub MCP 是否已连接 | ❌ 未连接 | `mcp_connectors` 无 github 条目 |
| **OAuth device flow** | ✅ **可用** | 拿到 `read:user,repo` 范围的 token，长度 40 |
| **容器能否连 api.github.com** | ✅ 通 | `HTTP 200，0.43s`（release CDN 慢，但 API 快） |
| **能否推送到私有仓库** | ✅ 通 | `* [new branch] main -> main` |
| 账号 | `lacang` | `GET /user` 确认，19 个公开仓库、0 个私有（接入前） |
| 现有仓库 | 本地仓库已配 remote | `origin https://github.com/lacang/hermes-workspace.git` |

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

## 八、实际接入记录（2026-11-15，已完成）

### 8.1 走通的路径

gh CLI 装不上（CDN 限速），改用 **OAuth device flow 直接用 API 完成**：

```
1. POST https://github.com/login/device/code  (client_id = GitHub CLI 的公开 id, scope=repo read:user)
   → 得到 user_code（如 7026-3DEF）+ verification_uri
2. 用户浏览器打开 https://github.com/login/device，输入 code，点 Authorize
3. 轮询 POST https://github.com/login/oauth/access_token 直到返回 access_token
4. token 写入 /opt/data/.github_token（600）
5. POST https://api.github.com/user/repos 建私有仓库
6. git credential.helper = store --file=/opt/data/.git-credentials
7. git push -u origin main
```

### 8.2 踩到的坑

| 坑 | 现象 | 解决 |
|---|---|---|
| **微信内置浏览器** | 点链接后 `authorization_pending` 持续 100 秒不变 | 必须用**系统浏览器**（Safari/Chrome）打开，微信 webview 里 GitHub OAuth 走不通 |
| gh 二进制下载 | 15 MB 下到 1.7 MB 就超时，4 轮续传止步 35.9% | 放弃 gh，改用纯 API |
| `$HOME` ≠ `HERMES_HOME` | 往 `$HOME` 写东西容器外看不到 | 凭据一律放 `/opt/data/`（挂载点根） |
| 宿主机有授权 ≠ 容器有授权 | 宿主机 `~/.config/gh` 不在挂载范围 | 容器内需单独授权 |

### 8.3 凭据落位（关键）

| 文件 | 内容 | 权限 | 是否进 Git |
|---|---|---|---|
| `/opt/data/.github_token` | OAuth token（40 字符） | 600 | ❌ 工作区之外 |
| `/opt/data/.git-credentials` | 同上的 git 形式 | 600 | ❌ 工作区之外 |

**两者都不在工作区目录内**，所以 `.gitignore` 管不到也无所谓——它们根本不在仓库的扫描范围。

### 8.4 接入后的实测结果

```
仓库      : lacang/hermes-workspace
visibility: private   ✅
文件数    : 43
敏感文件  : 无（.env/.db/.log/.key 一个没有）
匿名访问  : HTTP 404  ✅（私有生效）
```

---

## 九、日常用法

```bash
cd /opt/data/workspace

# 改完东西
git add -A && git commit -m "更新项目状态"
git push                    # 凭据已配好，不用再输密码

# 看远端状态
git log --oneline origin/main -3
```

**每日自动**：03:30 的备份 cron 会先本地归档，再 `git commit + push`（见 `备份与恢复说明.md`）。

---

## 十、尚未解决的问题

1. **token 是 `repo` 全范围**（OAuth 的粒度限制）。如果以后要更小权限，换成 fine-grained PAT（单仓库 + `Contents: RW`）。
2. **token 无自动轮换**。OAuth token 不过期，但泄露后需要手动吊销：GitHub → Settings → Applications → Authorized OAuth Apps → GitHub CLI → Revoke。
3. **`lacang/qintianjian` 是公开仓库**（PROJ-2026-002 相关）。如果那里面将来有敏感内容，需要转私有。
4. **未接 GitHub Issues/Projects**。当前只用仓库做备份与版本历史，任务跟踪仍在 `PROJECT_INDEX.md`。等真有跨会话待办堆积再考虑。