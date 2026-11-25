---
audience: 机器
project: Hermes Evolution
updated: 2026-11-25 16:45 CST
permalink: vault/09-projects/hermes-evolution/changelog
---

# 变更台账

## 2026-11-25 16:45 · 初始落地

- 新建目录 `09_Projects/Hermes_Evolution/`，6 本台账、4 份调查结论、1 份架构方案、1 份生产变更清单。
  - 原因：项目代号 Hermes Evolution 首轮落地，按任务书要求建立持久台账。
  - 测试：`scripts/isolation_tests.py` 10/10 通过，结果落 `evidence/`。
  - 回滚：`rm -rf 09_Projects/Hermes_Evolution/`（git 未提交前）/ `git revert <commit>`（提交后）。
- 新增 `scripts/inspect_jobs.py`：只读统计 jobs.json。
  - 原因：报告写 92 个、任务书写约 20 个，需实测定论。
  - 测试：执行输出 106 个（启用 23 / 停用 83）。
  - 回滚：删文件。
- 新增 `scripts/isolation_tests.py`：隔离环境跑 A1-A2 / B1-B4 / C1 / D1-D3 共 10 项。
  - 原因：任务第十项要求实际执行隔离验证，不能只写方案。
  - 测试：全部通过，输出 `evidence/isolation_results_20261125_163356.json`。
  - 回滚：删 `.testhome/` 与脚本。
- 新增 `scripts/cost_probe.py`、`scripts/cost_probe2.py`：只读聚合 token 与计费数据。
  - 原因：任务 C 要求成本对照，不编单价。
  - 测试：输出 deepseek-flash 22.25 美元 / hy4-flash 单价未知。
  - 回滚：删文件。
- 新增 `.gitignore` 排除 `.testhome/`，防止隔离环境快照进版本库。
  - 原因：快照含配置副本，不属于交付物。
  - 测试：git status 未见 `.testhome/` 条目。
  - 回滚：删该文件。

## 生产改动

本轮为零。config.yaml、jobs.json、容器、Cron、Provider、插件均未修改；未发送任何微信消息；未 ssh 生产机做变更。