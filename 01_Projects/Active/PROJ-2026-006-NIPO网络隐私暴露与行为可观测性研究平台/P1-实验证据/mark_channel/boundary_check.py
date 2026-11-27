#!/usr/bin/env python3
"""NIPO P1 · 标记通道边界验证（黑盒 HTTP 请求）。

启动一个临时接收端，依次发送被拒绝的请求（错误 token / 未授权设备 / 非白名单事件类型 /
错误 schema / 缺字段），再发一条合法标记，核对：
  - 5 条非法请求全部被拒（401/403/400），未落盘；
  - 1 条合法请求被接受并落盘；
证明"授权设备 + 虚构凭据 + 显式主动上报"是代码里 enforced 的，不是文档里的口号。

仅使用 Python 3 标准库；所有产物写在 mark_channel/ 内。
"""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = 8767
TOKEN = "NIPO-FICTIONAL-DEMO-TOKEN-0001"
OUT = os.path.join(HERE, "boundary_received.jsonl")
LOG = os.path.join(HERE, "boundary_receiver.log")

BASE = {
    "schema": "nipo.mark.v1",
    "mark_id": "MK-BOUNDARY-0001",
    "experiment_id": "NIPO-P1-EXP-001",
    "device_alias": "TEST-TERM-01",
    "ts_terminal": 1785000001.0,
    "event_type": "dns_lookup",
    "label": "边界验证用虚构标记",
}


def send(obj, token=TOKEN, mark_id=None):
    o = dict(obj)
    if mark_id:
        o["mark_id"] = mark_id
    data = json.dumps(o, ensure_ascii=False, sort_keys=True).encode("utf-8")
    req = urllib.request.Request(
        "http://127.0.0.1:%d/mark" % PORT, data=data, method="POST",
        headers={"Content-Type": "application/json", "X-NIPO-Mark-Token": token},
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode("utf-8"))


def wait_ready():
    for _ in range(200):
        try:
            urllib.request.urlopen("http://127.0.0.1:%d/health" % PORT, timeout=0.5).read()
            return True
        except Exception:
            time.sleep(0.05)
    return False


def case(name, obj, token, expect_code, expect_reason, mark_id):
    code, body = send(obj, token=token, mark_id=mark_id)
    reason = body.get("reason", body.get("status"))
    ok = (code == expect_code and reason == expect_reason)
    print("  [%s] %s -> HTTP %d %s (期望 %d %s)" % (
        "通过" if ok else "失败", name, code, reason, expect_code, expect_reason))
    return ok


def main():
    for p in (OUT, LOG):
        with open(p, "w", encoding="utf-8"):
            pass
    proc = subprocess.Popen(
        [sys.executable, os.path.join(HERE, "mark_receiver.py"),
         "--port", str(PORT), "--max-marks", "1", "--out", OUT],
        stdout=subprocess.DEVNULL, stderr=open(LOG, "w", encoding="utf-8"),
    )
    try:
        if not wait_ready():
            raise SystemExit("临时接收端未就绪")
        print("边界验证：5 条非法请求 + 1 条合法请求")
        results = [
            case("错误 token", BASE, "WRONG-FICTIONAL-TOKEN", 401, "token_rejected", "MK-B-01"),
            case("未授权设备", {**BASE, "device_alias": "UNAUTHORIZED-DEVICE"}, TOKEN,
                 403, "device_not_authorized", "MK-B-02"),
            case("非白名单事件类型", {**BASE, "event_type": "covert_screenshot"}, TOKEN,
                 400, "event_type_not_allowed", "MK-B-03"),
            case("schema 不匹配", {**BASE, "schema": "nipo.mark.v999"}, TOKEN,
                 400, "schema_mismatch", "MK-B-04"),
            case("缺必填字段", {k: v for k, v in BASE.items() if k != "label"}, TOKEN,
                 400, "missing_fields", "MK-B-05"),
            case("合法标记", BASE, TOKEN, 200, "ok", "MK-B-06"),
        ]
        proc.wait(timeout=10)
        with open(OUT, "r", encoding="utf-8") as f:
            lines = [ln for ln in f if ln.strip()]
        print("落盘核对：%d 条（期望 1 条，且 mark_id=MK-B-06）" % len(lines))
        landed_ok = len(lines) == 1 and json.loads(lines[0])["mark_id"] == "MK-B-06"
        all_ok = all(results) and landed_ok
        print("边界验证结论：%s" % ("全部通过" if all_ok else "存在失败项"))
        return 0 if all_ok else 1
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=5)


if __name__ == "__main__":
    sys.exit(main())
