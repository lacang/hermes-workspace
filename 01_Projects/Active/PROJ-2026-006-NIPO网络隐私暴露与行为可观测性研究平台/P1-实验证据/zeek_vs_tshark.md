---
permalink: vault/01-projects/active/proj-2026-006-nipo-网络隐私暴露与行为可观测性研究平台/p1-实验证据/zeek-vs-tshark
title: zeek_vs_tshark
type: note
---

# Zeek 与 tshark 同一 PCAP 事件级对比

- PCAP: `evidence.pcap`（21 包，2024 B）
- Zeek: 9.0.1（宿主机一次性容器内临时解压运行，日志在 `zeek/`）
- tshark: 4.4.19（P1 原流水线，`events.jsonl`）
- 真值: `marks.json`（4 条）
- 判决: tshark C1 4/4、C2 4/4、C3 100%、C4 通过

| 动作 | 真值ts | tshark事件ts | Zeek日志ts | 字段/说明 |
|---|---|---|---|---|
| dns_lookup | 1785000001.00 | 1785000001.00 | 1785000001.00 | 字段一致 | qname=www.test-only.nipo.local qtype=A rcode=NOERROR |
| http_get | 1785000002.00 | 1785000002.03 | 1785000002.03 | 字段一致 | GET portal.test-only.nipo.local/health?probe=1 status=200 UA=NIPO-Test-Agent/1.0 |
| tls_connect | 1785000003.00 | 1785000003.03 | 1785000003.03 | 字段一致 | SNI=secure.test-only.nipo.local established=F（握手未完成，与加密内容 Limitation 一致） |
| file_upload | 1785000004.00 | 1785000004.03（差0.03s） | 1785000004.000000 | Zeek 仅 conn 层：service=-, 上行 117 B；无文件传输应用层事件 |

## 一致点

- 四路会话在 tshark 与 Zeek 两侧都被识别，会话数与真值 4/4 对齐。
- DNS：Zeek dns.log 的 qname、A 记录、应答 IP 与真值标记一致。
- HTTP：Zeek http.log 的 GET /health?probe=1、Host、UA 与 tshark/真值一致。
- TLS：Zeek ssl.log 的 SNI 与 tshark 一致；established=F 佐证握手未完成，不把加密内容当已观察。
- 时间基准：真值标记取会话首包（2.00/3.00/4.00），tshark 与 Zeek 取协议事件包（2.03/3.03/4.03），固定差 0.03s，属口径差异非漏检。

## 差异点

- 上行文件：tshark 用自定规则（51002→8080 且 tcp.len>0）产出 bulk_upload 事件；Zeek 只记为普通 TCP 连接（service=-），不会输出文件传输事件。这一条是 tshark 侧的自研规则，不是 Zeek 原生能力。
- Zeek 额外产出 files.log、packet_filter.log、weird.log 三类日志，tshark 侧没有直接对应物。
- Zeek 9.0.1 的事件时间戳为协议事件时刻，tshark 侧事件同口径；与真值标记的会话首包时刻相差 0.03s，比较时需统一口径。

## 结论

Zeek 在宿主机一次性容器补装成功并重跑同一 PCAP，四路会话与 tshark 全部对齐；差异集中在「上行文件」这条自研规则：Zeek 只给连接层证据，tshark 的事件依赖项目自定义端口规则。这正好坐实了 P1 报告里「Zeek 负责标准协议事件、tshark/自研规则补自定行为」的分工，不需要二选一。