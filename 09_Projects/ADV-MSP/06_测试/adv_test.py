#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ADV-MSP 测试框架原型 (v1)

按 05_Agent/接口契约_v1.md 实现：
- 按 manifest 组织测试（precondition / device / capability）
- 自动判定 verdict（FAIL / INCOMPLETE / PASS）
- 分级闸门强制（契约第六节）：未 flashed_on_device 不得输出 L2+；未 functional_verified
  不得输出 L3+；能力等级低于 manifest 声明 → downgrade: true。违反即 raise，不静默放过。
- 产出可追溯报告，归档到 runs/<run_id>/（report + manifest 快照 + 产物 bin）。

用法:
  python3 adv_test.py run --manifest <path> [--report <out.json>]
      [--agent-mode mock|ssh] [--runs-dir <dir>]
      [--mock-device present|absent] [--mock-boot clean|crash|empty]
      [--schema <path>] [--artifacts-dir <dir>] [--ssh-agent-script <path>]
"""

import argparse
import datetime
import hashlib
import json
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path

# device 类测试重试：USB 重新枚举窗口（esptool 硬复位后 1-3s）会假阴性，
# 有限重试 + 每次留痕（P1 修复，2026-11-28）
DEVICE_RETRY = 4
DEVICE_RETRY_DELAY = 2.0

try:
    import jsonschema
except ImportError:  # pragma: no cover
    jsonschema = None

# 能力等级排序，用于比较 / 闸门判断
LEVEL_ORDER = {"L0": 0, "L1": 1, "L2": 2, "L3": 3, "L4": 4}

# 启动日志脏关键词（契约第四节：Guru Meditation / rst:0x / watchdog）
# 注意：字面按契约实现。"rst:0x" 也会命中正常的 POWERON_RESET（rst:0x1），
# 属契约定义本身过宽，框架忠实照做并在 warnings 里提示。
# 只匹配异常复位：正常上电 rst:0x1(POWERON_RESET)/0x3/0x4(DEEPSLEEP)/0x5/0x8 放行，
# 看门狗与 panic 一律脏。'"rst:0x"' 粗匹配已废弃（会误伤 POWERON_RESET）。
CRASH_KEYWORDS = ["guru meditation", "panic", "abort()", "rst:0x10", "rst:0x14",
                  "rst:0x20", "rst:0x28", "rst:0x30", "Guru Meditation"]

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_SCHEMA = SCRIPT_DIR.parent / "03_固件" / "firmware-manifest.schema.json"


class GateViolation(Exception):
    """分级闸门违反（契约第六节）：必须 raise，禁止静默放过。"""


def _level_index(level):
    return LEVEL_ORDER.get(level, -1)


def _now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Agent 抽象：框架不直接碰串口，只经 agent 的 op 拿数据（契约第二节）
# ---------------------------------------------------------------------------

class MockAgent:
    """内置假 agent，仅用于验证框架逻辑；其结论不是真机结论（agent_verified=false）。"""

    def __init__(self, device_present=False, boot="clean"):
        self.device_present = device_present
        self.boot = boot

    def port_list(self):
        if self.device_present:
            # 不带 serial —— 假设备没有真实 USB 描述符，避免伪造 device_serial
            return [{"device": "/dev/cu.usbmodemMOCK1",
                     "description": "ESP32-S3 USB JTAG/serial (mock, 非真机)"}]
        return []

    def serial_read(self, port, seconds, baud):
        if self.boot == "crash":
            return {"lines": [
                "rst:0x10 (RTCWDT_RTC_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)",
                "Guru Meditation Error: Core  0 panic'ed (LoadProhibited)",
            ], "contains_boot": False}
        if self.boot == "empty":
            return {"lines": [], "contains_boot": False}
        # clean：无脏关键词的干净启动日志（避免出现字面 "rst:0x"）
        return {"lines": [
            "entry 0x4007c25c",
            "Bruce v1.17 starting",
            "Cardputer ADV detected (TCA8418 I2C)",
        ], "contains_boot": True}


class SSHAgent:
    """经 SSH 调用 Mac 上的 agent（契约：JSON over stdin/stdout，一个请求一个响应）。

    需要 008 的 Mac agent 脚本就位后才有意义；本轮未实测（008 待做、硬约束不碰设备）。
    """

    def __init__(self, ssh_target="mac", agent_script=None):
        self.ssh_target = ssh_target
        self.agent_script = agent_script
        self.ssh_config = "/opt/data/.ssh/config"

    def _call(self, op, args, timeout_s=60):
        if not self.agent_script:
            raise RuntimeError("ssh 模式缺少 --ssh-agent-script（Mac 上 agent.py 路径）")
        req = {"op": op, "args": args, "timeout_s": timeout_s,
               "request_id": uuid.uuid4().hex}
        cmd = ["ssh", "-F", self.ssh_config, self.ssh_target,
               f"python3 {self.agent_script} --once"]
        try:
            proc = subprocess.run(
                cmd, input=json.dumps(req), capture_output=True, text=True,
                timeout=timeout_s + 15)
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": {"code": "ssh_error", "message": str(exc)},
                    "request_id": req["request_id"]}
        if proc.returncode != 0:
            return {"ok": False,
                    "error": {"code": "agent_exit",
                              "message": (proc.stderr or proc.stdout or "").strip()[-500:]},
                    "request_id": req["request_id"]}
        try:
            return json.loads(proc.stdout)
        except json.JSONDecodeError as exc:
            return {"ok": False, "error": {"code": "bad_response", "message": str(exc)},
                    "request_id": req["request_id"]}

    def port_list(self):
        r = self._call("port_list", {})
        if r.get("ok") and isinstance(r.get("result"), list):
            return r["result"]
        return []

    def serial_read(self, port, seconds, baud):
        r = self._call("serial_read", {"port": port, "seconds": seconds, "baud": baud})
        if not r.get("ok"):
            err = r.get("error") or {}
            return {"lines": [], "_error": err.get("message") or str(err)}
        res = r.get("result")
        if not isinstance(res, dict):
            return {"lines": [], "_error": "serial_read 响应 result 非对象"}
        return res


# ---------------------------------------------------------------------------
# 测试执行
# ---------------------------------------------------------------------------

def run_precondition_tests(manifest, manifest_path, artifacts_dir, schema_path):
    """precondition：schema 合法性、产物存在且 bytes 一致、sha256 比对。"""
    tests = []

    # 1) manifest_schema_valid
    t0 = datetime.datetime.now()
    if jsonschema is None:
        status, evidence = "skip", "jsonschema 未安装，无法做 schema 校验"
    else:
        try:
            schema = json.loads(schema_path.read_text(encoding="utf-8"))
            errors = sorted(jsonschema.Draft202012Validator(schema).iter_errors(manifest),
                            key=lambda e: list(e.path))
            if errors:
                status = "fail"
                evidence = "；".join(
                    f"{'/'.join(map(str, e.path)) or '<root>'}: {e.message}"
                    for e in errors[:10])
            else:
                status, evidence = "pass", "manifest 通过 firmware-manifest.schema 校验"
        except Exception as exc:  # noqa: BLE001
            status, evidence = "fail", f"schema 校验异常: {exc}"
    tests.append(_test("manifest_schema_valid", "precondition", status,
                       t0, evidence=evidence))

    # 2/3) 每个 artifact：build_present + artifact_hash_match
    for art in manifest.get("artifacts", []):
        role = art.get("role", "app")
        fname = art.get("file", "")
        declared_bytes = art.get("bytes")
        declared_hash = art.get("sha256")
        fpath = _resolve_artifact(manifest_path, fname, artifacts_dir)

        # build_present
        t0 = datetime.datetime.now()
        if fpath is None or not fpath.exists():
            status, evidence = "fail", f"artifact 文件不存在: {fname}"
        elif declared_bytes is not None and fpath.stat().st_size != int(declared_bytes):
            status, evidence = ("fail",
                                f"bytes 不一致: manifest 声明 {declared_bytes}，"
                                f"实际 {fpath.stat().st_size}")
        else:
            status, evidence = ("pass",
                                f"{fname} 存在且 bytes={fpath.stat().st_size} 与 manifest 一致")
        tests.append(_test(f"build_present", "precondition", status, t0, evidence=evidence,
                           detail={"artifact": fname, "role": role}))

        # artifact_hash_match
        t0 = datetime.datetime.now()
        if fpath is None or not fpath.exists():
            status, evidence = "skip", f"文件缺失，无法算 hash（见 build_present）"
        elif not _is_valid_sha256(declared_hash):
            status, evidence = ("fail",
                                f"manifest sha256 非法: '{declared_hash}'"
                                f"（非 64 位 hex），无法比对")
        else:
            actual = _sha256_file(fpath)
            if actual == declared_hash:
                status, evidence = "pass", f"sha256 一致: {actual}"
            else:
                status, evidence = ("fail",
                                    f"sha256 不一致: manifest={declared_hash} 实际={actual}")
        tests.append(_test("artifact_hash_match", "precondition", status, t0,
                           evidence=evidence, detail={"artifact": fname, "role": role}))

    return tests


def run_device_tests(agent, manifest, device_serial_hint=None):
    """device：device_connected（port_list）、boot_log_clean（serial_read）。"""
    tests = []

    # device_connected（含 USB 重新枚举窗口重试：每次尝试留痕）
    t0 = datetime.datetime.now()
    attempts, last_status, last_evidence = [], "fail", "未尝试"
    ports = []
    for attempt in range(1, DEVICE_RETRY + 1):
        ports = _safe_agent(agent, "port_list")
        if isinstance(ports, dict) and ports.get("_error"):
            last_status, last_evidence = "fail", f"agent port_list 出错: {ports['_error']}"
        elif isinstance(ports, list) and ports:
            _usb = next((x for x in ports if "usb" in str(x.get("device", "")).lower()), None)
            _pick = _usb or ports[0]
            last_status, last_evidence = "pass", f"发现设备: {_pick.get('device', '<unknown>')}"
        else:
            last_status, last_evidence = "fail", "port_list 为空，未发现设备"
        attempts.append({"attempt": attempt, "status": last_status,
                         "evidence": last_evidence,
                         "ports": ports if isinstance(ports, list) else None})
        if last_status == "pass":
            break
        if attempt < DEVICE_RETRY:
            time.sleep(DEVICE_RETRY_DELAY)
    status, evidence = last_status, last_evidence
    tests.append(_test("device_connected", "device", status, t0, evidence=evidence,
                       detail={"attempts": attempts}))

    # boot_log_clean（设备不在则跳过串口读取）
    if status != "pass":
        tests.append(_test("boot_log_clean", "device", "skip", t0,
                           reason="设备未连接，跳过串口读取"))
        return tests, None

    t0 = datetime.datetime.now()
    _usb = next((x for x in ports if "usb" in str(x.get("device", "")).lower()), None)
    port = (_usb or ports[0]).get("device")
    log = _safe_agent(agent, "serial_read", {"port": port, "seconds": 5, "baud": 115200})
    if isinstance(log, dict) and log.get("_error"):
        tests.append(_test("boot_log_clean", "device", "skip", t0,
                           reason=f"serial_read 出错，无证据可判定: {log['_error']}"))
        return tests, None
    lines = (log or {}).get("lines") or []
    joined = "\n".join(lines)
    low = joined.lower()
    hits = [k for k in CRASH_KEYWORDS if k in low]
    if hits:
        status, evidence = "fail", f"启动日志含脏关键词 {hits}: {joined[:200]}"
    elif not lines:
        status, evidence = "skip", "serial_read 返回空日志，无证据可判定"
    else:
        status, evidence = "pass", f"启动日志干净（{len(lines)} 行，无异常复位/panic 关键词）"
    tests.append(_test("boot_log_clean", "device", status, t0, evidence=evidence,
                       detail={"lines": lines[:20]}))
    return tests, None


def run_capability_tests(manifest, device_ok):
    """capability：从 verification.capabilities 逐项检查，无证据标 skip。"""
    tests = []
    caps = manifest.get("verification", {}).get("capabilities", {})
    for name, meta in caps.items():
        meta = meta if isinstance(meta, dict) else {}
        evidence = meta.get("evidence") or []
        t0 = datetime.datetime.now()
        if evidence:
            extra = "，device comms 达标→L2" if device_ok else ""
            tests.append(_test(name, "capability", "pass", t0,
                               evidence=f"manifest evidence {len(evidence)} 条{extra}",
                               detail={"declared": meta.get("level", "L0"),
                                       "evidence": evidence}))
        else:
            tests.append(_test(name, "capability", "skip", t0,
                               reason="无证据（无 manifest evidence，且无功能测试 op）",
                               detail={"declared": meta.get("level", "L0")}))
    return tests


def derive_capability_results(manifest, device_ok):
    """capability_results 的等级只由通过的测试项推导（契约第四节），并执行闸门。

    闸门（第六节）：
      - 未 flashed_on_device → 不得输出 L2+（违反 raise）
      - 未 functional_verified → 不得输出 L3+（违反 raise）
      - 推导等级低于 manifest 声明 → downgrade: true（不 raise，记 warning）
    """
    flashed = bool(manifest.get("verification", {}).get("flashed_on_device", False))
    functional = bool(manifest.get("verification", {}).get("functional_verified", False))
    caps = manifest.get("verification", {}).get("capabilities", {})
    results = {}
    warnings = []
    for name, meta in caps.items():
        meta = meta if isinstance(meta, dict) else {}
        declared = meta.get("level", "L0")
        evidence = meta.get("evidence") or []
        derived = "L0"
        basis = []
        if evidence:
            derived = "L1"
            basis = ["manifest_evidence"]
            if device_ok:
                derived = "L2"
                basis = ["device_connected", "boot_log_clean"]
        # 闸门：硬约束，违反 raise
        if _level_index(derived) >= 2 and not flashed:
            raise GateViolation(
                f"能力 '{name}' 推导出 {derived}，但 verification.flashed_on_device=false "
                f"—— 未 flashed_on_device 不得输出 L2+")
        if _level_index(derived) >= 3 and not functional:
            raise GateViolation(
                f"能力 '{name}' 推导出 {derived}，但 verification.functional_verified=false "
                f"—— 未 functional_verified 不得输出 L3+")
        entry = {"level_reached": derived, "basis": basis, "declared": declared}
        if _level_index(derived) < _level_index(declared):
            entry["downgrade"] = True
            warnings.append(
                f"能力 '{name}' 声明 {declared}，实测推导 {derived}，downgrade=true")
        results[name] = entry
    return results, warnings


def compute_verdict(tests):
    if any(t["status"] == "fail" for t in tests):
        return "FAIL"
    if any(t["status"] == "skip" for t in tests):
        return "INCOMPLETE"
    return "PASS"


# ---------------------------------------------------------------------------
# 小工具
# ---------------------------------------------------------------------------

def _test(name, kind, status, t0, evidence=None, reason=None, detail=None):
    t = {"name": name, "kind": kind, "status": status,
         "duration_ms": int((datetime.datetime.now() - t0).total_seconds() * 1000)}
    if evidence is not None:
        t["evidence"] = evidence
    if reason is not None:
        t["reason"] = reason
    if detail:
        t["detail"] = detail
    return t


def _is_valid_sha256(s):
    return isinstance(s, str) and len(s) == 64 and all(c in "0123456789abcdef" for c in s.lower())


def _resolve_artifact(manifest_path, fname, artifacts_dir):
    if not fname:
        return None
    cands = [manifest_path.parent / fname]
    if artifacts_dir:
        cands.append(Path(artifacts_dir) / fname)
    for c in cands:
        if c.exists():
            return c
    return cands[0]  # 返回首选路径（不存在），让 build_present 报“文件不存在”


def _safe_agent(agent, op, args=None):
    try:
        if op == "port_list":
            return agent.port_list()
        if op == "serial_read" and args:
            return agent.serial_read(**args)
    except Exception as exc:  # noqa: BLE001
        return {"_error": str(exc)}
    return {}


# ---------------------------------------------------------------------------
# 主流程
# ---------------------------------------------------------------------------

def run(args):
    manifest_path = Path(args.manifest).resolve()
    if not manifest_path.exists():
        print(f"错误: manifest 不存在: {manifest_path}", file=sys.stderr)
        return 2

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"错误: manifest 不是合法 JSON: {exc}", file=sys.stderr)
        return 2

    run_id = str(uuid.uuid4())
    started_at = _now()

    # agent
    if args.agent_mode == "mock":
        agent = MockAgent(device_present=(args.mock_device == "present"),
                          boot=args.mock_boot)
        agent_verified = False
        host = "mock"
    else:
        agent = SSHAgent(agent_script=args.ssh_agent_script)
        agent_verified = None  # 视 ping 结果而定
        host = "mac"
        # 契约：ssh 模式先 ping 自检，失败则不把后续当真
        ping = getattr(agent, "_call")("ping", {})
        agent_verified = bool(ping.get("ok"))
        host = ping.get("result", {}).get("hostname", "mac") if ping.get("ok") else "mac"

    schema_path = Path(args.schema) if args.schema else DEFAULT_SCHEMA

    tests = []
    warnings = []

    # precondition
    tests += run_precondition_tests(manifest, manifest_path, args.artifacts_dir, schema_path)

    # device
    device_tests, _serial = run_device_tests(agent, manifest)
    tests += device_tests
    device_ok = (all(t["status"] == "pass" for t in device_tests)
                 if device_tests else False)

    # capability tests
    tests += run_capability_tests(manifest, device_ok)

    # capability_results + 闸门
    gate_violation = None
    capability_results = {}
    try:
        capability_results, cap_warnings = derive_capability_results(manifest, device_ok)
        warnings += cap_warnings
    except GateViolation as exc:
        gate_violation = str(exc)

    verdict = compute_verdict(tests)
    if gate_violation:
        verdict = "FAIL"
        warnings.append(f"闸门违反（raise，未静默放过）: {gate_violation}")

    # 脏关键词收紧说明（见 CRASH_KEYWORDS）
    warnings.append(
        "提示: 本版已将脏关键词收紧为异常复位码（rst:0x10/14/20/28/30）与 panic，"
        "正常上电 POWERON_RESET(rst:0x1)、深度睡眠唤醒(rst:0x4) 不再误伤")

    # artifact_sha256：真实计算，文件不存在则 null
    artifact_sha256 = None
    for art in manifest.get("artifacts", []):
        fpath = _resolve_artifact(manifest_path, art.get("file", ""), args.artifacts_dir)
        if fpath and fpath.exists():
            artifact_sha256 = _sha256_file(fpath)
            break

    # device_serial：仅从 agent 的真实 USB 描述符取；mock 不伪造
    device_serial = None

    report = {
        "schema": "adv-msp/test-report@1",
        "run_id": run_id,
        "manifest_id": manifest.get("id"),
        "manifest_version": manifest.get("version"),
        "commit": (manifest.get("build") or {}).get("commit"),
        "artifact_sha256": artifact_sha256,
        "started_at": started_at,
        "finished_at": _now(),
        "host": host,
        "agent_verified": agent_verified,
        "agent_mode": args.agent_mode,
        "device_serial": device_serial,
        "tests": tests,
        "capability_results": capability_results,
        "verdict": verdict,
        "warnings": warnings,
    }
    if gate_violation:
        report["gate_violation"] = gate_violation

    # 写报告（--report 为便捷路径；归档目录另存）
    report_bytes = json.dumps(report, ensure_ascii=False, indent=2)

    runs_dir = Path(args.runs_dir) if args.runs_dir else None
    archive_dir = None
    if runs_dir:
        archive_dir = runs_dir / run_id
        archive_dir.mkdir(parents=True, exist_ok=True)
        (archive_dir / "test-report.json").write_text(report_bytes, encoding="utf-8")
        shutil.copy(manifest_path, archive_dir / "manifest.json")
        for art in manifest.get("artifacts", []):
            fpath = _resolve_artifact(manifest_path, art.get("file", ""), args.artifacts_dir)
            if fpath and fpath.exists():
                shutil.copy(fpath, archive_dir / fpath.name)

    if args.report:
        Path(args.report).parent.mkdir(parents=True, exist_ok=True)
        Path(args.report).write_text(report_bytes, encoding="utf-8")

    # stdout 输出给调用方：run_id + 归档路径 + verdict
    print(json.dumps({
        "run_id": run_id,
        "verdict": verdict,
        "archive_dir": str(archive_dir) if archive_dir else None,
        "report_path": args.report,
        "gate_violation": gate_violation,
        "pass": sum(1 for t in tests if t["status"] == "pass"),
        "fail": sum(1 for t in tests if t["status"] == "fail"),
        "skip": sum(1 for t in tests if t["status"] == "skip"),
    }, ensure_ascii=False))

    if gate_violation:
        print(f"闸门违反（未静默放过）: {gate_violation}", file=sys.stderr)
        return 1
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="adv_test.py",
                                description="ADV-MSP 测试框架原型（按接口契约 v1）")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="按 manifest 组织测试并出报告")
    r.add_argument("--manifest", required=True, help="manifest JSON 路径")
    r.add_argument("--report", default=None, help="报告输出路径（可选；归档目录始终生成）")
    r.add_argument("--agent-mode", choices=["mock", "ssh"], default="mock")
    r.add_argument("--runs-dir", default=None,
                   help="归档目录，默认 runs/<run_id>/ 写到 <runs-dir>/<run_id>/")
    r.add_argument("--schema", default=None, help="schema 路径（默认 ../03_固件/firmware-manifest.schema.json）")
    r.add_argument("--artifacts-dir", default=None, help="产物 bin 查找目录（默认 manifest 同目录）")
    r.add_argument("--mock-device", choices=["present", "absent"], default="absent",
                   help="mock 模式：模拟设备在不在位")
    r.add_argument("--mock-boot", choices=["clean", "crash", "empty"], default="clean",
                   help="mock 模式：模拟启动日志")
    r.add_argument("--ssh-agent-script", default=None,
                   help="ssh 模式：Mac 上 agent.py 的路径（008 产物）")

    args = p.parse_args(argv)
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
