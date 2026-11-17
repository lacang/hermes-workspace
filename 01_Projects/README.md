---
audience: 人
permalink: vault/01-projects/readme
---

# 01_Projects —— 项目区

**用途**：每个项目一个子目录，核心文件固定叫 `PROJECT.md`。

## 三个状态子目录

| 目录 | 含义 | 什么时候移 |
|---|---|---|
| `Active/` | 正在推进 | 新项目默认进这里 |
| `Paused/` | 有明确原因暂停 | 写清"暂停原因"和"重启条件"才移 |
| `Completed/` | 目标达成 | 有验收记录才移 |

归档到 `99_Archive/` 是 `Completed/` 之后的下一步，通常一年后才做。

## 目录结构约定

```
PROJ-2026-001-项目名/
├── PROJECT.md          ← 必须有，索引指向它
├── notes/              ← 过程笔记（可选）
└── assets/             ← 附件（可选）
```

## 硬规则

1. **编号唯一**：`PROJ-YYYY-NNN`，用过就作废，不复用。
2. **必须在 `PROJECT_INDEX.md` 里有一行**，否则视为不存在。
3. 状态变更时，**同时**改 `PROJECT.md` 的 frontmatter 和总索引表。
4. 决策不写这里 —— 写 `04_Decisions/`，然后在 `PROJECT.md` 里链接过去。

模板：`07_Templates/项目文档模板.md`