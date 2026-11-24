---
audience: 机器
permalink: vault/08-system/obsidian-使用说明
---

# Obsidian 使用说明

> 结论先说：**Obsidian 不需要安装在服务器上。** 它只是一个编辑器，Vault 就是一堆 Markdown 文件 + 一个 `.obsidian/` 配置目录。
> 服务器负责**生产**内容，你的电脑/手机负责**阅读和编辑**，中间靠 Git 或同步工具传递。

- 当前 Vault 根目录：`/opt/data/workspace`
- 当前状态：**可直接被 Obsidian 打开**（结构、双链、frontmatter 均已就绪）
- 未做：未安装客户端、未配置同步（按要求不擅自接入第三方同步服务）

---

## 一、为什么服务器上没有 Obsidian 也能用

Obsidian 的能力全在文件格式本身：

| 能力 | 依赖什么 | 服务器上能用吗 |
|---|---|---|
| 双链 `[[文件]]` | 纯文本语法 | ✅ 能写，Obsidian 打开即识别 |
| 反向链接、关系图谱 | Obsidian 客户端运行时解析 | ❌ 需要客户端 |
| 标签 `#tag` / frontmatter | 纯文本 | ✅ 能写 |
| 附件、内嵌 `![[图.png]]` | 相对路径文件 | ✅ 能放 |
| 搜索 | 文件系统 | ✅ 用 `rg` 替代，更快 |
| 插件（Dataview 等） | 客户端 | ✅ 插件文件已写进 `.obsidian/plugins/dataview/`，客户端打开时自动加载 |

**也就是说：服务器负责把内容写对，客户端负责把它看得漂亮。** 分工清楚就不会纠结。

---

## 二、Vault 结构（打开后就是这个样子）

```
workspace/                     ← Obsidian 里"打开文件夹作为仓库"选这里
├── 00 开始看这里.md            ← 人看的门（只链给人的内容）
├── A 给我看的/                 ← 第一层：人看的（数据库四张表 / 入口）
│   ├── README.md
│   └── 数据库/                 ← 对标博主库 / 选题库 / 项目库 / 报告库
├── B 机器看的/                 ← 第一层：机器看的（报告 / 运维 / 规范 / 审计索引）
├── README.md                  ← 首页
├── PROJECT_INDEX.md           ← 项目总索引
├── 00_Inbox/
├── 01_Projects/
│   ├── Active/ Paused/ Completed/
├── 02_Knowledge/
│   ├── AI/ Technology/ Psychology/ Philosophy/ Business/
├── 03_Research/
├── 04_Decisions/
├── 05_Reports/
├── 06_Operations/
├── 07_Templates/
├── 08_System/
└── 99_Archive/
```

**2026-11-16 起的双层约定**：每篇笔记的 frontmatter 多一行 `audience: 人` 或 `audience: 机器`。
人层入口只链 `人`，机器层入口只链 `机器`；**文件位置不动**（不动目录就不会断链）。
详见 `08_System/Obsidian双层与数据库改造记录.md`。

**数字前缀的作用**：让侧边栏按你希望的顺序排列，而不是按拼音/字母乱排。`00` 在最上，`99` 在最下。

---

## 三、链接规范（重要）

### 3.1 双链写法

```markdown
[[04_Decisions/ADR-001-Hermes个人工作台架构]]              ← 只显示文件名
[[04_Decisions/ADR-001-Hermes个人工作台架构|ADR-001]]      ← 显示自定义文字
```

- **路径写相对 Vault 根的路径，不带 `.md`**。
- 加 `|` 可以改显示名，长路径不占版面。
- 链接到不存在的文件时 Obsidian 会显示为"未创建"，点一下就建 —— 这是正常特性，不是错误。

### 3.2 什么时候用双链、什么时候用普通链接

| 场景 | 用哪个 | 原因 |
|---|---|---|
| 文档之间互相引用 | 双链 `[[]]` | 能进图谱、能看反向链接 |
| README / 索引里给人点 | `[文字](相对路径.md)` | 在 GitHub、任何编辑器里都能点 |
| 引用外部网址 | 普通 `[文字](https://...)` | 双链只管库内 |

### 3.3 已建立的三条互链关系

1. `PROJECT.md` → `ADR`（关键决策节）
2. `ADR` → `PROJECT`（frontmatter `project:` + 正文）
3. `05_Reports/*.md` → `PROJECT`（frontmatter `project:`）

---

## 四、Frontmatter 约定

每个文档顶部：

```yaml
---
title: 文档标题
date: 2026-11-15
type: project | research | decision | report | knowledge
project: PROJ-2026-001
tags: [hermes, 工作台]
---
```

