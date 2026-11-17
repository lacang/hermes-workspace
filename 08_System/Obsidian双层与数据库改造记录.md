---
audience: 机器
title: Obsidian 双层与数据库改造记录
date: 2026-11-16
type: report
author: Hermes
permalink: vault/08-system/obsidian-双层与数据库改造记录
---

# Obsidian 双层与数据库改造记录（2026-11-16）

> 起因：主人原话——"这里面可以有两种东西，一种是我来看的，一种是机器来看的……我之前一直想用这个数据库，但一直不会用，现在你可以帮我弄。"
> 硬约束：他非技术、手机不装插件不改设置 → 插件文件必须我们写进去，打开就能用；不删笔记、不改生产 config、不动网关。

## 一、做了什么

### 1. 分两层（**没有搬文件**，搬了会断链）

| 位置 | 是什么 | 只链谁 |
|---|---|---|
| `00 开始看这里.md` | 门（根目录，保留） | 只链 `audience: 人` |
| `A 给我看的/` | 第一层：给人看 | `README.md`（四个抽屉）+ `数据库/` |
| `B 机器看的/` | 第一层：给机器看 | `README.md`（脚本生成的全量索引） |

每篇笔记 frontmatter 加一行 `audience: 人` / `audience: 机器`，**文件位置一个没动**，所以旧链接全部有效。

判定规则（写死在 `obsidian_tag_audience.py` 里，可改）：

- **机器**：`05_Reports` / `06_Operations` / `08_System` / `04_Decisions` / `07_Templates` / `99_Archive` / `02_Knowledge/Technology` / `02_Knowledge/AI` / `03_Research` 里的技术规格（博主复刻能力规划、素材库方案、自动剪辑、视频画面分析、多盘合参协议、二创合规手册、选题雷达规格、每日阅读系统）
- **人**：`02_Knowledge/Personal`、对标博主卡、选题与口播稿、`PROJECT_INDEX`、`BACKLOG`、根目录入口、`03_Research` 里的方法与判断类
- 落地结果：**122 篇 md 全部有 audience，人 38 / 机器 84**（数字随时间增长，重跑脚本即刷新）

### 2. 数据库：两套都做了（版本不确定，就两条腿走路）

服务器 `core-plugins.json` 里已有 `"bases": true`，说明打开过这个库的客户端 ≥ 1.9，但我不拿"配置存在"当"功能可用"，所以：

**方案 A · 原生（打开就是表，不依赖第三方）**
`A 给我看的/数据库/` 下四个 `.base` 文件：`对标博主库.base`、`选题库.base`、`项目库.base`、`报告库.base`。
YAML 按官方 Bases 语法写（filters / properties.displayName / views.table / order / sort），中文列名用 `displayName` 映射。

**方案 B · Dataview 插件（任何 ≥0.13 的版本都能用）**
- 版本 **0.5.70**，从 GitHub release 经 `127.0.0.1:7890` 代理下载（main.js 2,377,634 字节）
- 写入 `.obsidian/plugins/dataview/`（main.js / manifest.json / styles.css）
- `.obsidian/community-plugins.json` 已加 `"dataview"` → 客户端打开即启用，他不用点任何开关
- 对应的四个 `.md` 视图带 `（备用）` 后缀，正文是一段现成的 `dataview` 查询

**两种视图筛选条件一致**（同一份数据、同一批字段），任一套能用就行。

### 3. 四个视图的数据从哪来（都是真数据，没编）

| 视图 | 数据源 | 补的字段 |
|---|---|---|
| 对标博主库 | `03_Research/对标博主/*.md`（`type: case`） | `account`（抖音号）、`fans`、`share_rate`（转发率中位）、`collected`（收录日） |
| 选题库 | `01_Projects/Active/口播稿_*.md`（改成 `type: topic`） | `topic`、`track`、`shootability`、`priority`、`date` |
| 项目库 | `01_Projects/**/PROJECT.md` | `next_action`（从各 PROJECT.md「下一步行动」提取一句） |
| 报告库 | `05_Reports/*.md` | `date`（从文件名日期补）、`type` |

**案例卡有个坑**：`03_Research/对标博主/*.md` 由 `/opt/data/apps/casecard/fromlink.py` 自动生成（本轮同一时间另一个任务正在跑它），生成时会整篇重写 frontmatter，把我手加的字段冲掉。所以直接改了生成器：卡片 frontmatter 现在自带 `audience/account/fans/share_rate/collected`。另有兜底脚本 `obsidian_case_fields.py`，从旧卡正文里把这几项抽出来补上。

### 4. 给人看的那篇说明 + 两个模板

