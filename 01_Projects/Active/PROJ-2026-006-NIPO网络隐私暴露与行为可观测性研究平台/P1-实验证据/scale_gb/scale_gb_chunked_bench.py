#!/usr/bin/env python3
"""NIPO P1 GB 级规模标定：把大 PCAP 切成固定包数块，逐块跑 tshark→四类 JSONL。

背景：单进程 tshark 的会话状态随包数线性吃内存，整份 1GB PCAP 单次解析
在本机（7.5GB 内存、可用约 2GB）必然 OOM；分块可与流水线天然并行/串行。
只读原证据 evidence.pcap、marks.json 与已生成的 gen_1g.pcap；大块文件写 scratch。

用法：python3 scale_gb_chunked_bench.py [PCAP] [每块循环数]
默认 PCAP=/opt/data/cache/scratch/nipo_scale_gb/gen_1g.pcap，每块 20000 循环（42 万包 / 40MB）。
"""
import json
import os
import platform
import resource
import shutil
import struct
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
P1 = os.path.abspath(os.path.join(HERE, ".."))
SCRIPTS = os.path.join(P1, "scripts")
SRC = os.path.join(P1, "evidence.pcap")
MARKS = os.path.join(P1, "marks.json")
TMP = "/opt/data/cache/scratch/nipo_scale_gb"
CHUNK_DIR = os.path.join(TMP, "chunks")
D = "/opt/data/cache/scratch/nipo_tools2"
TSHARK = os.path.join(D, "root/usr/bin/tshark")
ENV = dict(os.environ, LD_LIBRARY_PATH=os.path.join(D, "root/usr/lib/x86_64-linux-gnu"))
RESULT = os.path.join(HERE, "scale_gb_chunked_result.json")
FIELDS = ["frame.number", "frame.time_epoch", "ip.src", "ip.dst",
          "tcp.srcport", "tcp.dstport", "udp.srcport", "udp.dstport",
          "dns.qry.name", "dns.flags.response", "dns.a",
          "http.request.method", "http.request.uri", "http.host", "http.user_agent",
          "http.response.code", "tls.handshake.type",
          "tls.handshake.extensions_server_name", "tcp.len", "tcp.stream"]
FIELD_ARGS = []
for _f in FIELDS:
    FIELD_ARGS += ["-e", _f]


def base_cycle_bytes():
    raw = open(SRC, "rb").read()
    off, total = 24, 0
    while off + 16 <= len(raw):
        _ts, _us, inc, _orig = struct.unpack_from("<IIII", raw, off)
        off += 16 + inc
        total += 16 + inc
    return raw[:24], total


def rss_kb(pid):
    try:
        txt = open(f"/proc/{pid}/status").read()
        return int(txt.split("VmRSS:")[1].split()[0])
    except (OSError, IndexError, ValueError):
        return 0


def run_chunk(pcap, tsv, timeout=90):
    cmd = [TSHARK, "-r", pcap, "-T", "fields"] + FIELD_ARGS
    t0 = time.perf_counter()
    peak, proc = 0, None
    with open(tsv, "wb") as sink:
        proc = subprocess.Popen(cmd, stdout=sink, stderr=subprocess.PIPE, env=ENV)
        while proc.poll() is None:
            peak = max(peak, rss_kb(proc.pid))
            if time.perf_counter() - t0 > timeout:
                proc.kill()
                break
            time.sleep(0.05)
        err = proc.stderr.read().decode("utf-8", "replace")[:200]
    dt = time.perf_counter() - t0
    lines = 0
    with open(tsv, "rb") as fh:
        for _ in fh:
            lines += 1
    return {"秒": round(dt, 3), "峰值RSS_MB": round(peak / 1024, 1),
            "退出码": proc.returncode, "字段行数": lines,
            "字段字节": os.path.getsize(tsv), "stderr": err.strip()}


