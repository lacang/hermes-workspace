#!/usr/bin/env python3
"""P1_09 验收检查：从会话实际用量重建 actual_routes 并判定 failover_detected。

只读。不写数据库，不改卡状态。

用法：
    python3 P1_09_check_actual_routes.py --task-id t_20e61965 --board hmmeo
    python3 P1_09_check_actual_routes.py --session-id local-7f39ebbd... [--require-family non-deepseek]
"""
import argparse, json, sqlite3, sys
from datetime import datetime, timezone, timedelta

KANBAN = "/opt/data/kanban/boards/{board}/kanban.db"
STATE = "/opt/data/state.db"
CST = timezone(timedelta(hours=8))

# P1_08 显式映射表（与文档同步）
EXPLICIT = {
    "deepseek-flash": "deepseek", "deepseek-v4-pro": "deepseek",
    "deepseek-v4-flash-ga-260731": "deepseek", "deepseek-v4-pro-ga-260813": "deepseek",
    "deepseek-chat": "deepseek",
    "hy4-flash": "hunyuan", "hy4": "hunyuan",
    "glm-5.3": "glm",
}
PREFIX = [("deepseek", "deepseek"), ("hy4", "hunyuan"), ("hunyuan", "hunyuan"),
          ("glm", "glm"), ("chatglm", "glm"), ("claude", "anthropic"),
          ("gpt", "openai"), ("o1", "openai"), ("o3", "openai"), ("o4", "openai"),
          ("kimi", "moonshot"), ("moonshot", "moonshot"),
          ("qwen", "qwen"), ("tongyi", "qwen"), ("gemini", "google")]

def family_of(model):
    if model in EXPLICIT:
        return EXPLICIT[model]
    m = (model or "").lower()
    for pre, fam in PREFIX:
        if m.startswith(pre):
            return fam
    return "UNKNOWN"

def ts(v):
    if not v: return None
    return datetime.fromtimestamp(float(v), CST).isoformat(timespec="seconds")

def session_for_task(board, task_id):
    db = KANBAN.format(board=board)
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    import re
    rows = c.execute("select payload from task_events where task_id=? and kind='owner_admitted' order by id desc limit 1", (task_id,)).fetchone()
    if not rows:
        return None
    hit = re.search(r"local-[0-9a-f]+", rows[0] or "")
    return hit.group(0) if hit else None

def build(session_id):
    s = sqlite3.connect(f"file:{STATE}?mode=ro", uri=True)
    rows = s.execute("""select model,billing_provider,api_call_count,input_tokens,output_tokens,
                               cache_read_tokens,estimated_cost_usd,actual_cost_usd,cost_status,
                               task,first_seen,last_seen
                        from session_model_usage where session_id like ? order by first_seen""",
                     (session_id + "%",)).fetchall()
    routes = []
    for (model, prov, calls, ti, to, cr, est, act, cstat, task, first, last) in rows:
        purpose = "compression" if (task or "").strip().lower() == "compression" else "normal"
        cost = act if act is not None else (est or 0.0)
        status = (cstat or "UNKNOWN").lower()
        routes.append({
            "model": model, "provider": prov, "model_family": family_of(model),
            "purpose": purpose, "call_count": calls,
            "input_tokens": ti, "output_tokens": to, "cache_read_tokens": cr,
            "cost_usd": round(cost, 6),
            "cost_status": "UNKNOWN" if status in ("none", "", "unknown") else status,
            "first_seen": ts(first), "last_seen": ts(last),
        })
    return routes

def analyse(routes):
    live = [r for r in routes if r["purpose"] != "compression"]
    provs = {r["provider"] for r in live}
    models = {r["model"] for r in live}
    fams = {r["model_family"] for r in live}
    failover = len(provs) >= 2 or len(models) >= 2
    # 若已有 failover 语义行，也标记
    if any(r["purpose"] == "failover" for r in routes):
        failover = True
    return {
        "failover_detected": failover,
        "providers": sorted(provs), "models": sorted(models),
        "families": sorted(fams),
        "family_unknown": "UNKNOWN" in fams,
        "routes": routes,
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task-id"); ap.add_argument("--board", default="hmmeo")
    ap.add_argument("--session-id")
    ap.add_argument("--require-family", help="如 non-deepseek")
    ap.add_argument("--requested-model", help="卡面指定的模型，用于识别'首个调用即 failover'的漏判")
    a = ap.parse_args()

    sid = a.session_id or (session_for_task(a.board, a.task_id) if a.task_id else None)
    if not sid:
        print("ERROR: 找不到 session_id"); sys.exit(2)

    routes = build(sid)
    if not routes:
        print(f"ERROR: session_model_usage 无记录 {sid}"); sys.exit(2)

    res = analyse(routes)
    out = {
        "task_id": a.task_id, "session_id": sid,
        "usage_source": {"table": "state.db.session_model_usage", "session_id": sid,
                         "rows_returned": len(routes)},
        "failover_detected": res["failover_detected"],
        "distinct_providers": res["providers"],
        "distinct_models": res["models"],
        "model_families": res["families"],
        "actual_routes": routes,
    }

    verdict = "OK"
    if res["failover_detected"]:
        verdict = "FAILOVER_DETECTED — 暂停自动 ACCEPTED，须走 P1_06 第五节独立性复核"

    # 漏判修补：若首个调用就被 failover，usage 只剩备用模型一行，
    # 上面按"多 provider/多模型"判会得 false。改用卡面 requested_model 反查。
    if a.requested_model:
        used = {r["model"] for r in routes}
        if a.requested_model not in used:
            out["route_deviation"] = True
            out["route_deviation_detail"] = (
                f"卡面要求 {a.requested_model}，实际从未成功调用；"
                f"实际模型 {sorted(used)}")
            verdict = ("ROUTE_DEVIATION（视同 FAILOVER_DETECTED）— 卡面模型未产生任何成功调用，"
                       "须走 P1_06 第五节独立性复核")
        else:
            out["route_deviation"] = False

    if a.require_family:
        req = a.require_family
        if res["family_unknown"]:
            verdict += " / 家族 UNKNOWN，不得据此论证独立性"
        elif req.startswith("non-"):
            banned = req[4:]
            if banned in res["families"]:
                verdict += f" / 家族污染：出现被排除家族 {banned}"

    out["verdict"] = verdict
    print(json.dumps(out, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
