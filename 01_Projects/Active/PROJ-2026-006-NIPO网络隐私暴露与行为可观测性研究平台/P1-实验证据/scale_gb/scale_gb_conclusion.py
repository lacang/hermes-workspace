#!/usr/bin/env python3
"""由两份实测 JSON 生成 GB 级标定结论（可重复运行）。"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
single = json.load(open(os.path.join(HERE, "scale_gb_result.json"), encoding="utf-8"))
chunk = json.load(open(os.path.join(HERE, "scale_gb_chunked_result.json"), encoding="utf-8"))

lines = ["# GB 级 / 线速扩样标定结论", ""]
lines += ["## 实测环境", ""]
env = chunk.get("环境", {})
lines += [f"- CPU {env.get('CPU')}，{env.get('核数')} 核；{env.get('内存')}；swap 基本打满。",
          f"- {env.get('tshark','')} / Python {env.get('python','')}。",
          "- 流量源：由 21 包真实 evidence.pcap 按循环复制、逐包变 IP/端口生成，单包约 95 B；"
          "这是可复现的合成流量，不是真实网卡抓包，线速换算按字节率与包率两种口径给出。", ""]

lines += ["## 单进程整份解析：拐点", ""]
lines += ["| 档位 | 包数 | PCAP | 耗时 | 峰值 RSS | 结果 |", "|---|---:|---:|---:|---:|---|"]
for name in ("2m", "10m", "100m", "500m"):
    r = single.get(name)
    if not r:
        continue
    f = r["fields"]
    mb = r["PCAP字节"] / 1e6
    status = "完成" if f["退出码"] == 0 else f"被终止（退出码 {f['退出码']}，仅产出 {f['输出字节']/1e6:.0f} MB 字段）"
    lines.append(f"| {name} | {r['包数']:,} | {mb:.0f} MB | {f['秒']:.1f} s | {f['峰值RSS_MB']:.0f} MB | {status} |")
lines += ["", "1g 档单进程实测跑到 RSS 2.1 GB 时，机器可用内存仅剩约 1.8 GB、swap 已耗尽；"
          "为避免整机 OOM 主动终止，未作为成功档位。趋势很明确：tshark 的会话状态随包数累积，"
          "单机单进程整份解析在 100 MB 档可用、500 MB 档已到临界、1 GB 档不可用。", ""]

t = chunk["单块吞吐量"]
p = chunk["流水线标定"]
lines += ["## 分块解析：1 GB 全量跑通", ""]
lines += [f"- 把 {chunk['PCAP字节']/1e6:.0f} MB / {chunk['包数']:,} 包切成 {chunk['块数']} 块"
          f"（每块 {chunk['每块包数']:,} 包 / {chunk['每块字节']/1e6:.0f} MB），"
          f"逐块调用同一 tshark 命令，全量耗时 {t['总耗时秒']:.1f} s。",
          f"- 吞吐 {t['PCAP_MB每秒']:.2f} MB/s（{t['包每秒']:,.0f} 包/s），"
          f"峰值 RSS {t['峰值RSS_MB']:.0f} MB，与单进程 500 MB 档的 2182 MB 形成对照。",
          f"- 字段输出合计 {t['字段输出字节']/1e6:.0f} MB；按 95 B/包估算，"
          f"{t['PCAP_MB每秒']*8/1000:.3f} Gbps，即 1 Gbps 线速的约 {t['折算1Gbps占比']:.1f}%；"
          f"1 Gbps 的 95 B 小包约需 {125e6/95:,.0f} 包/s，实测仅 {t['包每秒']:,.0f} 包/s。",
          f"- 流水线映射（normalize→correlate→infer，每 5000 包一批）在单块 "
          f"{chunk['每块包数']:,} 包上耗时 {p['秒']:.1f} s，四类 JSONL 合计 "
          f"{p['四类JSONL字节']/1e6:.0f} MB，膨胀比约 "
          f"{p['四类JSONL字节']/chunk['每块字节']:.1f}×，Python 侧峰值 RSS 增量仅 {p['峰值RSS增量_MB']:.0f} MB。",
          "- 大体积中间文件量完即清理（磁盘只留小样本 tiers/2m、tiers/10m）；"
          "原始体积和逐块数据在 scale_gb_result.json / scale_gb_chunked_result.json，脚本可复现。", ""]

lines += ["## 判断", ""]
lines += ["1. 现有硬件单机**不能线速**处理 1 Gbps 全量流量：解析吞吐只有线速的百分之几，"
          "瓶颈是 tshark 字段解析的 CPU 单线程速度，不是磁盘。",
          "2. 单机**可以离线处理 GB 级**：分块后 1 GB 约 5 分钟跑完，峰值内存降到约 0.5 GB；"
          "实测单块 40 MB 峰值 547 MB，整份 100 MB 单次解析峰值 1126 MB，本机建议单块 ≤40 MB。",
          "3. 是否分布式/抽样：若目标是实时线速或每小时 GB 级持续流量，必须分布式拆分或采样；"
          "若目标是离线事后复现（小时级批处理），分块串行即可，不必引入集群。"
          "按 6.7× 膨胀比，1 GB PCAP 会产出约 6.7 GB JSONL，全量长期留存不现实，"
          "建议原始证据留 PCAP/少量样本 JSONL，查询库用 SQLite 汇总。", ""]

out = os.path.join(HERE, "scale_gb_结论.md")
with open(out, "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines))
print(out)
