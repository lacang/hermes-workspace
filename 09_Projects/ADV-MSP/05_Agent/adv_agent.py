#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ADV-MSP Mac 执行代理 v1。

单文件、Python 3.9 可用（严禁 3.10+ 语法）。
按 接口契约_v1.md 实现：JSON over stdin/stdout，一个请求一个响应。

模式：
  python3 adv_agent.py --once               # 从 stdin 读请求，stdout 写响应
  python3 adv_agent.py --serve --queue DIR  # 轮询 DIR/*.req.json，写 *.res.json
"""
import argparse
import datetime
import glob
import hashlib
import json
import os
import platform
import re
import shutil
import socket
import subprocess
import sys
import time

HOST = "mac"

# 错误码（契约只显式命名 E_NO_CONFIRM，其余为一致性补充）
ERR_BAD_REQUEST = "E_BAD_REQUEST"
ERR_UNKNOWN_OP = "E_UNKNOWN_OP"
ERR_BAD_ARGS = "E_BAD_ARGS"
ERR_NO_CONFIRM = "E_NO_CONFIRM"
ERR_NOT_IMPLEMENTED = "E_NOT_IMPLEMENTED"
ERR_CMD_FAILED = "E_CMD_FAILED"
ERR_TIMEOUT = "E_TIMEOUT"
ERR_INTERNAL = "E_INTERNAL"

TAIL_CHARS = 4000  # stdout_tail / stderr_tail 上限字符数

# run_allowlisted 白名单（写死，不接受请求扩展）。name -> 固定 argv。
# 禁止 rm / dd / erase_flash / write_flash 及任何 shell 元字符拼接。
ALLOWLISTED = {
    "sw_vers": ["sw_vers"],
    "df -h": ["df", "-h"],
    "uname -m": ["uname", "-m"],
    "system_profiler SPUSBDataType": ["system_profiler", "SPUSBDataType"],
    "ls /dev/cu.*": None,  # 特殊：运行时用 glob 展开，不走 shell
    "python3 -V": ["python3", "-V"],
    "esptool.py version": ["esptool.py", "version"],
}


class OpError(Exception):
    """op 执行失败。result 可携带诊断数据（如 exit_code / 尾部）。"""

    def __init__(self, code, message, result=None):
        super(OpError, self).__init__(message)
        self.code = code
        self.message = message
        self.result = result


class OpResult(object):
    def __init__(self, data, truncated=False):
        self.data = data
        self.truncated = truncated


# ---------------------------------------------------------------- 工具函数

def _now_iso():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def _tail(text, chars):
    text = text or ""
    if len(text) <= chars:
        return text, False
    return text[-chars:], True


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def make_response(request_id, op, ok, result, error, started_at, duration_ms,
                  truncated=False):
    return {
        "request_id": request_id,
        "ok": ok,
        "op": op,
        "started_at": started_at,
        "duration_ms": duration_ms,
        "host": HOST,
        "result": result,
        "error": error,
        "truncated": truncated,
    }


# ---------------------------------------------------------------- op 实现

def op_ping(args, timeout_s):
    uptime_s = None
    try:
        p = subprocess.run(["sysctl", "-n", "kern.boottime"],
                           capture_output=True, text=True, timeout=10)
        if p.returncode == 0:
            m = re.search(r"sec\s*=\s*(\d+)", p.stdout)
            if m:
                uptime_s = int(time.time()) - int(m.group(1))
    except Exception:
        uptime_s = None
    return OpResult({
        "hostname": socket.gethostname(),
        "macos_version": platform.mac_ver()[0] or None,
        "arch": platform.machine(),
        "uptime_s": uptime_s,
    })


def _describe_cu(path):
    name = os.path.basename(path)
    low = name.lower()
    if low.startswith("cu.usbmodem") or low.startswith("cu.usbserial"):
        return "USB serial device"
    if "bluetooth" in low:
        return "Bluetooth"
    if "bose" in low or "soundlink" in low:
        return "Bluetooth speaker"
    return name


def op_port_list(args, timeout_s):
    devices = []
    for path in sorted(glob.glob("/dev/cu.*")):
        devices.append({"device": path, "description": _describe_cu(path)})
    return OpResult(devices)


def _parse_esptool_version(stdout):
    lines = [l.strip() for l in (stdout or "").splitlines() if l.strip()]
    for l in lines:
        if re.match(r"^\d+(\.\d+)+$", l):
            return l
    return lines[-1] if lines else (stdout or "").strip()


def _resolve_esptool_path(cmd):
    if len(cmd) >= 2 and cmd[0] == "python3" and cmd[1] == "-m":
        try:
            p = subprocess.run(
                ["python3", "-c", "import esptool; print(esptool.__file__)"],
                capture_output=True, text=True, timeout=10)
            if p.returncode == 0 and p.stdout.strip():
                return p.stdout.strip()
        except Exception:
            pass
        return "python3 -m esptool"
    return shutil.which(cmd[0]) or cmd[0]


def op_esptool_version(args, timeout_s):
    candidates = [
        ["esptool.py", "version"],
        ["esptool", "version"],
        ["python3", "-m", "esptool", "version"],
    ]
    last_err = ""
    for cmd in candidates:
        try:
            p = subprocess.run(cmd, capture_output=True, text=True,
                               timeout=timeout_s)
        except FileNotFoundError:
            last_err = "command not found: %s" % cmd[0]
            continue
        except subprocess.TimeoutExpired:
            raise OpError(ERR_TIMEOUT, "esptool version 超时（>%ds）" % timeout_s)
        if p.returncode == 0:
            return OpResult({
                "version": _parse_esptool_version(p.stdout),
                "path": _resolve_esptool_path(cmd),
            })
        last_err = (p.stderr or "").strip() or (p.stdout or "").strip()
    raise OpError(ERR_CMD_FAILED,
                  "esptool 不可用：%s" % (last_err or "not found"))


def op_file_sha256(args, timeout_s):
    path = args.get("path")
    if not isinstance(path, str) or not path:
        raise OpError(ERR_BAD_ARGS, "file_sha256 需要字符串 path")
    if not os.path.exists(path):
        raise OpError(ERR_CMD_FAILED, "文件不存在: %s" % path)
    if not os.path.isfile(path):
        raise OpError(ERR_CMD_FAILED, "不是常规文件: %s" % path)
    h = hashlib.sha256()
    size = 0
    try:
        with open(path, "rb") as f:
            while True:
                chunk = f.read(1024 * 1024)
                if not chunk:
                    break
                h.update(chunk)
                size += len(chunk)
    except Exception as e:
        raise OpError(ERR_CMD_FAILED, "读取失败 %s: %s" % (path, e))
    return OpResult({"sha256": h.hexdigest(), "bytes": size})


def op_run_allowlisted(args, timeout_s):
    name = args.get("name")
    if not isinstance(name, str) or not name:
        raise OpError(ERR_BAD_ARGS, "run_allowlisted 需要白名单里的 name")
    if name not in ALLOWLISTED:
        raise OpError(ERR_BAD_ARGS, "name 不在白名单: %s" % name)
    if name == "ls /dev/cu.*":
        matches = sorted(glob.glob("/dev/cu.*"))
        argv = ["ls"] + matches if matches else ["ls", "/dev/cu.*"]
    else:
        argv = list(ALLOWLISTED[name])
    try:
        p = subprocess.run(argv, capture_output=True, text=True,
                           timeout=timeout_s)
    except FileNotFoundError:
        result = {"exit_code": 127, "stdout_tail": "",
                  "stderr_tail": "command not found: %s" % argv[0]}
        raise OpError(ERR_CMD_FAILED, "command not found: %s" % argv[0],
                      result=result)
    except subprocess.TimeoutExpired:
        raise OpError(ERR_TIMEOUT, "命令超时（>%ds）: %s" % (timeout_s, argv[0]))
    out_tail, out_trunc = _tail(p.stdout, TAIL_CHARS)
    err_tail, err_trunc = _tail(p.stderr, TAIL_CHARS)
    result = {"exit_code": p.returncode, "stdout_tail": out_tail,
              "stderr_tail": err_tail}
    truncated = out_trunc or err_trunc
    if p.returncode != 0:
        raise OpError(ERR_CMD_FAILED,
                      "退出码 %d: %s" % (p.returncode, err_tail or out_tail),
                      result=result)
    return OpResult(result, truncated)


def op_serial_read(args, timeout_s):
    port = args.get("port")
    seconds = args.get("seconds", 5)
    baud = args.get("baud", 115200)
    if not isinstance(port, str) or not port:
        raise OpError(ERR_BAD_ARGS, "serial_read 需要字符串 port")
    if not _is_int(seconds) or seconds <= 0:
        raise OpError(ERR_BAD_ARGS, "seconds 必须是正整数")
    if not _is_int(baud) or baud <= 0:
        raise OpError(ERR_BAD_ARGS, "baud 必须是正整数")
    if seconds > timeout_s:
        seconds = timeout_s
    try:
        import serial  # noqa: F401
    except ImportError:
        raise OpError(ERR_NOT_IMPLEMENTED, "pyserial 未安装，无法串口读取")
    try:
        # 关键：ESP32-S3 原生 USB-Serial-JTAG 在 pyserial 默认拉 DTR/RTS 时
        # 会被拽进 download 模式（boot:0x23），应用层日志全无。
        # 用不驱动引脚的方式打开，只读，不复位。
        ser = serial.Serial()
        ser.port = port
        ser.baudrate = baud
        ser.timeout = 1
        ser.dtr = None  # type: ignore[assignment]
        ser.rts = None  # type: ignore[assignment]
        ser.open()
    except Exception as e:
        raise OpError(ERR_CMD_FAILED, "打开串口失败 %s: %s" % (port, e))
    lines = []
    contains_boot = False
    try:
        deadline = time.time() + seconds
        while time.time() < deadline:
            raw = ser.readline()
            if raw:
                s = raw.decode("utf-8", errors="replace").rstrip("\r\n")
                if s:
                    lines.append(s)
                    if "boot" in s.lower():
                        contains_boot = True
    finally:
        try:
            ser.close()
        except Exception:
            pass
    return OpResult({"lines": lines, "contains_boot": contains_boot})


def op_flash(args, timeout_s):
    token = args.get("confirm_token")
    if not isinstance(token, str) or not token.strip():
        raise OpError(ERR_NO_CONFIRM,
                      "flash 需要 confirm_token（由调用方人工批准后下发）")
    # 骨架：即使带 token，本期也绝不真正写 Flash
    raise OpError(ERR_NOT_IMPLEMENTED,
                  "flash 为骨架，本期禁止真正写 Flash；已校验 token 但拒绝执行")


HANDLERS = {
    "ping": op_ping,
    "port_list": op_port_list,
    "esptool_version": op_esptool_version,
    "file_sha256": op_file_sha256,
    "run_allowlisted": op_run_allowlisted,
    "serial_read": op_serial_read,
    "flash": op_flash,
}


# ---------------------------------------------------------------- 分派

def dispatch(req):
    if not isinstance(req, dict):
        return make_response(None, None, False, None,
                             {"code": ERR_BAD_REQUEST,
                              "message": "请求必须是 JSON 对象"},
                             _now_iso(), 0, False)
    op = req.get("op")
    request_id = req.get("request_id")
    if not isinstance(op, str) or not op:
        return make_response(request_id, op, False, None,
                             {"code": ERR_BAD_REQUEST, "message": "缺少 op"},
                             _now_iso(), 0, False)
    args = req.get("args")
    if args is None:
        args = {}
    if not isinstance(args, dict):
        return make_response(request_id, op, False, None,
                             {"code": ERR_BAD_ARGS, "message": "args 必须是对象"},
                             _now_iso(), 0, False)
    timeout_s = req.get("timeout_s", 60)
    if not _is_int(timeout_s) or timeout_s <= 0:
        return make_response(request_id, op, False, None,
                             {"code": ERR_BAD_ARGS,
                              "message": "timeout_s 必须是正整数"},
                             _now_iso(), 0, False)
    handler = HANDLERS.get(op)
    if handler is None:
        return make_response(request_id, op, False, None,
                             {"code": ERR_UNKNOWN_OP,
                              "message": "未知 op: %s" % op},
                             _now_iso(), 0, False)
    started_at = _now_iso()
    started = time.time()
    try:
        res = handler(args, timeout_s)
    except OpError as e:
        return make_response(request_id, op, False, e.result,
                             {"code": e.code, "message": e.message},
                             started_at, _elapsed_ms(started), False)
    except Exception as e:  # 兜底：任何未预期异常都如实上报
        return make_response(request_id, op, False, None,
                             {"code": ERR_INTERNAL,
                              "message": "内部错误: %s" % e},
                             started_at, _elapsed_ms(started), False)
    return make_response(request_id, op, True, res.data, None, started_at,
                         _elapsed_ms(started), res.truncated)


def _elapsed_ms(started):
    return int(round((time.time() - started) * 1000))


# ---------------------------------------------------------------- 模式入口

def run_once():
    raw = sys.stdin.read()
    try:
        req = json.loads(raw)
    except ValueError as e:
        resp = make_response(None, None, False, None,
                             {"code": ERR_BAD_REQUEST,
                              "message": "非法 JSON: %s" % e},
                             _now_iso(), 0, False)
    else:
        resp = dispatch(req)
    sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")


def run_serve(queue_dir, poll_interval=1.0):
    os.makedirs(queue_dir, exist_ok=True)
    while True:
        try:
            req_paths = sorted(glob.glob(os.path.join(queue_dir, "*.req.json")))
            for req_path in req_paths:
                try:
                    with open(req_path, "r", encoding="utf-8") as f:
                        req = json.load(f)
                    resp = dispatch(req)
                    base = req_path[:-len(".req.json")]
                    res_path = base + ".res.json"
                    tmp = res_path + ".tmp"
                    with open(tmp, "w", encoding="utf-8") as f:
                        json.dump(resp, f, ensure_ascii=False)
                    os.replace(tmp, res_path)
                    os.rename(req_path, req_path + ".done")
                except Exception as e:
                    sys.stderr.write("serve error on %s: %s\n" % (req_path, e))
        except KeyboardInterrupt:
            break
        time.sleep(poll_interval)


def main(argv):
    parser = argparse.ArgumentParser(prog="adv_agent.py")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--once", action="store_true",
                       help="stdin 读请求，stdout 写响应，然后退出")
    group.add_argument("--serve", action="store_true",
                       help="轮询任务目录")
    parser.add_argument("--queue", help="serve 模式的任务目录")
    ns = parser.parse_args(argv)
    if ns.once:
        run_once()
    else:
        if not ns.queue:
            parser.error("--serve 需要 --queue <dir>")
        run_serve(ns.queue)


if __name__ == "__main__":
    main(sys.argv[1:])