- `A 给我看的/数据库/怎么用.md`：先说"点哪个就是表"，再说"怎么加一行"（复制模板、改开头几行、存进去），全程不要求他理解 Dataview/Bases/查询语法
- `07_Templates/选题卡模板.md`、`07_Templates/对标博主卡模板.md`：预填好 frontmatter，复制即用

## 二、验证（真跑过，不是"看起来对"）

1. **八个视图逐个重算行数**（`obsidian_verify_views.py`，用真实 md 上的字段重放筛选条件）：

| 视图 | 原生 .base | 备用 .md | 列填充 |
|---|---|---|---|
| 对标博主库 | 2 行 | 2 行 | account/fans/share_rate/collected 2/2 |
| 选题库 | 3 行 | 3 行 | topic/track/shootability/priority/date 3/3 |
| 项目库 | 5 行 | 5 行 | title/status/priority/updated/next_action 5/5 |
| 报告库 | 18 行 | 18 行 | date/type 18/18 |

2. **插件就位**：main.js 2,377,634 / manifest.json 357 / styles.css 2,965 字节；`id=dataview`、`version=0.5.70`、`minAppVersion=0.13.11`；`community-plugins.json` 含 `dataview`；`core-plugins.json` 含 `bases: true`
3. **死链检查**：`check_deadlinks.py` 退出码 0（0 条死链）
4. **没做的一步（明确说清）**：服务器上没有、也不该装 Obsidian，所以"手机屏幕上那张表真的画出来了"我**无法在本机实测**。我能保证的是：文件格式合法、插件已启用、四张表按现有数据应有 2/3/5/18 行。渲染效果要等他手机打开看一眼。

## 三、怎么回滚（逐项，都能单独撤）

```bash
# 0) 整体回滚到改造前（最省事）
cd /opt/data/workspace && tar xzf /opt/data/backups/pre-layers-20261116-1852.tgz

# 1) 只撤 audience 标记（不动别的改动）
grep -rl '^audience:' --include='*.md' /opt/data/workspace | xargs sed -i '/^audience: /d'

# 2) 只卸插件
rm -rf /opt/data/workspace/.obsidian/plugins/dataview
#   再把 .obsidian/community-plugins.json 里的 "dataview" 删掉（保留 remotely-save）

# 3) 只撤两个新目录
rm -rf "/opt/data/workspace/A 给我看的" "/opt/data/workspace/B 机器看的"
#   根入口 00 开始看这里.md 从 tar 或 git 取回旧版

# 4) 撤案例卡生成器的改动
cp /opt/data/apps/casecard/fromlink.py.bak-20261116-1853 /opt/data/apps/casecard/fromlink.py
```

原有备份机制没动：每日 03:30 的 tar 备份仍在跑。

## 四、维护脚本（都在 /opt/data/scripts/，可重复跑）

| 脚本 | 作用 | 什么时候跑 |
|---|---|---|
| `obsidian_tag_audience.py` | 给新笔记补 audience，补选题/项目/报告缺失字段 | 新增一批笔记后；幂等 |
| `obsidian_case_fields.py` | 从对标卡正文抽 账号/粉丝/转发率/收录日 | 卡片字段被覆盖时兜底 |
| `obsidian_index.py` | 重新生成 `B 机器看的/README.md` | 机器层新增笔记后 |
| `obsidian_verify_views.py` | 重算四个视图的行数与列填充 | 每次改视图或字段后 |
| `check_deadlinks.py` | 死链检查（原有） | 已有 cron |

## 四·五、补装的两个插件（2026-11-16 19:20，另一个任务）

在 Dataview 之外补了两个，**总数 4 个，到顶**（含 Remotely Save）：

| 插件 | id | 版本 | minAppVersion | 为什么是它 |
|---|---|---|---|---|
| Tasks | `obsidian-tasks-plugin` | 8.6.0 | 1.13.1 | 全库实测 45 条未完成任务（`01_Projects/**/PROJECT.md`、用户画像等），原来只能逐个文件翻；装上后汇总成一页、可打勾、可加截止日期 |
| Excalidraw | `obsidian-excalidraw-plugin` | 2.29.2 | 1.8.7 | 手画/脑图/分镜，iPad + 笔好用；主人要"好玩且真能用" |

**没装的及原因**：Calendar（手机无固定位置 + 日报不按日期命名，装了是空的）、Kanban（`mgmeyers/obsidian-kanban` 已迁 `community-archive/`＝停维护，且 iOS webview 里拖拽失灵；Obsidian 1.14 起 Bases 自带看板）、Advanced Tables（依赖 Tab 键，手机无此键）、Style Settings + Minimal（只改外观不改能力）。

