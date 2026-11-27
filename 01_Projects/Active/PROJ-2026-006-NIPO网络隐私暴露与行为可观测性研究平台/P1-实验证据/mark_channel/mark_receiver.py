#!/usr/bin/env python3
"""NIPO P1 · 真实终端主动标记通道 —— 接收端（HTTP POST /mark）。

设计依据见同目录 README.md。仅使用 Python 3 标准库。

边界（硬性遵守项目章程）：
  - 默认只监听 127.0.0.1。真实部署须置于独立管理网，并用防火墙限定授权设备 IP。
  - 凭据 NIPO-FICTIONAL-DEMO-TOKEN-0001 是虚构演示值，不是任何真实密钥。
  - 只接受白名单 device_alias；只落盘标记对象里声明的字段，不采集 UA / 设备指纹 / 其他头。
  - 标记由授权终端显式、主动上报；接收端不主动拉取终端信息，不做隐蔽收集。
"""
import argparse
import json
import os
import sys
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Protocol, cast

SCHEMA = "nipo.mark.v1"
FICTIONAL_TOKEN = "NIPO-FICTIONAL-DEMO-TOKEN-0001"
DEFAULT_DEVICES = ("TEST-TERM-01", "TEST-TERM-02")
DEFAULT_EXP_ID = "NIPO-P1-EXP-001"
DEFAULT_EVENT_TYPES = (
    "dns_lookup", "http_get", "tls_connect", "file_upload",
    "connection_session", "media_stream", "background_sync",
    "app_heartbeat", "device_join",
)
REQUIRED_FIELDS = ("schema", "mark_id", "experiment_id", "device_alias",
                  "ts_terminal", "event_type", "label")


class CollectorLike(Protocol):
    """仅用于类型标注：Handler 实际拿到的是 Collector 实例。"""
    cfg: dict
    accepted: int
    lock: threading.Lock

    def shutdown(self) -> None: ...


def utc_iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat().replace("+00:00", "Z")


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format, *args):
        # 只打印精简访问行，避免把请求头当日志（请求头可能含无关信息）。
        sys.stderr.write("[receiver] " + (format % args) + "\n")

    def _reply(self, code: int, obj: dict):
        data = json.dumps(obj, ensure_ascii=False, sort_keys=True).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/health":
            srv = cast(CollectorLike, self.server)
            return self._reply(200, {
                "status": "ok", "schema": SCHEMA,
                "accepted": srv.accepted, "max_marks": srv.cfg["max_marks"],
            })
        return self._reply(404, {"status": "error", "reason": "not_found"})

    def do_POST(self):
        path = self.path.split("?", 1)[0]
        if path != "/mark":
            return self._reply(404, {"status": "error", "reason": "not_found"})

        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return self._reply(400, {"status": "error", "reason": "bad_content_length"})
        if length <= 0 or length > 65536:
            return self._reply(413, {"status": "error", "reason": "body_size"})

        raw = self.rfile.read(length)
        try:
            obj = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return self._reply(400, {"status": "error", "reason": "invalid_json"})
        if not isinstance(obj, dict):
            return self._reply(400, {"status": "error", "reason": "not_object"})

        cfg = cast(CollectorLike, self.server).cfg

        # 1) 虚构凭据校验（不是真实密钥，仅演示"授权通道"的形状）。
        if self.headers.get("X-NIPO-Mark-Token") != cfg["token"]:
            return self._reply(401, {"status": "error", "reason": "token_rejected"})

        # 2) 必填字段与类型校验。
        missing = [k for k in REQUIRED_FIELDS if k not in obj]
        if missing:
            return self._reply(400, {"status": "error", "reason": "missing_fields",
                                     "fields": missing})
        if obj["schema"] != SCHEMA:
            return self._reply(400, {"status": "error", "reason": "schema_mismatch"})
        if obj["experiment_id"] != cfg["experiment_id"]:
            return self._reply(400, {"status": "error", "reason": "experiment_mismatch"})
        if obj["device_alias"] not in cfg["devices"]:
            return self._reply(403, {"status": "error", "reason": "device_not_authorized"})
        if obj["event_type"] not in cfg["event_types"]:
            return self._reply(400, {"status": "error", "reason": "event_type_not_allowed"})
        if not isinstance(obj["ts_terminal"], (int, float)) or isinstance(obj["ts_terminal"], bool):
            return self._reply(400, {"status": "error", "reason": "bad_ts_terminal"})
        if not isinstance(obj["label"], str) or not obj["label"].strip():
            return self._reply(400, {"status": "error", "reason": "bad_label"})
        if not isinstance(obj["mark_id"], str) or not obj["mark_id"].strip():
            return self._reply(400, {"status": "error", "reason": "bad_mark_id"})

        # 3) 落盘：只写白名单字段 + 服务端侧接收时间/序号/来源 IP。不记录其他请求头。
        srv = cast(CollectorLike, self.server)
        ts_recv = round(time.time(), 6)
        with srv.lock:
            seq = srv.accepted + 1
            rec = {
                "schema": SCHEMA,
                "mark_id": obj["mark_id"],
                "experiment_id": obj["experiment_id"],
                "device_alias": obj["device_alias"],
                "ts_terminal": round(float(obj["ts_terminal"]), 6),
                "ts_terminal_iso": utc_iso(float(obj["ts_terminal"])),
                "event_type": obj["event_type"],
                "label": obj["label"],
                "recv_seq": seq,
                "ts_receiver": ts_recv,
                "ts_receiver_iso": utc_iso(ts_recv),
                "source_ip": self.client_address[0],
                "evidence_level": "marked",
                "produced_by": {"component": "mark_receiver.py", "scheme": "active-authorized"},
            }
            with open(cfg["out"], "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")
            srv.accepted = seq

        self._reply(200, {
            "status": "ok", "mark_id": rec["mark_id"], "recv_seq": seq,
            "ts_receiver": ts_recv,
        })
        sys.stderr.write("[receiver] 已接收 %s  %s  %s\n" % (
            rec["mark_id"], rec["event_type"], rec["label"]))

        # 演示用：收满 N 条后优雅停机（避免在 ack 之前 shutdown）。
        if cfg["max_marks"] and seq >= cfg["max_marks"]:
            threading.Timer(0.2, srv.shutdown).start()


