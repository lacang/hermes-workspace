#!/usr/bin/env python3
"""NIPO P1 规模实测：生成大 PCAP，标定 tshark 解析→四类 JSONL 的吞吐/内存/体积。

只读原证据 evidence.pcap 与 marks.json；所有大文件写 scratch，结果写本目录。
用法：python3 scale_gb_bench.py <tier>  (tier: 2m / 10m / 100m / 500m / 1g / all)
"""
import json
import os
import resource
import struct
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
P1 = os.path.abspath(os.path.join(HERE, ".."))
SCRIPTS = os.path.join(P1, "scripts")
SRC = os.path.join(P1, "evidence.pcap")
TMP = "/opt/data/cache/scratch/nipo_scale_gb"
OUT = os.path.join(HERE, "tiers")
D = "/opt/data/cache/scratch/nipo_tools2"
TSHARK = os.path.join(D, "root/usr/bin/tshark")
ENV = dict(os.environ, LD_LIBRARY_PATH=os.path.join(D, "root/usr/lib/x86_64-linux-gnu"))
FIELDS = ["frame.number", "frame.time_epoch", "ip.src", "ip.dst",
          "tcp.srcport", "tcp.dstport", "udp.srcport", "udp.dstport",
          "dns.qry.name", "dns.flags.response", "dns.a",
          "http.request.method", "http.request.uri", "http.host", "http.user_agent",
          "http.response.code", "tls.handshake.type",
          "tls.handshake.extensions_server_name", "tcp.len", "tcp.stream"]
FIELD_ARGS = []
for _f in FIELDS:
    FIELD_ARGS += ["-e", _f]
# 档位：21 包/循环；cycles 决定包数与 PCAP 体积（约 96 B/包）
TIERS = {
    "2m": {"cycles": 1000, "kinds": ["fields", "json", "pipeline"], "limit": 120},
    "10m": {"cycles": 5000, "kinds": ["fields", "pipeline"], "limit": 180},
    "100m": {"cycles": 50000, "kinds": ["fields"], "limit": 300},
    "500m": {"cycles": 250000, "kinds": ["fields"], "limit": 480},
    "1g": {"cycles": 496000, "kinds": ["fields"], "limit": 900},
}


def parse_base():
    raw = open(SRC, "rb").read()
    off, recs = 24, []
    while off + 16 <= len(raw):
        ts, us, inc, _orig = struct.unpack_from("<IIII", raw, off)
        off += 16
        recs.append((ts, us, bytearray(raw[off:off + inc])))
        off += inc
    return raw[:24], recs


def gen_pcap(path, cycles):
    """按循环复制基础流量，逐包变化 IP/端口，避免 tshark 会话状态退化为单流。"""
    hdr, recs = parse_base()
    t0 = time.perf_counter()
    with open(path, "wb") as fh:
        fh.write(hdr)
        for r in range(cycles):
            for ts, us, pkt in recs:
                b = bytearray(pkt)
                b[26:30] = struct.pack(">I", 0x0A000000 + ((r >> 8) & 0xFF))
                b[30:34] = struct.pack(">I", 0x0A010000 + (r & 0xFF))
                ihl = (b[14] & 0x0F) * 4
                proto = b[23]
                if proto in (6, 17):
                    pos = 14 + ihl
                    sp = (int.from_bytes(b[pos:pos + 2], "big") + r) % 65536
                    b[pos:pos + 2] = struct.pack(">H", sp)
                fh.write(struct.pack("<IIII", ts + r, us, len(b), len(b)))
                fh.write(b)
    return time.perf_counter() - t0


def run_tshark(pcap, out_path, mode, limit):
    cmd = [TSHARK, "-r", pcap]
    if mode == "fields":
        cmd += ["-T", "fields"] + FIELD_ARGS
    else:
        cmd += ["-T", "json"]
    t0 = time.perf_counter()
    mx = 0
    with open(os.devnull, "wb") as devnull:
        sink = open(out_path, "wb") if out_path else devnull
        proc = subprocess.Popen(cmd, stdout=sink, stderr=subprocess.PIPE, env=ENV)
        while proc.poll() is None:
            try:
                mx = max(mx, int(open(f"/proc/{proc.pid}/status").read().split("VmRSS:")[1].split()[0]))
            except (OSError, IndexError):
                pass
            if time.perf_counter() - t0 > limit:
                proc.kill()
                break
            time.sleep(0.03)
        err = proc.stderr.read().decode("utf-8", "replace")[:300]
        sink.close()
    return {"秒": round(time.perf_counter() - t0, 3), "峰值RSS_MB": round(mx / 1024, 1),
            "退出码": proc.returncode, "stderr": err.strip()}