def run_pipeline_on(tsv, out_dir):
    """用现有 pipeline.py 的映射函数消费字段流，测四类 JSONL 的真实体积/耗时。"""
    sys.path.insert(0, SCRIPTS)
    os.makedirs(os.path.join(TMP, "nipo_p1"), exist_ok=True)
    import shutil
    shutil.copyfile(SRC, os.path.join(TMP, "nipo_p1", "evidence.pcap"))
    shutil.copyfile(MARKS, os.path.join(TMP, "nipo_p1", "marks.json"))
    import pipeline
    marks = json.load(open(MARKS, encoding="utf-8"))["marks"]
    os.makedirs(out_dir, exist_ok=True)
    names = ("observations.jsonl", "events.jsonl", "inferences.jsonl", "limitations.jsonl")
    files = {k: open(os.path.join(out_dir, k), "w", encoding="utf-8") for k in names}
    rss0 = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    t0 = time.perf_counter()
    counts = dict.fromkeys(names, 0)
    batch = []

    def flush():
        obs = pipeline.normalize(batch)
        ev = pipeline.correlate(obs)
        inf, lim = pipeline.infer(ev, obs, marks)
        for arr, name in ((obs, names[0]), (ev, names[1]), (inf, names[2]), (lim, names[3])):
            for item in arr:
                files[name].write(json.dumps(item, ensure_ascii=False, sort_keys=True) + "\n")
            counts[name] += len(arr)

    with open(tsv, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            vals = line.rstrip("\n").split("\t")
            if len(vals) != len(FIELDS):
                continue
            p = dict(zip(FIELDS, vals))
            p.update(frame=int(p.get("frame.number") or 0), ts=p.get("frame.time_epoch", ""),
                     src=p.get("ip.src", ""), dst=p.get("ip.dst", ""))
            batch.append(p)
            if len(batch) >= 5000:
                flush()
                batch = []
    if batch:
        flush()
    for fh in files.values():
        fh.close()
    rss1 = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    sizes = {k: os.path.getsize(os.path.join(out_dir, k)) for k in names}
    return {"秒": round(time.perf_counter() - t0, 3),
            "峰值RSS增量_MB": round(max(0, rss1 - rss0) / 1024, 1),
            "行数": counts, "字节": sizes, "四类JSONL字节": sum(sizes.values())}


def save(result):
    with open(RESULT, "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=2)


def main():
    pcap = sys.argv[1] if len(sys.argv) > 1 else os.path.join(TMP, "gen_1g.pcap")
    cycles = int(sys.argv[2]) if len(sys.argv) > 2 else 20000
    header, cycle_bytes = base_cycle_bytes()
    total_bytes = os.path.getsize(pcap)
    total_cycles = (total_bytes - 24) // cycle_bytes
    os.makedirs(CHUNK_DIR, exist_ok=True)
    result = {
        "被测PCAP": pcap, "PCAP字节": total_bytes, "包数": total_cycles * 21,
        "每块循环": cycles, "每块包数": cycles * 21,
        "每块字节": cycle_bytes * cycles, "块数": (total_cycles + cycles - 1) // cycles,
        "环境": {"CPU": platform.processor() or platform.machine(), "核数": os.cpu_count(),
                 "内存": open("/proc/meminfo").readline().strip(),
                 "tshark": subprocess.run([TSHARK, "-v"], capture_output=True, env=ENV)
                           .stdout.decode("utf-8", "replace").splitlines()[0],
                 "python": platform.python_version()},
        "分块明细": [], "单块吞吐量": None, "流水线标定": None,
    }
    save(result)
    src = open(pcap, "rb")
    src.read(24)
    done_bytes, done_pkts = 0, 0
    t_start = time.perf_counter()
    for idx in range(result["块数"]):
        n = min(cycles, total_cycles - idx * cycles)
        chunk_path = os.path.join(CHUNK_DIR, f"chunk_{idx:03d}.pcap")
        tsv_path = os.path.join(CHUNK_DIR, f"chunk_{idx:03d}.tsv")
        with open(chunk_path, "wb") as dst:
            dst.write(header)
            left = cycle_bytes * n
            while left:
                buf = src.read(min(4 << 20, left))
                if not buf:
                    break
                dst.write(buf)
                left -= len(buf)
        r = run_chunk(chunk_path, tsv_path)
        r["块"] = idx
        r["包数"] = n * 21
        r["PCAP字节"] = os.path.getsize(chunk_path)
        result["分块明细"].append(r)
        done_bytes += r["PCAP字节"]
        done_pkts += r["包数"]
        elapsed = time.perf_counter() - t_start
        result["累计"] = {"块": idx + 1, "PCAP字节": done_bytes, "包数": done_pkts,
                          "耗时秒": round(elapsed, 2), "吞吐MB每秒": round(done_bytes / elapsed / 1e6, 2),
                          "峰值RSS_MB": max(x["峰值RSS_MB"] for x in result["分块明细"])}
        save(result)
        print(f"块 {idx+1}/{result['块数']} {r['秒']}s rss={r['峰值RSS_MB']}MB "
              f"累计 {result['累计']['吞吐MB每秒']}MB/s", flush=True)
        if idx == 0:
            # 只在第一块跑完整流水线：产物写 scratch，量完体积即删，避免撑爆磁盘
            pipe = run_pipeline_on(tsv_path, os.path.join(CHUNK_DIR, "pipeline_sample"))
            result["流水线标定"] = pipe
            save(result)
            print("流水线", pipe, flush=True)
        os.remove(chunk_path)
        os.remove(tsv_path)
        if idx == 0:
            shutil.rmtree(os.path.join(CHUNK_DIR, "pipeline_sample"), ignore_errors=True)
    src.close()
    dt = time.perf_counter() - t_start
    result["单块吞吐量"] = {
        "总耗时秒": round(dt, 2), "PCAP字节": done_bytes, "包数": done_pkts,
        "PCAP_MB每秒": round(done_bytes / dt / 1e6, 2),
        "包每秒": round(done_pkts / dt, 1),
        "字段输出字节": sum(x["字段字节"] for x in result["分块明细"]),
        "峰值RSS_MB": max(x["峰值RSS_MB"] for x in result["分块明细"]),
        "折算1Gbps占比": round(done_bytes * 8 / dt / 1e9 * 100, 2),
    }
    save(result)
    print("完成", RESULT, result["单块吞吐量"], flush=True)


if __name__ == "__main__":
    main()