class Collector(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, addr, cfg):
        super().__init__(addr, Handler)
        self.cfg = cfg
        self.accepted = 0
        self.lock = threading.Lock()


def build_parser():
    ap = argparse.ArgumentParser(description="NIPO 主动标记通道接收端")
    ap.add_argument("--host", default="127.0.0.1",
                    help="绑定地址，默认仅本机。真实部署须用独立管理网 + 防火墙限定授权设备")
    ap.add_argument("--port", type=int, default=8766)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                  "marks_received.jsonl"))
    ap.add_argument("--max-marks", type=int, default=0, help="收满 N 条后自动停机；0=常驻")
    ap.add_argument("--token", default=FICTIONAL_TOKEN, help="虚构演示凭据，不是真实密钥")
    ap.add_argument("--devices", default=",".join(DEFAULT_DEVICES), help="授权设备别名白名单，逗号分隔")
    ap.add_argument("--event-types", default=",".join(DEFAULT_EVENT_TYPES), help="允许的事件类型白名单")
    ap.add_argument("--experiment-id", default=DEFAULT_EXP_ID)
    return ap


def main():
    args = build_parser().parse_args()
    if args.host not in ("127.0.0.1", "localhost", "::1"):
        sys.stderr.write("[receiver] 警告：正在非本机地址监听，请确认已限定授权设备与管理网。\n")
    # 每次运行从空文件开始，保证 demo 可重复、不追加旧证据。
    with open(args.out, "w", encoding="utf-8"):
        pass
    cfg = {
        "out": os.path.abspath(args.out),
        "max_marks": args.max_marks,
        "token": args.token,
        "devices": set(d.strip() for d in args.devices.split(",") if d.strip()),
        "event_types": set(e.strip() for e in args.event_types.split(",") if e.strip()),
        "experiment_id": args.experiment_id,
    }
    srv = Collector((args.host, args.port), cfg)
    sys.stderr.write("[receiver] READY http://%s:%d/mark  schema=%s  授权设备=%s\n" % (
        args.host, args.port, SCHEMA, ",".join(sorted(cfg["devices"]))))
    try:
        srv.serve_forever(poll_interval=0.05)
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
        sys.stderr.write("[receiver] 停止，累计接收 %d 条 -> %s\n" % (srv.accepted, cfg["out"]))


if __name__ == "__main__":
    main()