**为什么必须有 `type`**：已装 Dataview（2026-11-16），一句 `TABLE date FROM "05_Reports" WHERE type = "report"` 就能自动生成报告清单，不用手工维护索引。四个现成的表在 `A 给我看的/数据库/`。

**注意**：服务器上的 Python 环境**没有 PyYAML**（实测 `ModuleNotFoundError: No module named 'yaml'`）。所以 Hermes 读写 frontmatter 时用文本处理（`sed`/`grep`/正则），不要写 `import yaml`。要装的话是 `pip install --user pyyaml`，属可选增强，非必需。

---

## 五、命名规则（摘要）

完整版见 `文件命名与链接规范.md`。要点：

- 带时间属性的：`YYYY-MM-DD_主题.md`
- 长期知识：`主题.md`（无日期）
- 项目：`PROJ-YYYY-NNN-项目名/` + 固定名 `PROJECT.md`
- 决策：`ADR-NNN-标题.md`
- **不用空格、不用版本号、不用"最终版"**

---

## 六、未来同步方案（设计，未实施）

服务器无图形界面，也不需要。真正的问题只有一个：**内容怎么在服务器和你的设备之间来回。**

### 方案对比

| 方案 | 原理 | 优点 | 缺点 | 安全要求 |
|---|---|---|---|---|
| **A. Git + 私有仓库**（推荐） | 服务器 `git push`，客户端 `git pull` | 有完整历史、可回滚、可审计；免费；Obsidian 有 Git 插件 | 需要解决冲突；移动端 Git 插件体验一般 | 仓库必须**私有**；用细粒度 PAT；`.gitignore` 必须挡住凭据（已配好） |
| B. Syncthing | 点对点文件同步 | 无云、无账号、局域网极快 | 需要两端常驻；服务器要开端口；无版本历史 | 设备 ID 要核对；只在内网或加密隧道用 |
| C. 坚果云 / OneDrive / iCloud | 云盘同步文件夹 | 上手最简单 | 冲突处理差（会产生"冲突副本"文件）；云端明文 | 需接受第三方托管；敏感内容不能放 |
| D. Obsidian Sync（官方） | 官方端到端加密 | 冲突处理好、移动端体验最好 | **付费** | 端到端加密，密钥自持 |
| E. 只读发布（GitHub Pages） | 把 Vault 编译成网站 | 手机浏览器直接看，零客户端 | 单向只读；**公开即泄露** | 只能放确认可公开的内容 |

### 推荐路径

**第一步（零成本，立即可做）**：A 方案，只做 `git` 私有仓库。
服务器端已经就绪（仓库已初始化）；客户端装 Obsidian + Git 插件，clone 同一个私有仓库。

**第二步（如果需要手机随手记）**：再加 D（官方 Sync）或 B（Syncthing 内网）。
不要同时上两套同步——双写必然冲突。

**明确不建议**：把 Vault 放进 iCloud/OneDrive 这种"会自动生成冲突副本"的目录里再叠加 Git。两套机制抢同一个文件，最后满屏 `文件 (冲突副本 2026-11-15).md`。

### 安全红线

1. **远程仓库必须私有**。公开仓库 = 全世界可读，工作台里必然有项目细节。
2. **`.gitignore` 已挡住** `.env`、`*.key`、`*.pem`、`auth.json`、`*.db`、`logs/`、`backups/`（见根目录 `.gitignore`）。
3. **提交前自查**：`git diff --cached | grep -iE 'sk-|token|password|BEGIN.*PRIVATE'`
4. 工作台里**永远不写** API Key、Token、密码。要引用就写变量名：`key_env: DEEPSEEK_API_KEY`。

---

## 七、在电脑上打开（未来操作）

1. 装 Obsidian（官网免费）
2. `打开文件夹作为仓库` → 选 clone 下来的 `workspace` 目录
3. 首屏会显示 `README.md`（如果设了首页插件）或侧边栏目录树
4. 想在手机上用：装 Obsidian 移动版，用同一套同步方案拉取

**注意**：`.obsidian/workspace.json`（界面布局）已在 `.gitignore` 里排除。每台设备的窗口布局各自独立，共享会互相覆盖。

---

## 八、当前状态（如实记录）

- ❌ 未安装 Obsidian 客户端（无 GUI，也没必要）
- ✅ WebDAV + Remotely Save 已配（手机↔真实 Vault 目录，无第二份副本；2026-11-16 落地）
- ✅ 已装 4 个插件：Dataview / Tasks / Excalidraw / Remotely Save（本机只验了文件存在，手机渲染未验证）
- ✅ Vault 结构、双链、frontmatter、命名规范、互链关系 —— **已就绪，可直接被客户端打开**