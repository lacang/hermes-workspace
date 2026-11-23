---
permalink: vault/06-operations/api-消耗与省钱
title: API消耗与省钱
type: note
---

# API 消耗与省钱

2026-11-22 用户给的账单：消费 ¥151.38、请求 17,489 次、Tokens 1,469,067,369。

## 结论

单价没问题：¥151.38 ÷ 14.69 亿 token ≈ **每百万 token 一毛钱**，就是 deepseek-flash 的牌子价，没被宰。

问题在结构：**平均每次请求 8.4 万 token**。这不是模型贵，是每次都把很长的上下文整段重发。

本机定时任务账（`/opt/data/cron/usage_audit.jsonl`，44 次跑动）：合计 2.37 亿 token，占总量的 **16%**。剩下 **84% 全在长对话**。单条最贵的一次定时任务：583 万 prompt token、跑了 20 分钟。

## 省钱三条，按效果排

1. **聊完就 `/new`**。会话越长越贵，是平方增长——第 N 轮要把前面 N-1 轮全读一遍。这是唯一有效的大头。
2. **定时任务能用脚本就用脚本**（`no_agent=True` + script），纯脚本 token 是 0。夜间自主推进那类无脚本 agent 任务是烧钱机器，已停。
3. **长活别在对话里等**。编译、批量下载走 background / cron，不占对话上下文；但每问一次进度就多付一次全量上下文的钱。

## 自查命令

    python3 - <<'EOF'
    import json,collections
    rows=[json.loads(l) for l in open('/opt/data/cron/usage_audit.jsonl') if l.strip()]
    c=collections.Counter()
    for r in rows: c[r['job_id']]+=r['total_tokens']
    print(len(rows),'runs', f"{sum(c.values()):,}",'tokens')
    for j,t in c.most_common(10): print(j, f"{t:,}")
    EOF

job_id 对应 `/opt/data/cron/jobs.json` 的 id。
## 账单快照 2026-11-23（浏览器登录态实测）
- 定时任务 token：今日 ¥12.68（23 次 / 1.27 亿 token，账本实测）
- 火山：可用 ¥187.75，本月 ¥12.25，最近消费停在 11-17，今日 ¥0
- 腾讯云：可用 ¥195.28，明细账单"最近没有产生费用"，本月出账 ¥0
- DeepSeek：余额 ¥18.51（接口不给当日消费）
- TikHub：余额 $3.207，今日 $0
- neworld：今日流量 6.73GB，剩余 1.86TB（非金额）
- 登录态：存于 Mac Edge（9222），容器隧道 9223→Mac 9222，重读走 scripts/balance_check.py
