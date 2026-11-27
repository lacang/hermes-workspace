#!/usr/bin/env python3
"""NIPO P1 · 真实终端主动标记通道 —— 对齐验证。

把接收端落盘的活动标记，与 PCAP 派生的 events.jsonl 按"事件类型映射 + 时间窗近邻"
配对，估计设备与采集端之间的时钟偏移，再用中位偏移校正并复验命中率。

关键点：本脚本不读取发送端注入的偏移值；偏移估计完全来自"接收标记时间戳 - 事件起始时间"。

仅使用 Python 3 标准库。输出 alignment_result.json。
"""
import argparse
import hashlib
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_RECEIVED = os.path.join(HERE, "marks_received.jsonl")
DEFAULT_EVENTS = os.path.normpath(os.path.join(HERE, "..", "events.jsonl"))
DEFAULT_OUT = os.path.join(HERE, "alignment_result.json")

# 终端主动标记的 action 词汇 -> PCAP 派生 Event 的 event_type 词汇。
# 依据：marks.json（人工真值标记）与 events.jsonl（确定性流关联器）的实际取值。
ACTION_TO_EVENT = {
    "dns_lookup": "dns_lookup",
    "http_get": "http_session",
    "tls_connect": "tls_handshake",
    "file_upload": "bulk_upload",
}


def load_jsonl(path):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for ln, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            obj["_line"] = ln
            rows.append(obj)
    return rows


def load_events(path):
    events = []
    for row in load_jsonl(path):
        try:
            start = float(row["ts_start"])
            end = float(row["ts_end"])
        except (KeyError, ValueError, TypeError):
            continue  # 时间字段缺失/非法的事件不进入对账，计入过滤数
        actor = row.get("actor") or {}
        events.append({
            "event_id": row.get("event_id", "?"),
            "event_type": row.get("event_type", ""),
            "device_alias": actor.get("device_alias", ""),
            "ts_start": start,
            "ts_end": max(end, start),
        })
    return events


def match_pairs(marks, events, window):
    """每条标记在同类事件里找时间最近的候选；一个事件只被一条标记占用。"""
    used = set()
    pairs, unmatched = [], []
    for m in marks:
        mt = float(m["ts_terminal"])
        target = ACTION_TO_EVENT.get(m.get("event_type", ""), m.get("event_type", ""))
        cands = []
        for ev in events:
            if ev["event_type"] != target:
                continue
            if ev["device_alias"] and m.get("device_alias") and ev["device_alias"] != m["device_alias"]:
                continue
            if ev["event_id"] in used:
                continue
            delta = mt - ev["ts_start"]
            if abs(delta) <= window:
                cands.append((abs(delta), ev["event_id"], delta, ev))
        if not cands:
            unmatched.append({"mark_id": m.get("mark_id"), "event_type": m.get("event_type"),
                              "ts_terminal": mt, "reason": "no_candidate_in_window"})
            continue
        cands.sort(key=lambda x: (x[0], x[1]))
        _, _, delta, ev = cands[0]
        used.add(ev["event_id"])
        pairs.append({
            "mark_id": m.get("mark_id"),
            "mark_event_type": m.get("event_type"),
            "mapped_event_type": target,
            "event_id": ev["event_id"],
            "device_alias": m.get("device_alias"),
            "ts_terminal": mt,
            "event_ts_start": ev["ts_start"],
            "event_ts_end": ev["ts_end"],
            "delta_s": round(delta, 6),
        })
    return pairs, unmatched


def main():
    ap = argparse.ArgumentParser(description="NIPO 标记通道对齐验证")
    ap.add_argument("--received", default=DEFAULT_RECEIVED)
    ap.add_argument("--events", default=DEFAULT_EVENTS)
    ap.add_argument("--window", type=float, default=60.0,
                    help="初筛时间窗半宽（秒），需大于可能的时钟偏移")
    ap.add_argument("--tolerance", type=float, default=0.5,
                    help="校正后命中容差（秒）")
    ap.add_argument("--out", default=DEFAULT_OUT)
    args = ap.parse_args()

    marks = load_jsonl(args.received)
    events = load_events(args.events)
    if not marks:
        raise SystemExit("接收标记为空: " + args.received)
    if not events:
        raise SystemExit("可用事件为空: " + args.events)

    pairs, unmatched = match_pairs(marks, events, args.window)
    if not pairs:
        raise SystemExit("无任何标记在时间窗内匹配到同类事件；检查 --window 或事件类型映射")

    # 校正前：用原始 ts_terminal 直接判定落在事件窗内的条数（预期 0，说明确有偏移）。
    raw_hits = sum(1 for p in pairs
                   if p["event_ts_start"] - args.tolerance <= p["ts_terminal"]
                   <= p["event_ts_end"] + args.tolerance)

    deltas = [p["delta_s"] for p in pairs]
    skew = statistics.median(deltas)

    for p in pairs:
        corrected = round(p["ts_terminal"] - skew, 6)
        p["ts_corrected"] = corrected
        p["residual_s"] = round(corrected - p["event_ts_start"], 6)
        p["within_window_after_correction"] = bool(
            p["event_ts_start"] - args.tolerance <= corrected
            <= p["event_ts_end"] + args.tolerance)

    corrected_hits = sum(1 for p in pairs if p["within_window_after_correction"])

    result = {
        "schema": "nipo.alignment.v1",
        "method": "事件类型映射 + 时间窗近邻匹配 + 中位时钟偏移校正",
        "inputs": {
            "received_marks": os.path.abspath(args.received),
            "pcap_derived_events": os.path.abspath(args.events),
        },
        "search_window_s": args.window,
        "tolerance_s": args.tolerance,
        "events_total": len(events),
        "marks_total": len(marks),
        "matched_pairs": len(pairs),
        "unmatched_marks": unmatched,
        "raw_hits_before_correction": raw_hits,
        "skew_estimate_s": round(skew, 6),
        "corrected_hits": corrected_hits,
        "corrected_hit_rate": round(corrected_hits / len(marks), 6),
        "pairs": sorted(pairs, key=lambda p: p["mark_id"]),
        "injected_skew_s": None,  # 对齐脚本不读取发送端注入值；该值由 run_demo.sh 另行打印
        "note": "偏移估计完全来自接收标记与事件起始时间；残差反映会话首包相对标记时刻的亚秒级延迟。",
    }
    canonical = json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    result["sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")

    print("对齐验证：标记 %d 条 / 事件 %d 条" % (len(marks), len(events)))
    print("  初筛命中（同类 + ±%.1fs）: %d/%d" % (args.window, len(pairs), len(marks)))
    print("  校正前落在事件窗内（±%.2fs）: %d/%d" % (args.tolerance, raw_hits, len(marks)))
    print("  估计时钟偏移: %.6f s" % skew)
    print("  校正后命中: %d/%d (%.1f%%)" % (
        corrected_hits, len(marks), 100.0 * corrected_hits / len(marks)))
    for p in result["pairs"]:
        print("    %s  %-12s -> %-12s %s  残差=%+.6fs  %s" % (
            p["mark_id"], p["mark_event_type"], p["mapped_event_type"], p["event_id"],
            p["residual_s"], "命中" if p["within_window_after_correction"] else "未命中"))
    print("结果 -> %s  sha256=%s" % (args.out, result["sha256"]))
    return 0 if corrected_hits == len(marks) and not unmatched else 1


if __name__ == "__main__":
    sys.exit(main())
