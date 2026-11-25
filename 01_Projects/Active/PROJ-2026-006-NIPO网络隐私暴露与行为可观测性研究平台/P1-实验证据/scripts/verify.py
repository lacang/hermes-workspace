#!/usr/bin/env python3
"""P1 实验验收：实跑证据链下钻命令 + 重跑一致性验证，输出可贴进报告的命令与输出。"""
import hashlib
import json
import os
import subprocess

D = "/opt/data/cache/scratch/nipo_p1"
JSONLS = ["observations.jsonl", "events.jsonl", "inferences.jsonl", "limitations.jsonl"]


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


env = os.environ.copy()
env["PYTHONPATH"] = "/opt/data/home/.local/lib/python3.14/site-packages"

print("=== 判据1：从 Inference 下钻到 PCAP 会话（随机抽 3 条，实跑命令）===")
targets = json.load(open(os.path.join(D, "drilldown_targets.json"), encoding="utf-8"))
for t in targets:
    print(f"\n--- {t['inference_id']}  帧={t['frames']} ---")
    print(t["statement"])
    print("$ " + t["command"])
    r = subprocess.run(t["command"], shell=True, cwd=D, capture_output=True, text=True)
    out = r.stdout.strip() if r.returncode == 0 else r.stderr.strip()
    print(out if out else f"(无输出, rc={r.returncode})")

print("\n=== 判据5：同一 PCAP 重跑输出一致性 ===")
h0 = {f: sha(os.path.join(D, f)) for f in JSONLS}
pcap0 = sha(os.path.join(D, "evidence.pcap"))
for f in JSONLS:
    print(f"首次  {f:<20} {h0[f]}")
for run in (2, 3):
    r = subprocess.run(["python3", "pipeline.py"], cwd=D, env=env, capture_output=True, text=True)
    hn = {f: sha(os.path.join(D, f)) for f in JSONLS}
    same = all(h0[f] == hn[f] for f in JSONLS)
    print(f"第{run}次重跑: 输出全一致={same}  rc={r.returncode}")

r = subprocess.run(["python3", "gen_pcap.py"], cwd=D, env=env, capture_output=True, text=True)
pcap1 = sha(os.path.join(D, "evidence.pcap"))
print(f"PCAP 重生成 sha256 一致={pcap0 == pcap1}  {pcap0[:24]}... / {pcap1[:24]}...")

print("\n=== 判定汇总 ===")
v = json.load(open(os.path.join(D, "verdicts.json"), encoding="utf-8"))
for k in ["C1_chain", "C2_limitation", "C3_truth", "C4_boundary"]:
    print(f"{k}: {v[k]}")
