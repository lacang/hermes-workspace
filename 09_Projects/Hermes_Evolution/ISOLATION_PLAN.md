---
permalink: vault/09-projects/hermes-evolution/isolation-plan
title: ISOLATION_PLAN
type: note
---

# Hermes Evolution · 第三阶段：外接工作流系统隔离测试方案

> 配套文档：`WORKFLOW_SELECTION.md`（选型结论：Prefect 3.9.x + 自托管 SQLite）。
> 本方案只做只读审计、源码研究与隔离环境实验。**生产红线见第 0 节，任何越界都需用户批准。**

---

## 0. 生产红线（绝对不碰）

| 禁止 | 说明 |
|---|---|
| 升级/替换生产容器 | 不动任何运行中的 Hermes/网关容器 |
| 改生产 `config.yaml` | 不动模型/Provider/Fallback/审批/调度配置 |
| 重启生产服务 | 不 restart gateway / cron / 任何 daemon |
| 改生产 Cron | 不改 `jobs.json`，不动 cron 进程 |
| 外部消息发送 | 不发微信/Telegram，测试消息只进本地日志 |
| 新增预算 / 不可逆变更 | 不买服务、不迁数据、不改生产 DB |

隔离位置：`/opt/data/cache/scratch/wf_venv`（Python venv）+ `/opt/data/cache/scratch/wf_home`（独立 `PREFECT_HOME`）+ 本地回环端口（建议 4200–4299，**非**生产端口）。所有实验产物都在 scratch，24h 无访问会被清理。

**本环境工具注意事项**：cron 会话禁止危险命令审批，含 `python3 -c` / `-e` / heredoc / `pkill` 的终端调用会被拦截。隔离实验脚本一律先写 `.py` 文件再 `python3 <file>` 执行——这是本轮实测踩到的坑（【实测】）。

---

## 1. 环境基线（T0，已完成实测）

| 项 | 实测值 | 对选型的影响 |
|---|---|---|
| Docker daemon | **不可用**（`Cannot connect to the Docker daemon`） | 排除 Windmill（必须 Docker Compose）、Temporal 生产部署、n8n 队列模式 |
| docker compose | 不可用（非 docker 命令） | 同上 |
| Python | 3.14.9 | Prefect 官方支持 3.11–3.15，✅ |
| SQLite | 3.53.1 | Prefect 要求 ≥3.24，✅ |
| 可用内存 | 4.4 Gi（总 7.5 Gi） | 排除 n8n 生产（8–16G）、Temporal 多服务 |
| 磁盘 | 35 G 可用（/opt/data，70% 已用） | 装 Prefect 数百 MB，可接受 |
| CPU | 4 核 | 够用 |
| 已装包 | prefect/temporalio/dagster 均未装 | 全新隔离环境 |
| pip 官方源 | 15 s 超时（curl 测） | 安装须走镜像 |
| 阿里云 pypi 镜像 | 0.34 s 可达 | 安装走此源 |

来源：本轮 `terminal` 实跑输出（【实测】）。

---

## 2. 测试阶段（按序执行，前一步不过不进下一步）

### T1 · 隔离安装（已完成，实测通过）

目标：在独立 venv 装 Prefect 3.9.4，不污染全局 Python。

步骤：
1. venv 已建于 `/opt/data/cache/scratch/wf_venv2`（脚本：`wf_uv_install.py`）。
2. `uv pip install --python wf_venv2/bin/python prefect==3.9.4`，配 `UV_INDEX_URL=https://mirrors.aliyun.com/pypi/simple/`。
3. 验证 `import prefect; print(prefect.__version__)` 输出 3.9.4。

已发生的事实（如实记录）：
- 第 1 次：官方 pypi 源，420 s 工具硬上限触发，失败（venv 仅 5.5 MB，无 prefect）。
- 第 2 次：阿里云镜像 + 3.9.5，镜像未同步该版本（`No matching distribution found`；镜像最新到 3.9.4）。
- 第 3 次：阿里云镜像 + 3.9.4 走 pip，依赖下载 380 s 超时。
- 第 4 次：**改用本机已有 `uv 0.13.9` + 阿里云镜像，成功装好 Prefect 3.9.4**，验证输出 `VER 3.9.4 / PY 3.14.9 / SQLITE 3.53.1`（【实测】）。

通过标准已达成：`import prefect` 成功且版本号 3.9.4。
回滚：删除 `wf_venv2` 即可，无生产影响。
经验：本机 pip 安装重型 Python 包会超时，优先用 `uv` + 阿里云镜像。

### T2 · 最小 flow + SQLite 持久化冒烟（已完成，实测通过）

目标：证明「flow 能跑 + 状态落到独立 SQLite」。

步骤：
1. 设 `PREFECT_HOME=/opt/data/cache/scratch/wf_home`，确保与生产 `~/.prefect` 完全隔离。
2. 写 `wf_smoke_flow.py`：两个 `@task` + 一个 `@flow`，task 间有依赖，返回固定值。
3. 用 venv python 运行，观察是否输出预期值；检查 `$PREFECT_HOME/prefect.db` 是否生成且有 flow run 记录（用 sqlite3 查 `flow_run` 表计数）。

通过标准：flow 返回正确值 + `prefect.db` 存在 + `SELECT count(*)` ≥ 1。
回滚：删 `wf_home`。
验证点：持久化是否真的落盘（不是 ephemeral 内存）。

**实测结果【实测】**：flow 返回 8（3→4→8，两个 task 依赖链成立）；`$PREFECT_HOME/prefect.db` 生成，37 张表，`flow_run` 记录 1 条；临时 server 起在 127.0.0.1:8247 并正常停止。✅ 通过。