### 完整对比表（2026-11-16 实测 GitHub 数据）

| 插件 | 解决什么 | 手机可用？ | 维护状态 | 值不值得装 |
|---|---|---|---|---|
| **Tasks** 8.6.0 | 全库任务汇总、打勾、截止日期 | 是（`isDesktopOnly:false`） | 活跃：4103★，昨天下推，8.6.0 = 2026-10-16 | **装**（库里有 45 条真实未完成任务） |
| **Excalidraw** 2.29.2 | 手画、脑图、分镜、贴图 | 是（1.8.7+，iPad+pencil 最佳） | 活跃：7870★，今天还在推 | **装**（他要"好玩且真能用"） |
| Dataview 0.5.70 | 字段变表格（数据库备用） | 是 | 9440★，2025-11 后基本停更 | 已在（上一轮装的），仅备用 |
| Remotely Save | 手机↔服务器同步 | 是 | — | 已在 |
| Calendar | 按日期看笔记 | 勉强：手机无右侧栏固定位，需命令面板调出 | 2296★，最后推 2024-06，最新 release 仍是 2021 的 beta | 不装：他的日报不按 `YYYY-MM-DD` 命名，装上就是空日历 |
| Kanban | 看板拖卡片 | 否：iOS webview 里拖拽失灵，只能靠弹窗改状态 | **已停止维护**（仓库迁到 `community-archive`） | 不装：Bases 原生看板（1.14+）可替代 |
| Advanced Tables | 表格对齐/跳格 | 否：核心是 Tab 键 | 2623★，2026-05 一版 | 不装 |
| Style Settings / Minimal | 字体、间距、配色 | 是 | 5678★，活跃 | 不装（本轮）：只改外观不改能力，他要的话 5 分钟能上 |

**装法**：release 文件经 `127.0.0.1:7890` 拉取，写入 `.obsidian/plugins/<manifest.id>/`；`community-plugins.json` 用**合并**方式追加（备份 `.obsidian/community-plugins.json.bak-20261116-1910`）。两个 manifest 都 `isDesktopOnly: false`。

**配套文件**：`A 给我看的/我的待办.md`（两个 `tasks` 查询块）、`A 给我看的/草图/选题脑图.excalidraw.md`（空画布，`parsed` 格式）、`A 给我看的/插件怎么用.md`（小白说明）。

**验证**：`scripts/obsidian_plugins_verify.py` → 4 个插件 id 与目录名一一对应、main.js 齐全；excalidraw 的 JSON 块可解析（elements=0）；查询命中模拟 = 有截止日期 1 条 / 无截止日期 21 条；`check_deadlinks.py` rc=0。**渲染效果在本机无法实测**（服务器不装 Obsidian），要靠手机/平板打开确认。

**回滚**：

```bash
cd /opt/data/workspace
cp .obsidian/community-plugins.json.bak-20261116-1910 .obsidian/community-plugins.json
rm -rf .obsidian/plugins/obsidian-tasks-plugin .obsidian/plugins/obsidian-excalidraw-plugin
rm -f "A 给我看的/我的待办.md" "A 给我看的/插件怎么用.md"
rm -rf "A 给我看的/草图"
```

## 五、已知风险 / 下次要看的

1. **手机端能否收到插件**：插件文件在服务器的 `.obsidian/plugins/dataview/`。他的库走 WebDAV 同步（rclone-webdav 直接映射 `/opt/data/workspace` 本体），`.obsidian` 里的 `workspace-mobile.json`、`bookmarks.json` 今天都在同步，说明配置目录是在同步范围内的。但**没实测**"手机上第三方插件已启用"。判断方法：手机上打开 `选题库（备用）`，是表格＝插件生效；是灰字代码＝手动去 设置 → 第三方插件 → 打开 Dataview（只需一次）。
2. **Bases 需要 Obsidian ≥ 1.9**：老版本点开 `.base` 会当未知文件，用带`（备用）`的那份即可。
3. **案例卡生成器有另一个任务在同时改**：本轮出现过临时副本 `卢大爷有个想法.手写版-*.md`（已由那个任务自己归档到 `.archive/`）。我给 fromlink.py 打的补丁是 5 行，若它后来整体重写该文件，补丁可能丢 → 跑 `obsidian_case_fields.py` 兜底即可。
4. **新增笔记不写 audience 就不会出现在两个入口**（但仍在库里，搜得到）。批量补一次即可。
5. **Bases 的 `.base` 与 Dataview 的列名是两份维护**：加字段时两边都要改，改完跑 `obsidian_verify_views.py`。