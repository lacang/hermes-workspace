#!/usr/bin/env python3
"""NIPO P1 真值标记可复现通道：从 PCAP 直接重建测试终端主动标记。

与 pipeline.py 的观察/推断层刻意独立：
  - 本脚本只读 PCAP 的载荷字节与协议首部（DNS qname、HTTP 请求行、TLS ClientHello、上行文件头），
    不读 observations/events/inferences，也不调用 tshark 字段映射，避免「用结论证明结论」的循环论证。
  - 标记时间取该动作所在连接的最早包时间（会话建立时刻），与手工 marks.json 的约定一致。

输入同一份 PCAP → 输出与手工 marks.json 同结构、同字段、确定性的真值标记。
依赖：scapy（PYTHONPATH 指向用户 site-packages 即可）。
"""
import argparse
import json
import os
import re
import sys
from scapy.all import rdpcap, Raw, DNS, IP, UDP, TCP

DEVICE = "TEST-TERM-01"
EXP_ID = "NIPO-P1-EXP-001"
SUFFIX = "test-only.nipo.local"


def conn_key(pkt):
    """TCP 连接的双向无关键；用于取会话首包时间。"""
    if IP not in pkt or TCP not in pkt:
        return None
    a = (pkt[IP].src, int(pkt[TCP].sport))
    b = (pkt[IP].dst, int(pkt[TCP].dport))
    return tuple(sorted([a, b]))


def host_matches(raw: bytes):
    """从任意字节载荷里挑出本实验域名的主机名。"""
    found = re.findall(rb"(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}", raw)
    out = []
    for h in found:
        s = h.decode("latin-1").rstrip(".")
        if s.endswith(SUFFIX) and s not in out:
            out.append(s)
    return out


def build_marks(pcap_path: str):
    pkts = rdpcap(pcap_path)
    starts = {}
    for p in pkts:
        k = conn_key(p)
        if k is not None:
            t = float(p.time)
            if k not in starts or t < starts[k]:
                starts[k] = t

    marks = []

    def add(pkt, action, label, tcp_session=True):
        t = float(pkt.time)
        if tcp_session:
            k = conn_key(pkt)
            if k in starts:
                t = starts[k]
        marks.append({
            "ts": t,
            "action": action,
            "label": label,
            "device": DEVICE,
        })

    for p in pkts:
        # 1) DNS 查询（UDP，无 Raw 层，scapy 已解析 DNS）
        if UDP in p and DNS in p and p[DNS].qd and int(p[DNS].qr) == 0:
            qname = bytes(p[DNS].qd.qname).decode("latin-1").rstrip(".")
            add(p, "dns_lookup", f"{DEVICE} 查询 {qname} 的 A 记录", tcp_session=False)

        if Raw not in p:
            continue
        raw = bytes(p[Raw].load)

        # 2) HTTP 明文 GET
        if raw.startswith(b"GET "):
            line = raw.split(b"\r\n", 1)[0].decode("latin-1")
            uri = line.split(" ")[1] if len(line.split(" ")) > 1 else ""
            m = re.search(rb"(?im)^Host:\s*([^\r\n]+)", raw)
            host = m.group(1).decode("latin-1").strip() if m else ""
            add(p, "http_get", f"{DEVICE} 访问 http://{host}{uri}")

        # 3) TLS ClientHello（记录类型 0x16，握手类型 0x01）
        elif len(raw) > 6 and raw[0] == 0x16 and raw[5] == 0x01:
            hosts = host_matches(raw)
            if hosts:
                add(p, "tls_connect", f"{DEVICE} 与 {hosts[0]}:443 建立加密连接")

        # 4) 上行文件（虚构测试载荷自带文件头标记）
        elif raw.startswith(b"FILENAME: "):
            fname = raw[len(b"FILENAME: "):].split(b"\n", 1)[0].decode("latin-1").strip()
            dst = p[IP].dst if IP in p else "?"
            dport = int(p[TCP].dport) if TCP in p else "?"
            add(p, "file_upload", f"{DEVICE} 向 {dst}:{dport} 上传虚构文件 {fname}")

    marks.sort(key=lambda m: (m["ts"], m["action"]))
    return {
        "experiment_id": EXP_ID,
        "device_alias": DEVICE,
        "marks": marks,
    }


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser()
    ap.add_argument("--pcap", default=os.path.join(here, "..", "evidence.pcap"))
    ap.add_argument("--out", default=os.path.join(here, "..", "marks.reproduced.json"))
    args = ap.parse_args()
    doc = build_marks(os.path.abspath(args.pcap))
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=2)
    print(f"PCAP: {args.pcap}")
    print(f"真值标记重建完成: {len(doc['marks'])} 条 -> {args.out}")
    for m in doc["marks"]:
        print(f"  {m['ts']:.2f}  {m['action']:<12} {m['label']}")


if __name__ == "__main__":
    main()
