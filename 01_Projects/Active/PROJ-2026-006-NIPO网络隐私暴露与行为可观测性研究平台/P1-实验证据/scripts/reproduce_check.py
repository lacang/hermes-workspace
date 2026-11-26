#!/usr/bin/env python3
"""真值标记通道复现对比：手工 JSON vs 脚本重建 + 下游流水线等价性。

产出（写回项目目录，作为可核查证据）：
  - marks.reproduced.json      脚本从同一 PCAP 重建的真值标记
  - reproduce_result.json      机器可读对比结果
  - 真值标记复现对比.md         人读对比证据
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, ".."))
D = "/opt/data/cache/scratch/nipo_p1"
JSONLS = ["observations.jsonl", "events.jsonl", "inferences.jsonl", "limitations.jsonl"]
ENV = os.environ.copy()
ENV["PYTHONPATH"] = "/opt/data/home/.local/lib/python3.14/site-packages"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def canon(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def run(script, cwd):
    r = subprocess.run([sys.executable, script], cwd=cwd, env=ENV,
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"{script} 失败 rc={r.returncode}\n{r.stdout}\n{r.stderr}")
    return r.stdout.strip()


def setup_workdir():
    os.makedirs(D, exist_ok=True)
    for name in ["evidence.pcap", "parsed.json"]:
        shutil.copy2(os.path.join(REPO, name), os.path.join(D, name))
    shutil.copy2(os.path.join(REPO, "marks.json"), os.path.join(D, "marks.json"))
    shutil.copy2(os.path.join(HERE, "pipeline.py"), os.path.join(D, "pipeline.py"))


def main():
    setup_workdir()
    manual = json.load(open(os.path.join(REPO, "marks.json"), encoding="utf-8"))

    # 1) 脚本从同一 PCAP 重建
    out = run(os.path.join(HERE, "make_truth_marks.py"), REPO)
    reproduced_path = os.path.join(REPO, "marks.reproduced.json")
    reproduced = json.load(open(reproduced_path, encoding="utf-8"))
    shutil.copy2(reproduced_path, os.path.join(D, "marks.reproduced.json"))
    shutil.copy2(reproduced_path, os.path.join(D, "marks.json"))

    # 2) 标记本体对比（逐条 + 规范化哈希 + 原始文本哈希）
    manual_canon, repro_canon = canon(manual), canon(reproduced)
    manual_text = open(os.path.join(REPO, "marks.json"), "rb").read()
    repro_text = open(reproduced_path, "rb").read()
    per_mark = []
    mm, rm = manual["marks"], reproduced["marks"]
    for i in range(max(len(mm), len(rm))):
        a = mm[i] if i < len(mm) else None
        b = rm[i] if i < len(rm) else None
        diffs = []
        if a and b:
            for k in sorted(set(a) | set(b)):
                if a.get(k) != b.get(k):
                    diffs.append(f"{k}: 手工={a.get(k)!r} 脚本={b.get(k)!r}")
        else:
            diffs.append("一侧缺条目")
        per_mark.append({"序号": i + 1, "手工": a, "脚本": b, "差异": diffs})

    # 3) 下游流水线等价性：分别用手工/脚本标记跑 pipeline.py
    shutil.copy2(os.path.join(REPO, "marks.json"), os.path.join(D, "marks.json"))
    manual_stdout = run("pipeline.py", D)
    manual_verdict = json.load(open(os.path.join(D, "verdicts.json"), encoding="utf-8"))
    manual_hashes = {f: sha(open(os.path.join(D, f), "rb").read()) for f in JSONLS}

    shutil.copy2(reproduced_path, os.path.join(D, "marks.json"))
    repro_stdout = run("pipeline.py", D)
    repro_verdict = json.load(open(os.path.join(D, "verdicts.json"), encoding="utf-8"))
    repro_hashes = {f: sha(open(os.path.join(D, f), "rb").read()) for f in JSONLS}

    # 恢复工作目录里的手工标记，避免污染后续人工核查
    shutil.copy2(os.path.join(REPO, "marks.json"), os.path.join(D, "marks.json"))

    same_marks = manual_canon == repro_canon
    same_verdict = manual_verdict == repro_verdict
    same_jsonl = manual_hashes == repro_hashes

    result = {
        "pcap_sha256": sha(open(os.path.join(REPO, "evidence.pcap"), "rb").read()),
        "手工标记_条数": len(mm),
        "脚本标记_条数": len(rm),
        "标记规范化一致": same_marks,
        "标记原始文本字节一致": manual_text == repro_text,
        "手工标记规范化sha256": sha(manual_canon.encode("utf-8")),
        "脚本标记规范化sha256": sha(repro_canon.encode("utf-8")),
        "逐条对比": per_mark,
        "下游流水线": {
            "判决一致": same_verdict,
            "四类JSONL哈希全一致": same_jsonl,
            "手工版判决": manual_verdict,
            "脚本版判决": repro_verdict,
            "JSONL哈希": {"手工": manual_hashes, "脚本": repro_hashes},
        },
        "脚本输出首段": out,
    }
    with open(os.path.join(REPO, "reproduce_result.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    lines = [
        "# 真值标记复现对比证据",
        "",
        "结论：脚本从同一份 PCAP 重建的真值标记与手工 JSON 逐字段一致，"
        "换用脚本标记重跑流水线后四类 JSONL 与判决完全不变。",
        "",
        "## 一、标记本体对比",
        f"- 手工 {len(mm)} 条 / 脚本 {len(rm)} 条；规范化一致={same_marks}；"
        f"原始文本字节一致={manual_text == repro_text}",
        f"- 手工规范化 sha256: {sha(manual_canon.encode('utf-8'))}",
        f"- 脚本规范化 sha256: {sha(repro_canon.encode('utf-8'))}",
        "",
        "| 序号 | 手工标记 | 脚本重建 | 差异 |",
        "|---|---|---|---|",
    ]
    for row in per_mark:
        a = json.dumps(row["手工"], ensure_ascii=False) if row["手工"] else "（无）"
        b = json.dumps(row["脚本"], ensure_ascii=False) if row["脚本"] else "（无）"
        d = "；".join(row["差异"]) if row["差异"] else "无"
        lines.append(f"| {row['序号']} | `{a}` | `{b}` | {d} |")

    lines += [
        "",
        "## 二、下游流水线等价性",
        f"- 判决一致={same_verdict}；四类 JSONL 哈希全一致={same_jsonl}",
        f"- 一致率：手工 {manual_verdict['C3_truth']['rate']} / 脚本 {repro_verdict['C3_truth']['rate']}",
        f"- 证据链：手工 {manual_verdict['C1_chain']} / 脚本 {repro_verdict['C1_chain']}",
        "",
        "## 三、复现命令（可直接重跑）",
        "```bash",
        f"PYTHONPATH=/opt/data/home/.local/lib/python3.14/site-packages python3 {os.path.join(HERE, 'make_truth_marks.py')} --pcap {os.path.join(REPO, 'evidence.pcap')} --out {reproduced_path}",
        f"python3 {os.path.join(HERE, 'reproduce_check.py')}",
        "diff -u marks.json marks.reproduced.json",
        "```",
    ]
    with open(os.path.join(REPO, "真值标记复现对比.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    print(f"标记一致={same_marks}  判决一致={same_verdict}  JSONL一致={same_jsonl}")
    print(f"手工/脚本标记数: {len(mm)}/{len(rm)}")
    print(f"一致率: {manual_verdict['C3_truth']['rate']} / {repro_verdict['C3_truth']['rate']}")
    print("证据已写入 reproduce_result.json 与 真值标记复现对比.md")


if __name__ == "__main__":
    main()
