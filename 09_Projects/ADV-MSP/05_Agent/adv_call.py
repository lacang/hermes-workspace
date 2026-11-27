#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Hermes 侧调用封装：python3 adv_call.py <op> [--arg k=v ...]

把请求经 ssh 送到 Mac 上的 adv_agent.py，回显 JSON 响应。
退出码：响应 ok=true 时 0，否则 1。

示例：
  python3 adv_call.py ping
  python3 adv_call.py file_sha256 --arg path=/etc/hosts
  python3 adv_call.py run_allowlisted --arg name=sw_vers
  echo '{"op":"ping",...}' | python3 adv_call.py --raw
"""
import argparse
import json
import subprocess
import sys
import uuid

SSH_CONFIG = "/opt/data/.ssh/config"
SSH_HOST = "mac"
REMOTE_AGENT = "~/adv-msp/adv_agent.py"


def _coerce(v):
    """把 --arg 的值尽量还原成 JSON 标量；还原不了就当字符串。"""
    try:
        return json.loads(v)
    except (ValueError, TypeError):
        return v


def build_request(op, kvs, timeout_s):
    args = {}
    for kv in kvs:
        if "=" not in kv:
            raise SystemExit("--arg 必须是 k=v 形式，收到: %r" % kv)
        k, v = kv.split("=", 1)
        args[k] = _coerce(v)
    return {
        "op": op,
        "args": args,
        "timeout_s": timeout_s,
        "request_id": str(uuid.uuid4()),
    }


def call(req):
    payload = json.dumps(req, ensure_ascii=False)
    cmd = ["ssh", "-F", SSH_CONFIG, SSH_HOST, "python3", REMOTE_AGENT, "--once"]
    p = subprocess.run(cmd, input=payload.encode("utf-8"), capture_output=True)
    if p.returncode != 0:
        sys.stderr.write("ssh 调用失败（exit=%d）\n" % p.returncode)
        if p.stderr:
            sys.stderr.write(p.stderr.decode("utf-8", errors="replace"))
        raise SystemExit(2)
    out = p.stdout.decode("utf-8", errors="replace").strip()
    try:
        resp = json.loads(out)
    except ValueError:
        sys.stderr.write("响应不是合法 JSON：\n%s\n" % out)
        raise SystemExit(2)
    return resp


def main(argv):
    parser = argparse.ArgumentParser(prog="adv_call.py")
    parser.add_argument("op")
    parser.add_argument("--arg", action="append", default=[],
                        help="k=v，可重复传多个")
    parser.add_argument("--timeout-s", type=int, default=60)
    parser.add_argument("--raw", action="store_true",
                        help="忽略 op/--arg，直接读 stdin 作为完整请求 JSON")
    ns = parser.parse_args(argv)

    if ns.raw:
        try:
            req = json.load(sys.stdin)
        except ValueError as e:
            raise SystemExit("stdin 不是合法 JSON: %s" % e)
    else:
        req = build_request(ns.op, ns.arg, ns.timeout_s)

    resp = call(req)
    print(json.dumps(resp, ensure_ascii=False, indent=2))
    sys.exit(0 if resp.get("ok") else 1)


if __name__ == "__main__":
    main(sys.argv[1:])
