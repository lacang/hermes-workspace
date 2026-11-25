#!/usr/bin/env python3
"""只读采集：把 cron 任务与两本 Evolution 台账汇成待办/审批项。

只读，不写任何数据源。输出 items.json（供 server.py 渲染）。
"""
import json, os, re, hashlib
from datetime import datetime, timezone, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
CST = timezone(timedelta(hours=8))
JOBS = "/opt/data/cron/jobs.json"
TASKS = "/opt/data/workspace/09_Projects/Hermes_Evolution/TASKS.md"
LEDGER = "/opt/data/workspace/06_Operations/总经理经营机制/B-项目总台账.md"
OUT = os.path.join(HERE, "items.json")


def stable_id(prefix, text):
    h = hashlib.md5((prefix + "|" + text).encode("utf-8")).hexdigest()[:8]
    return f"{prefix}-{h}"


def read_cron():
    """列出启用任务与近期失败任务；cron 任务本身只作状态展示，不是审批项。"""
    out = []
    try:
        d = json.load(open(JOBS, encoding="utf-8"))
        jobs = d.get("jobs", []) if isinstance(d, dict) else []
    except Exception as e:
        return [{"id": "cron-error", "title": "读取 jobs.json 失败", "status": str(e),
                 "source": "jobs.json", "detail": "", "approvable": False}]
    for j in jobs:
        if not isinstance(j, dict):
            continue
        enabled = j.get("enabled")
        status = j.get("last_status") or ""
        # 只保留启用任务，或状态异常的任务，避免刷屏
        if not enabled and status not in ("failed", "delivery_failed", "error"):
            continue
        name = str(j.get("name") or j.get("id") or "未命名任务")
        state = "停用" if not enabled else (status or "启用/无近期状态")
        err = str(j.get("last_error") or "").strip().replace("\n", " ")
        if len(err) > 100:
            err = err[:100] + "…"
        out.append({
            "id": stable_id("cron", name),
            "title": name,
            "status": state,
            "source": "jobs.json",
            "detail": err,
            "approvable": False,
        })
    return out


def read_tasks_md():
    """从 TASKS.md 提取明确标注「需用户批准 / 已验证待批 / P3」的条目为审批项。"""
    items = []
    try:
        lines = open(TASKS, encoding="utf-8").read().splitlines()
    except Exception:
        return items
    section = ""
    kw = ("需用户批准", "用户批准", "已验证待批", "待批", "P3", "待用户", "请示", "授权外")
    for ln in lines:
        s = ln.strip()
        if s.startswith("## "):
            section = s[3:].strip()
        if s.startswith("- ") and any(k in s for k in kw):
            body = s[2:].strip()
            items.append({
                "id": stable_id("task", body[:60]),
                "title": body,
                "status": "待批准",
                "source": "TASKS.md · " + (section or "未分节"),
                "detail": "",
                "approvable": True,
            })
    return items


def read_ledger():
    """从 B-项目总台账抽取「需用户介入=是」的项目为审批项。"""
    items = []
    try:
        lines = open(LEDGER, encoding="utf-8").read().splitlines()
    except Exception:
        return items
    for ln in lines:
        s = ln.strip()
        if not s.startswith("|"):
            continue
        cols = [c.strip() for c in s.strip("|").split("|")]
        if len(cols) < 7:
            continue
        # 首列是编号或工作线名；含 **是** 的列为需用户介入
        code = re.sub(r"\*\*", "", cols[0]).strip()
        if not code or code.startswith("编号") or code.startswith("工作线") or set(code) <= set("-: "):
            continue
        needs = any("是" in c for c in cols[-3:])
        if not needs:
            continue
        # 项目表第二列是名称；工作线表首列已是名称
        name = code
        if len(cols) >= 2:
            second = re.sub(r"\*\*", "", cols[1]).strip()
            if second and not re.match(r"^[\s\-:]*$", second) and "进行中" not in second and "待确认" not in second and "启动" not in second and "P1" not in second:
                # 项目表：第二列像名称（阶段信息在第三列），工作线表第二列是阶段
                if re.match(r"^PROJ-\d", code):
                    name = f"{code} {second}"
        # 取「当前阻塞」「下一步」两列做摘要
        detail = ""
        for c in cols:
            if "待用户" in c or "请示" in c or "授权" in c:
                detail = re.sub(r"\*\*", "", c)
                break
        if len(detail) > 120:
            detail = detail[:120] + "…"
        items.append({
            "id": stable_id("ledger", name),
            "title": name,
            "status": "需用户拍板",
            "source": "B-项目总台账.md",
            "detail": detail,
            "approvable": True,
        })
    return items


def main():
    cron = read_cron()
    approvals = read_tasks_md() + read_ledger()
    # 去重
    seen, ap = set(), []
    for it in approvals:
        if it["id"] not in seen:
            seen.add(it["id"])
            ap.append(it)
    payload = {
        "generated_at": datetime.now(CST).isoformat(timespec="seconds"),
        "counts": {"cron_tasks": len(cron), "approvables": len(ap)},
        "approvables": ap,
        "cron_tasks": cron,
    }
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"采集完成: 审批项 {len(ap)} 条, cron 任务 {len(cron)} 条 -> {OUT}")
    for it in ap[:12]:
        print(f"  [审批] {it['id']}  {it['title'][:60]}  ({it['source']})")
    for it in cron[:6]:
        print(f"  [任务] {it['title'][:40]}  状态={it['status']}")


if __name__ == "__main__":
    main()
