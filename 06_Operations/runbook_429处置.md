---
title: runbook · 429 限流处置
date: 2026-11-15
type: runbook
project: PROJ-2026-001
tags:
- runbook
- 429
- 限流
- 应急
audience: 机器
permalink: vault/06-operations/runbook-429-处置
---

# runbook · 429 限流处置

> ⚠️ **归因修正（2026-11-15）**：2026-11-15 那次 429 的根因是**硅基流动的 TPM 额度与 API 质量**，不是 Hermes 上下文过大。换 DeepSeek 后同等工作负载不再复现。本手册仍适用于"任何 provider 报 429"的场景，但**首选处置是判断"是不是这家的额度本身不够"，而不是先砍自己的上下文**。

> 适用：对话卡住、日志出现 `429 / TPM limit reached`。
> 目标：5 分钟内判断是"该等"还是"该改"，不做无用功。

## 前置条件

- 能执行 `bash`
- 知道 `HERMES_HOME`（本机为 `/opt/data`）
- 不需要 sudo

## 0. 先确认症状（30 秒）

```bash
echo "HERMES_HOME=$HERMES_HOME"
tail -20 $HERMES_HOME/logs/errors.log | grep -aiE '429|rate limit|TPM|quota'
```

**预期输出**：形如
```
429 {'code': 50602, 'message': '...TPM limit reached.'}
```

**如果看到的是 `5xx` / `insufficient balance` / `context length`** → 走 §5 分支，本 runbook 不适用。

---

## 1. 量化压力（1 分钟）

```bash
grep -a 'API call failed after' $HERMES_HOME/logs/errors.log | tail -3
```

关键数字：`tokens=~N` 和 `msgs=N`。

**判读表**：

| 单次 tokens | 判断 | 动作 |
|---|---|---|
| > 60,000 | 上下文太大，是主因 | 走 §2 |
| 30,000–60,000 | 偏大 | 走 §2，同时注意频率 |
| < 30,000 但频繁 429 | 可能是 RPM 而非 TPM，或账户额度 | 走 §4 |

---

## 2. 降体积（主要手段）

按效果排序，**从 a 开始，不必全做**：

```bash
# a) 开新会话 —— 最直接，历史清零
#    在聊天里发：/new

# b) 压缩但保留连续性
#    在聊天里发：/compress

# c) 人工缩小读取范围
#    不要把大文件整份读进上下文。先 grep 定位，再局部读：
grep -n "关键词" 大文件.txt | head -20
#    然后用 read_file 的 offset/limit 只取那几行

# d) 检查是否有超大工具返回（单次几十 KB 的 JSON/HTML）
grep -ao 'tool_result.\{0,80\}' $HERMES_HOME/logs/agent.log | tail -10
```

**预期结果**：下一次请求的 `tokens=~N` 明显下降（可在 agent.log 里对比）。

---

## 3. 等（如果是纯 TPM 窗口）

TPM 按分钟窗口计算。实测退避是 2.58s → 5.94s，3 次后放弃——**这个等待远短于窗口**。

所以如果 §2 已经做了，仍然 429：

```bash
# 停手 60–180 秒，什么也别发。让窗口滑过去。
sleep 120
```

**不要**在这期间反复重试。每次重试都在消耗配额。

---

## 4. 检查是否账户级问题

```bash
# 看用量和成本，判断是不是突然暴涨
python3 - <<'PY'
import sqlite3
c = sqlite3.connect('/opt/data/state.db')
for r in c.execute("select model, count(*) calls, sum(input_tokens) inp, "
                   "round(sum(estimated_cost_usd),4) usd "
                   "from session_model_usage group by model order by calls desc limit 5"):
    print(r)
PY
```

- 某个会话的 `inp` 特别大 → 回到 §2
- 所有模型都 429 且用量不高 → **账户额度/限流策略问题**，不是本地能修的，需要看服务商后台

---

## 5. 其他错误码的分支

| 错误 | 处置 |
|---|---|
| `400 ... API model names are X, Y` | `model.default` 与 `model.provider` 矛盾。改 `model.default`，`/new` 无效。详见 `02_Knowledge/Technology/限流与模型路由判别.md` |
| `401 / 403` | 凭据失效。查 `hermes status --full` 里对应 provider 是否 ✗ |
| `5xx` | 服务商故障。等，或临时切 provider（需授权） |
| `context length exceeded` | 上下文超模型窗口。`/new` 或 `/compress` |
| `insufficient balance` | 余额不足。压上下文无效，只能充值 |

---

## 6. 事后（必做）

```bash
cd /opt/data/workspace
# 1. 如果是新类型的故障，补进知识库
#    02_Knowledge/Technology/限流与模型路由判别.md

# 2. 记录本次耗时与处置
#    在 PROJECT-2026-001 的变更记录里加一行

# 3. 提交
git add -A && git commit -m "补充 429 处置记录"
```

**不记录 = 下次重新踩一遍。** 这个 runbook 本身就是从一次真实事故里长出来的。

---

## 附：不要做的事

| ❌ | 为什么 |
|---|---|
| 调大 `api_max_retries` | 生效配置里根本没这个键；而且多试几次 = 多消耗配额 |
| 缩短重试间隔 | 在限流窗口里撞得更快 |
| 加并发会话 | 分摊不了 TPM，只会更快撞满 |
| 靠"换个模型名试试"绕过 | 同 provider 共享账户配额，换名字不换额度 |
| 一遇 429 就怀疑服务商跑路 | 先看 `tokens=~N`，九成是自己请求太大 |