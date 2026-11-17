---
audience: 机器
permalink: vault/06-operations/readme
---

# 06_Operations —— 运维区

**用途**：**手把手能照做**的操作手册。不是"了解"，是"照着敲就能恢复"。

## 放什么

| 类型 | 例子 |
|---|---|
| Runbook | 429 连续发生时的处置步骤 |
| 恢复手册 | 备份怎么还原、配置怎么回滚 |
| 巡检清单 | 每天/每周要看哪几个指标 |
| 应急预案 | 容器起不来、模型全挂时怎么办 |
| 手机入口 | [[06_Operations/Obsidian手机入口\|Obsidian 手机入口]]：加密静态页、口令、同步与回滚 |
| 手机编辑 | [[06_Operations/Obsidian手机客户端\|Obsidian 手机客户端]]：WebDAV 双向读写、iPhone 配置步骤、回滚 |

## 写作标准

一份合格的 runbook，检验方式是：**换个没见过这事的人，照着一行行敲，能恢复。**

所以必须包含：
- 前置条件（需要什么权限）
- 每一步的具体命令（可复制）
- 每步的预期输出
- 失败时的分支处理
- 回滚命令

不要写"检查一下服务状态"这种话——要写 `hermes status`。

## 命名

`runbook_场景.md` / `recovery_场景.md` / `checklist_频率.md`