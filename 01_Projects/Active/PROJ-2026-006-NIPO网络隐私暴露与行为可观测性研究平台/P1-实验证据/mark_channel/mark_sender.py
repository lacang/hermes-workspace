#!/usr/bin/env python3
"""NIPO P1 · 真实终端主动标记通道 —— 发送端（演示授权终端）。

读取已有的 P1 真值标记 P1-实验证据/marks.json，模拟"授权测试终端在发生可观测行为时
主动上报事件标记"。默认注入一个固定的设备时钟偏移（仅发送端持有，对齐脚本不读取），
用于验证"接收后按时间窗与抓包事件对齐、并估计/消除时钟偏移"的完整链路。

真实终端接入方式见 README.md 的浏览器 fetch() 片段；本脚本只是可在本地复现的最小发送端。

边界：显式主动上报、虚构凭据、只发送声明过的字段；不做任何后台/静默采集。
仅使用 Python 3 标准库。
"""
import argparse
import json
import os
import sys
import urllib.request
from datetime import datetime, timezone

SCHEMA = "nipo.mark.v1"
FICTIONAL_TOKEN = "NIPO-FICTIONAL-DEMO-TOKEN-0001"
DEFAULT_EXP_ID = "NIPO-P1-EXP-001"
DEFAULT_DEVICE = "TEST-TERM-01"
HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_MARKS = os.path.normpath(os.path.join(HERE, "..", "marks.json"))


def utc_iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat().replace("+00:00", "Z")


def load_truth_marks(path: str):
    with open(path, "r", encoding="utf-8") as f:
        doc = json.load(f)
    marks = doc.get("marks", [])
    if not marks:
        raise SystemExit("真值标记文件为空: " + path)
    return doc, marks


def build_envelopes(doc, marks, device, experiment, skew):
    exp = doc.get("experiment_id", experiment)
    out = []
    for i, m in enumerate(marks, start=1):
        t = round(float(m["ts"]) + skew, 6)
        out.append({
            "schema": SCHEMA,
            "mark_id": "MK-%s-%04d" % (exp, i),
            "experiment_id": exp,
            "device_alias": device,
            "ts_terminal": t,
            "ts_terminal_iso": utc_iso(t),
            "event_type": m["action"],
            "label": m["label"],
            "produced_by": {"component": "mark_sender.py", "scheme": "active-authorized"},
        })
    return out


def post_mark(url: str, env: dict, token: str, timeout: float):
    body = json.dumps(env, ensure_ascii=False, sort_keys=True).encode("utf-8")
    req = urllib.request.Request(
        url, data=body, method="POST",
        headers={
            "Content-Type": "application/json",
            "X-NIPO-Mark-Token": token,
            "User-Agent": "NIPO-Test-Terminal/1.0",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def main():
    ap = argparse.ArgumentParser(description="NIPO 主动标记通道发送端（演示授权终端）")
    ap.add_argument("--receiver", default="http://127.0.0.1:8766/mark")
    ap.add_argument("--token", default=FICTIONAL_TOKEN, help="虚构演示凭据，不是真实密钥")
    ap.add_argument("--device", default=DEFAULT_DEVICE)
    ap.add_argument("--experiment-id", default=DEFAULT_EXP_ID)
    ap.add_argument("--marks", default=DEFAULT_MARKS, help="真值标记 JSON（默认复用已有 marks.json）")
    ap.add_argument("--skew", type=float, default=37.5,
                    help="注入的设备时钟偏移（秒），仅发送端持有，对齐脚本不读取此值")
    ap.add_argument("--out", default=os.path.join(HERE, "marks_sent.jsonl"),
                    help="发送内容留档（审计用）")
    ap.add_argument("--timeout", type=float, default=5.0)
    args = ap.parse_args()

    doc, marks = load_truth_marks(args.marks)
    envelopes = build_envelopes(doc, marks, args.device, args.experiment_id, args.skew)

    # 留档：本次实际发送了什么（便于与接收端 JSONL 逐条对账）。
    with open(args.out, "w", encoding="utf-8") as f:
        for e in envelopes:
            f.write(json.dumps(e, ensure_ascii=False, sort_keys=True) + "\n")

    print("发送端：%d 条标记 -> %s" % (len(envelopes), args.receiver))
    ok = 0
    for e in envelopes:
        try:
            code, ack = post_mark(args.receiver, e, args.token, args.timeout)
        except Exception as exc:  # noqa: BLE001 - demo 需要把任何失败显式打印
            print("  [失败] %s  %s: %s" % (e["mark_id"], e["event_type"], exc))
            continue
        if code == 200 and ack.get("status") == "ok":
            ok += 1
            print("  [已确认] %s  %-12s ts_terminal=%.6f  recv_seq=%s  ts_receiver=%.6f" % (
                e["mark_id"], e["event_type"], e["ts_terminal"],
                ack.get("recv_seq"), ack.get("ts_receiver", 0.0)))
        else:
            print("  [被拒] %s  HTTP %s  %s" % (e["mark_id"], code, ack))
    print("发送端：成功 %d/%d 条；发送留档 -> %s" % (ok, len(envelopes), args.out))
    if ok != len(envelopes):
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
