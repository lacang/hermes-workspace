"""Hermes Evolution 隔离验证套件（只读生产，全部写入项目 .testhome）。

运行：HERMES_HOME=<项目>/.testhome PYTHONPATH=/opt/hermes /opt/hermes/.venv/bin/python scripts/isolation_tests.py
输出：<项目>/evidence/isolation_results_<timestamp>.json
"""
from __future__ import annotations

import json
import os
import sys
import traceback
from datetime import datetime
from pathlib import Path

PROJ = Path(__file__).resolve().parents[1]
HOME = PROJ / ".testhome"
HOME.mkdir(parents=True, exist_ok=True)
os.environ["HERMES_HOME"] = str(HOME)
os.environ.setdefault("PYTHONPATH", "/opt/hermes")
sys.path.insert(0, "/opt/hermes")

results = []


def case(cid, desc, fn):
    try:
        value = fn()
        results.append({"id": cid, "desc": desc, "ok": True, "value": value})
    except Exception as exc:  # noqa: BLE001 - 测试就是要记录任何异常
        results.append({
            "id": cid, "desc": desc, "ok": False,
            "error": f"{type(exc).__name__}: {exc}",
            "trace": traceback.format_exc()[-1200:],
        })


# ---- A: quick snapshot / backup_keep ----
def a_quick_snapshot():
    from hermes_cli.backup import create_quick_snapshot, _prune_quick_snapshots
    cfg = HOME / "config.yaml"
    cfg.write_text("model:\n  default: test\n", encoding="utf-8")
    (HOME / "cron").mkdir(exist_ok=True)
    (HOME / "cron" / "jobs.json").write_text('{"jobs": []}', encoding="utf-8")
    snap = create_quick_snapshot(label="TEST", hermes_home=HOME, keep=5)
    root = HOME / "state-snapshots"
    dirs = sorted(p.name for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")) if root.exists() else []
    return {"snap": snap, "dirs": dirs, "manifest": str(list((root / snap).iterdir())) if snap else []}


def a_keep5():
    from hermes_cli.backup import _prune_quick_snapshots
    root = HOME / "state-snapshots-prune-test"
    root.mkdir(parents=True, exist_ok=True)
    for i in range(1, 8):
        (root / f"20260101-00000{i}").mkdir(exist_ok=True)
    deleted = _prune_quick_snapshots(root, keep=5)
    remain = sorted(p.name for p in root.iterdir() if p.is_dir())
    return {"deleted": deleted, "remain": remain, "pass": deleted == 2 and len(remain) == 5}


# ---- B: checkpoint gate ----
def b_config_read():
    cfgp = HOME / "config.yaml"
    cfgp.write_text("compression:\n  checkpoint_required: true\n", encoding="utf-8")
    from agent.conversation_compression_checkpoint import checkpoint_required_from_config
    return {"armed_true": checkpoint_required_from_config()}
    # 注意：同进程内 load_config_readonly 可能缓存，false 分支另起进程或在 A 之前测


def b_fail_closed_no_provider():
    from types import SimpleNamespace
    from agent.conversation_compression import _pre_compress_memory_context
    from agent.conversation_compression_checkpoint import CompressionCheckpointUnavailable
    stub = SimpleNamespace(_memory_manager=None, _persist_disabled=False, _session_db=None)
    try:
        _pre_compress_memory_context(stub, [], True)
    except CompressionCheckpointUnavailable as exc:
        return {"raised": True, "message": str(exc)}
    return {"raised": False, "message": "未抛错（异常）"}


def b_capability_probe():
    from types import SimpleNamespace
    from agent.memory_manager import MemoryManager
    from agent.memory_provider import PRE_COMPRESS_CHECKPOINT_API_VERSION
    mm = object.__new__(MemoryManager)
    mm._providers = []
    legacy = SimpleNamespace(pre_compress_checkpoint_api_version=1)
    v2 = SimpleNamespace(pre_compress_checkpoint_api_version=PRE_COMPRESS_CHECKPOINT_API_VERSION)
    r = {
        "api_version": PRE_COMPRESS_CHECKPOINT_API_VERSION,
        "none": mm.supports_pre_compress_checkpoint(PRE_COMPRESS_CHECKPOINT_API_VERSION),
    }
    mm._providers = [legacy]
    r["legacy_only"] = mm.supports_pre_compress_checkpoint(PRE_COMPRESS_CHECKPOINT_API_VERSION)
    mm._providers = [v2]
    r["v2"] = mm.supports_pre_compress_checkpoint(PRE_COMPRESS_CHECKPOINT_API_VERSION)
    return r


def b_codex_refusal():
    from agent.conversation_compression_checkpoint import _refuse_checkpoint_required_on_codex_app_server
    out = {"codex_app_server": None, "chat_completions": None}
    try:
        _refuse_checkpoint_required_on_codex_app_server(True, "codex_app_server")
    except RuntimeError as exc:
        out["codex_app_server"] = str(exc)
    _refuse_checkpoint_required_on_codex_app_server(True, "chat_completions")
    out["chat_completions"] = "未拒绝（符合预期）"
    return out


# ---- C: delegation backends ----
def c_backends():
    from agent.delegation_backends import list_backends
    from agent.delegation_registry import backend_status, configured_backend
    out = {
        "backends": [
            {"name": b.name, "available": b.available, "reason": b.reason}
            for b in list_backends()
        ],
        "saved_model_map": configured_backend({"backend": "model_map"}),
    }
    for name in ("model_map", "profile_routes"):
        provider, reason = backend_status(name)
        out[name] = {"registered": provider is not None, "reason": reason}
    return out


# ---- D: prompt caching 策略 ----
def d_policy_custom():
    from types import SimpleNamespace
    from agent.agent_runtime_helpers import anthropic_prompt_cache_policy
    stub = SimpleNamespace(_cache_disabled=False, provider="custom", base_url="https://tokenhub.tencentmaas.com/v1",
                           api_mode="chat_completions", model="hy4-flash", _custom_providers=None)
    return {"custom_hy4": anthropic_prompt_cache_policy(stub),
            "custom_deepseek": anthropic_prompt_cache_policy(stub, model="deepseek-flash")}


def d_policy_anthropic():
    from types import SimpleNamespace
    from agent.agent_runtime_helpers import anthropic_prompt_cache_policy
    stub = SimpleNamespace(_cache_disabled=False, provider="anthropic", base_url="https://api.anthropic.com",
                           api_mode="anthropic_messages", model="claude-opus-4-1", _custom_providers=None)
    return {"native_claude": anthropic_prompt_cache_policy(stub)}


def d_ttl():
    from agent.prompt_caching import effective_cache_ttl
    return {
        "custom_1h": effective_cache_ttl("1h", provider="custom", model="hy4-flash"),
        "qwen_1h": effective_cache_ttl("1h", provider="alibaba", model="qwen3-plus"),
        "none": effective_cache_ttl(None, provider="custom", model="hy4-flash"),
    }


case("A1", "隔离环境 quick snapshot 可创建且含关键文件", a_quick_snapshot)
case("A2", "backup_keep=5 实际只保留 5 份", a_keep5)
case("B1", "checkpoint_required 从隔离 config 正确读取为 true", b_config_read)
case("B2", "无 provider 时压缩 checkpoint fail-closed 抛错", b_fail_closed_no_provider)
case("B3", "v1/v2 checkpoint 能力探测", b_capability_probe)
case("B4", "codex_app_server 模式拒绝 checkpoint_required", b_codex_refusal)
case("C1", "delegation 后端清单与 model_map/profile_routes 可用性", c_backends)
case("D1", "custom/tokenhub 路由 Hermes 不注入 cache 标记", d_policy_custom)
case("D2", "原生 Anthropic 路由注入 cache 标记（对照）", d_policy_anthropic)
case("D3", "effective_cache_ttl 钳制行为", d_ttl)

payload = {
    "ts": datetime.now().astimezone().isoformat(),
    "hermes_home": str(HOME),
    "python": sys.executable,
    "results": results,
}
out = PROJ / "evidence" / f"isolation_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(payload, ensure_ascii=False, indent=2))
print("SAVED:", out)