### T3 · 外部触发 API 冒烟（已完成，实测通过）

目标：证明「Hermes Cron 能在不启用 Prefect 自带 schedule 的前提下触发 flow」。

步骤：
1. 用脚本启动 `prefect server start --host 127.0.0.1 --port 4200`（后台，独立端口）。
2. curl `http://127.0.0.1:4200/api/health` 确认存活。
3. 通过脚本调 REST `POST /deployments/{id}/create_flow_run`，body 带 `labels: {triggered_by: "hermes-cron"}`（来源：Prefect REST API 文档 / discussion #20212）。
4. 确认返回 flow run id，且服务端能看到该 run。

通过标准：健康检查 200 + create_flow_run 返回 id + 标签被记录。
回滚：停掉 4200 端口进程。
**这一步是「不争调度权」的关键实证**——过了才能确认 Prefect 可被纯外部驱动。

**实测结果【实测】**：health 200（9 s）；`POST /api/flows/filter` 返回 1 个 flow（`wf-evolution-smoke`，id `c0182d45-...`）；`POST /api/flow_runs/` 创建成功，id `44d7f18f-...`，name `external-trigger-smoke`，state `PENDING`，labels 含 `triggered_by: hermes-cron`。✅ 通过。经验：列 flow 必须用 `POST /flows/filter`，`GET /flows/` 返回 405。

### T4 · 中断恢复专项（未执行，风险最高）

目标：验证已知 issue #17955（server reboot 后 running/pending 卡住）在 3.9.4 + SQLite 单节点是否复现。

步骤：
1. 触发一个故意 sleep 30 s 的 flow。
2. 运行中途停掉 worker/server（只停隔离端口进程）。
3. 重启隔离 server，观察卡住的 flow run 是否转为 `Crashed`/`Retrying` 或永久卡在 `Running`。
4. 用 `prefect flow-run retry <id>` 验证手动重跑能否救回。

通过标准：重启后 run 能自动或手动恢复；若永久 stuck 则记为**阻断性风险**，Prefect 不得上线，须复评 Restate。
回滚：删 `wf_home` 重来。

### T5 · HITL 审批端到端（未执行）

目标：验证「微信审批 → Hermes 脚本 → Prefect 恢复」链路。

步骤：
1. flow 内用 `pause_flow_run(wait_for_input=Approval)`（Pydantic `RunInput` 子类，含 `approved: bool` + `reason`）暂停。
2. 确认 run 进入 `Paused` 状态。
3. 用脚本调 `resume_flow_run(flow_run_id, run_input={"approved": True, "reason": "..."})` 模拟 Hermes 收到用户回复后驱动。
4. 确认 flow 恢复执行并拿到类型化输入。

通过标准：Paused → 恢复 → 拿到 `approved=True` 的强类型对象。
注意：本步**不发真实外部消息**，只本地脚本驱动；真实微信桥接是后续上线工作。

### T6 · 并发写边界（未执行）

目标：确认 SQLite 单 worker 假设成立，给出明确的天花板数字。

步骤：单 worker 下并发触发 3–5 个 flow，观察是否有 `database is locked`；再用 2 worker 触发同样负载，记录是否出现锁错误。

通过标准：单 worker 无锁错误；多 worker 若出现锁错误，记录为「必须保持单 worker」的硬约束写进架构文档。

### T7 · 数据导出与回滚（未执行）

目标：验证备份/迁移路径。

步骤：
1. 直接复制 `prefect.db` 到备份路径，用 sqlite3 打开确认表结构完整（alembic 版本记录存在）。
2. 用 REST API 导出 flow run 列表为 JSON。
3. 模拟「停用外部层」：停 Prefect server，确认 Hermes Cron 原脚本仍能独立跑（不依赖 Prefect）。

通过标准：DB 文件可独立打开 + API 可导出 + Cron 脱钩可运行。

---

## 3. 观测与数据隔离要求

- Prefect 运行日志只写 `$PREFECT_HOME`，不写 `~/.prefect`、不写 `state.db`。
- 测试期间若产生 token 消耗，只记本地日志，不写生产 `usage_audit.jsonl`。
- 任何回调/通知都指向本地文件，不接 Hermes 的微信/Telegram 发送接口。
- 测试结束后 scratch 目录整体可删，生产侧零残留。

---

## 4. 判定与后续

- T1–T7 全过：出具「隔离通过」结论，另行提交用户批准后才可进入生产接入（仍不改 Cron 调度权归属）。
- 任一阻断项（尤其 T4 永久 stuck、T3 无法外部触发、T1 装不上）：记录失败实情，回退选型到 Restate 复评，不强行上线。
- 本方案不自动创建任何新的 cron 任务、不开新端口到公网、不装付费服务。

---

## 5. 当前进度（本轮结束时的真实状态）

- T0：✅ 完成（环境基线实测）。
- T1：✅ 完成。前 3 次 pip 路径失败；第 4 次改用 uv 0.13.9 + 阿里云镜像，成功装好 Prefect 3.9.4（Python 3.14.9 / SQLite 3.53.1）。
- T2：✅ 完成。最小 flow 跑通（3→4→8），`prefect.db` 落盘（37 表 / 1 flow_run）。
- T3：✅ 完成。隔离 server 4200 健康 200，REST 外部创建 flow run 成功，标签 `triggered_by=hermes-cron` 落库。
- T4–T7：⬜ 未执行（中断恢复、HITL 端到端、并发写边界、数据导出回滚）。
- 未产生任何生产变更；未发外部消息；未改 Cron、config.yaml 或模型配置。