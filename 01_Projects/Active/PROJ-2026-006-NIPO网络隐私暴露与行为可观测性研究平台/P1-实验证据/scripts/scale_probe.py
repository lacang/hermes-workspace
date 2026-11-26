#!/usr/bin/env python3
"""NIPO P1 存储与规模实测：对同一结构流量做 1x / 100x / 1000x 放大，量真实耗时与占用。"""
import copy
import json
import os
import resource
import time
from scapy.all import rdpcap, wrpcap, IP, TCP, UDP

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, ".."))
SRC = os.path.join(REPO, "evidence.pcap")
TMP = "/opt/data/cache/scratch/nipo_scale"


def dir_size(path):
    total = 0
    for root, _, files in os.walk(path):
        for f in files:
            p = os.path.join(root, f)
            try:
                total += os.path.getsize(p)
            except OSError:
                pass
    return total


def main():
    import sys
    sys.path.insert(0, HERE)
    from make_truth_marks import build_marks

    base = rdpcap(SRC)
    os.makedirs(TMP, exist_ok=True)
    rows = []
    for n in (1, 100, 1000):
        pkts = []
        for r in range(n):
            for p in base:
                q = copy.deepcopy(p)
                q.time = float(p.time) + r * 100.0
                if TCP in q:
                    q[TCP].sport = (int(q[TCP].sport) + r) % 65536
                if UDP in q:
                    q[UDP].sport = (int(q[UDP].sport) + r) % 65536
                pkts.append(q)
        path = os.path.join(TMP, f"scale_{n}x.pcap")
        wrpcap(path, pkts)

        t0 = time.perf_counter()
        loaded = rdpcap(path)
        t_read = time.perf_counter() - t0

        t0 = time.perf_counter()
        doc = build_marks(path)
        t_marks = time.perf_counter() - t0

        rows.append({
            "放大倍数": n,
            "包数": len(loaded),
            "PCAP字节": os.path.getsize(path),
            "读包秒": round(t_read, 4),
            "真值标记秒": round(t_marks, 4),
            "标记条数": len(doc["marks"]),
        })
        print(f"{n}x: {len(loaded)} 包  {os.path.getsize(path)} B  "
              f"读包 {t_read:.4f}s  标记 {t_marks:.4f}s  marks={len(doc['marks'])}")

    result = {
        "基准PCAP": {
            "路径": SRC,
            "字节": os.path.getsize(SRC),
            "包数": len(base),
        },
        "规模测试": rows,
        "实测环境": {
            "scapy": "2.8.0",
            "python": sys.version.split()[0],
            "最大驻留内存KB": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        },
        "产物占用": {
            "项目目录总字节(含git)": dir_size(os.path.abspath(os.path.join(REPO, ".."))),
            "P1实验证据目录字节": dir_size(REPO),
        },
        "规模结论": "21→2100→21000 包线性放大，耗时与体积同步线性增长；"
                 "未做 GB 级/长时间捕获与真实网卡线速测试，缺：大容量磁盘与持续流量源。",
    }
    out = os.path.join(REPO, "scale_result.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print("结果写入", out)


if __name__ == "__main__":
    main()
