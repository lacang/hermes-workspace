#!/usr/bin/env python3
"""NIPO P1 最小闭环实验：生成虚构流量 PCAP 与真值标记。
所有 IP、域名、内容均为虚构，不含任何真实凭据或真实用户流量。
时间戳固定，保证同一脚本重跑字节级一致。"""
import json
import os
import struct
from scapy.all import Ether, IP, TCP, UDP, Raw, DNS, DNSQR, DNSRR, wrpcap

OUT = "/opt/data/cache/scratch/nipo_p1"
BASE = 1785000000.0
CLIENT = "10.99.0.10"
DNS_SRV = "10.99.0.53"
HTTP_SRV = "10.99.0.80"
TLS_SRV = "10.99.0.44"
UP_SRV = "10.99.0.82"
MAC_C = "02:00:00:00:00:aa"
MAC_S = "02:00:00:00:00:bb"


def frame(ts, src, dst, l4, payload=None):
    p = Ether(src=MAC_C if src == CLIENT else MAC_S,
              dst=MAC_S if dst == CLIENT else MAC_C) / IP(src=src, dst=dst, ttl=64) / l4
    if payload is not None:
        p = p / Raw(load=payload)
    p.time = ts
    return p


def handshake(ts, sport, dport, srv):
    """SYN / SYN-ACK / ACK 三元组，客户端源端口 sport。"""
    c = frame(ts, CLIENT, srv, TCP(sport=sport, dport=dport, flags="S", seq=1000))
    s = frame(ts + 0.01, srv, CLIENT, TCP(sport=dport, dport=sport, flags="SA", seq=5000, ack=1001))
    a = frame(ts + 0.02, CLIENT, srv, TCP(sport=sport, dport=dport, flags="A", seq=1001, ack=5001))
    return [c, s, a]


def make_client_hello(hostname: bytes) -> bytes:
    """手写 TLS 1.2 ClientHello，带 SNI 扩展；tshark 可解析 SNI，但 body 不存在。"""
    sni_entry = struct.pack("!BH", 0, len(hostname)) + hostname
    sni_list = struct.pack("!H", len(sni_entry)) + sni_entry
    ext = struct.pack("!HH", 0, len(sni_list)) + sni_list
    ciphers = struct.pack("!H", 2) + struct.pack("!H", 0x002F)
    body = (struct.pack("!H", 0x0303) + bytes(range(32)) + b"\x00" +
            ciphers + b"\x01\x00" + struct.pack("!H", len(ext)) + ext)
    hs = b"\x01" + len(body).to_bytes(3, "big") + body
    return b"\x16\x03\x01" + struct.pack("!H", len(hs)) + hs


packets = []
marks = []

# 会话 1：DNS 查询 + 响应（虚构域名）
t = BASE + 1.0
qname = "www.test-only.nipo.local"
qid = 0x1A2B
qry = bytes(DNS(id=qid, rd=1, qd=DNSQR(qname=qname)))
ans = bytes(DNS(id=qid, qr=1, ra=1, qd=DNSQR(qname=qname),
                an=DNSRR(rrname=qname, type="A", ttl=60, rdata="10.99.0.80")))
packets += [
    frame(t, CLIENT, DNS_SRV, UDP(sport=53200, dport=53), qry),
    frame(t + 0.05, DNS_SRV, CLIENT, UDP(sport=53, dport=53200), ans),
]
marks.append({"ts": t, "action": "dns_lookup",
              "label": "TEST-TERM-01 查询 www.test-only.nipo.local 的 A 记录",
              "device": "TEST-TERM-01"})

# 会话 2：HTTP 明文 GET + 200（URI/UA 网络侧可见）
t = BASE + 2.0
req = (b"GET /health?probe=1 HTTP/1.1\r\n"
       b"Host: portal.test-only.nipo.local\r\n"
       b"User-Agent: NIPO-Test-Agent/1.0\r\n"
       b"Accept: */*\r\n\r\n")
resp = (b"HTTP/1.1 200 OK\r\n"
        b"Server: NIPO-Test-Server/1.0\r\n"
        b"Content-Type: text/plain\r\n"
        b"Content-Length: 14\r\n\r\n"
        b"HELLO-NIPO-P1\n")
packets += handshake(t, 51000, 80, HTTP_SRV)
packets += [
    frame(t + 0.03, CLIENT, HTTP_SRV, TCP(sport=51000, dport=80, flags="PA", seq=1001), req),
    frame(t + 0.09, HTTP_SRV, CLIENT, TCP(sport=80, dport=51000, flags="PA", seq=5001, ack=1001 + len(req)), resp),
    frame(t + 0.10, CLIENT, HTTP_SRV, TCP(sport=51000, dport=80, flags="A", seq=1001 + len(req))),
]
marks.append({"ts": t, "action": "http_get",
              "label": "TEST-TERM-01 访问 http://portal.test-only.nipo.local/health?probe=1",
              "device": "TEST-TERM-01"})

# 会话 3：TLS ClientHello（SNI 可见；加密 body 网络侧不可见）
t = BASE + 3.0
ch = make_client_hello(b"secure.test-only.nipo.local")
packets += handshake(t, 51001, 443, TLS_SRV)
packets += [
    frame(t + 0.03, CLIENT, TLS_SRV, TCP(sport=51001, dport=443, flags="PA", seq=1001), ch),
    frame(t + 0.08, TLS_SRV, CLIENT, TCP(sport=443, dport=51001, flags="A", seq=5001, ack=1001 + len(ch))),
]
marks.append({"ts": t, "action": "tls_connect",
              "label": "TEST-TERM-01 与 secure.test-only.nipo.local:443 建立加密连接",
              "device": "TEST-TERM-01"})

# 会话 4：TCP 上行传输（虚构文件，明文载荷，用于 bulk_upload 规则）
t = BASE + 4.0
chunks = [("FILENAME: report.txt\n"), ("CHUNK-1: fictional-content-AAAA\n"),
          ("CHUNK-2: fictional-content-BBBB\n"), ("CHUNK-3: fictional-content-CCCC\n")]
packets += handshake(t, 51002, 8080, UP_SRV)
seq = 1001
for i, c in enumerate(chunks):
    b = c.encode()
    packets.append(frame(t + 0.03 + i * 0.02, CLIENT, UP_SRV,
                         TCP(sport=51002, dport=8080, flags="PA", seq=seq), b))
    seq += len(b)
packets.append(frame(t + 0.12, UP_SRV, CLIENT,
                     TCP(sport=8080, dport=51002, flags="PA", seq=5001, ack=seq), b"OK\n"))
marks.append({"ts": t, "action": "file_upload",
              "label": "TEST-TERM-01 向 10.99.0.82:8080 上传虚构文件 report.txt",
              "device": "TEST-TERM-01"})

packets.sort(key=lambda p: p.time)
pcap = os.path.join(OUT, "evidence.pcap")
wrpcap(pcap, packets)
with open(os.path.join(OUT, "marks.json"), "w", encoding="utf-8") as f:
    json.dump({"experiment_id": "NIPO-P1-EXP-001", "device_alias": "TEST-TERM-01",
               "marks": marks}, f, ensure_ascii=False, indent=2)
print(f"PCAP 写出: {pcap}  包数={len(packets)}")
print(f"真值标记: {len(marks)} 条")
for m in marks:
    print(f"  {m['ts']:.2f}  {m['action']:<12} {m['label']}")