def run_pipeline(fields_path, tier_dir):
    """用原 pipeline.py 的映射函数消费字段流，流式写出四类 JSONL。"""
    sys.path.insert(0, SCRIPTS)
    os.makedirs("/opt/data/cache/scratch/nipo_p1", exist_ok=True)
    import shutil
    shutil.copyfile(SRC, "/opt/data/cache/scratch/nipo_p1/evidence.pcap")
    shutil.copyfile(os.path.join(P1, "marks.json"), "/opt/data/cache/scratch/nipo_p1/marks.json")
    import pipeline
    marks = json.load(open(os.path.join(P1, "marks.json"), encoding="utf-8"))["marks"]
    files = {k: open(os.path.join(tier_dir, k), "w", encoding="utf-8")
             for k in ("observations.jsonl", "events.jsonl", "inferences.jsonl", "limitations.jsonl")}
    rss0 = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    t0 = time.perf_counter()
    batch, obs_n, ev_n, inf_n, lim_n = [], 0, 0, 0, 0
    with open(fields_path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            vals = line.rstrip("\n").split("\t")
            if len(vals) != len(FIELDS):
                continue
            p = {k: v for k, v in zip(FIELDS, vals)}
            p["frame"] = int(p.get("frame.number", "0") or 0)
            p["ts"] = p.get("frame.time_epoch", "")
            p["src"] = p.get("ip.src", "")
            p["dst"] = p.get("ip.dst", "")
            batch.append(p)
            if len(batch) >= 5000:
                obs = pipeline.normalize(batch)
                ev = pipeline.correlate(obs)
                inf, lim = pipeline.infer(ev, obs, marks)
                for arr, name in ((obs, "observations.jsonl"), (ev, "events.jsonl"),
                                  (inf, "inferences.jsonl"), (lim, "limitations.jsonl")):
                    for item in arr:
                        files[name].write(json.dumps(item, ensure_ascii=False, sort_keys=True) + "\n")
                obs_n += len(obs); ev_n += len(ev); inf_n += len(inf); lim_n += len(lim)
                batch = []
    if batch:
        obs = pipeline.normalize(batch)
        ev = pipeline.correlate(obs)
        inf, lim = pipeline.infer(ev, obs, marks)
        for arr, name in ((obs, "observations.jsonl"), (ev, "events.jsonl"),
                          (inf, "inferences.jsonl"), (lim, "limitations.jsonl")):
            for item in arr:
                files[name].write(json.dumps(item, ensure_ascii=False, sort_keys=True) + "\n")
        obs_n += len(obs); ev_n += len(ev); inf_n += len(inf); lim_n += len(lim)
    for fh in files.values():
        fh.close()
    dt = time.perf_counter() - t0
    rss1 = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return {"秒": round(dt, 3), "峰值RSS增量_MB": round(max(0, rss1 - rss0) / 1024, 1),
            "observations": obs_n, "events": ev_n, "inferences": inf_n, "limitations": lim_n,
            "四类JSONL字节": sum(os.path.getsize(os.path.join(tier_dir, k))
                              for k in files)}


def main():
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    tiers = list(TIERS) if len(sys.argv) < 2 or sys.argv[1] == "all" else [sys.argv[1]]
    all_results = {}
    summary_path = os.path.join(HERE, "scale_gb_result.json")
    if os.path.exists(summary_path):
        all_results = json.load(open(summary_path, encoding="utf-8"))
    for name in tiers:
        cfg = TIERS[name]
        td = os.path.join(OUT, name)
        os.makedirs(td, exist_ok=True)
        pcap = os.path.join(TMP, f"gen_{name}.pcap")
        t_gen = gen_pcap(pcap, cfg["cycles"])
        rec = {"循环数": cfg["cycles"], "包数": cfg["cycles"] * 21,
               "PCAP字节": os.path.getsize(pcap), "生成秒": round(t_gen, 3)}
        print(name, "gen", rec, flush=True)
        for kind in cfg["kinds"]:
            if kind in ("fields", "json"):
                fp = os.path.join(td, f"tshark_{kind}.out")
                r = run_tshark(pcap, fp, kind, cfg["limit"])
                r["输出字节"] = os.path.getsize(fp)
                rec[kind] = r
                print(name, kind, r, flush=True)
            else:
                fp = os.path.join(TMP, f"fields_{name}.tsv")
                if not os.path.exists(fp):
                    rr = run_tshark(pcap, fp, "fields", cfg["limit"])
                    print(name, "fields(pipeline)", rr, flush=True)
                rec["pipeline"] = run_pipeline(fp, td)
                print(name, "pipeline", rec["pipeline"], flush=True)
        all_results[name] = rec
        with open(summary_path, "w", encoding="utf-8") as fh:
            json.dump(all_results, fh, ensure_ascii=False, indent=2)
        print(name, "完成", flush=True)
    print("结果", summary_path, flush=True)


if __name__ == "__main__":
    main()
