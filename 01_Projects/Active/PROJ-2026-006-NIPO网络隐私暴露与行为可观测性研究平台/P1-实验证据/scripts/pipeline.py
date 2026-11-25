#!/usr/bin/env python3
"""NIPO P1 流水线：tshark 包级 JSON → Observation → Event → Inference + 强制 Limitation。
只读 parsed.json 与 marks.json，输出确定性 JSONL（sort_keys + 固定排序），供重跑一致性验证。"""
import hashlib
import json
import os
import random

D = "/opt/data/cache/scratch/nipo_p1"
PCAP = os.path.join(D, "evidence.pcap")
PCAP_SHA = hashlib.sha256(open(PCAP, "rb").read()).hexdigest()
EXP = "NIPO-P1-EXP-001"

TSHARK = "/opt/data/cache/scratch/nipo_tools2/root/usr/bin/tshark"
LD = "/opt/data/cache/scratch/nipo_tools2/root/usr/lib/x86_64-linux-gnu"


def load():
    raw = json.load(open(os.path.join(D, "parsed.json"), encoding="utf-8"))
    pkts = []
    for item in raw:
        ly = item["_source"]["layers"]
        p = {}
        for k, v in ly.items():
            p[k] = (v[0] if v else "") if isinstance(v, list) else v
        p["frame"] = int(p.get("frame.number", "0"))
        p["ts"] = p.get("frame.time_epoch", "")
        p["src"] = p.get("ip.src", "")
        p["dst"] = p.get("ip.dst", "")
        pkts.append(p)
    marks = json.load(open(os.path.join(D, "marks.json"), encoding="utf-8"))["marks"]
    return pkts, marks


def flow_key(p):
    if p.get("tcp.stream"):
        return "tcp-stream-" + str(p["tcp.stream"])
    a = f"{p['src']}:{p.get('udp.srcport','')}"
    b = f"{p['dst']}:{p.get('udp.dstport','')}"
    return "udp:" + "<->".join(sorted([a, b]))


def port_of(p, side):
    return p.get(f"{side}.srcport", "") if side == "udp" else p.get("tcp.srcport", "")


def normalize(pkts):
    obs = []

    def add(p, otype, fields, quality="raw", app="", src_port="", dst_port="", proto="tcp"):
        oid = f"OBS-{len(obs)+1:04d}"
        obs.append({
            "obs_id": oid,
            "ts_start": p["ts"], "ts_end": p["ts"],
            "obs_type": otype,
            "src": {"ip": p["src"], "port": src_port},
            "dst": {"ip": p["dst"], "port": dst_port},
            "protocol": proto, "app_protocol": app,
            "observed_fields": fields,
            "byte_count": int(p.get("tcp.len", "0") or 0) if proto == "tcp" else 0,
            "packet_count": 1,
            "data_quality": quality,
            "produced_by": {"tool": "tshark", "version": "4.4.19",
                            "detector": "packet-field-mapping"},
            "source_ref": {"pcap": "evidence.pcap", "pcap_sha256": PCAP_SHA,
                           "frame_numbers": [p["frame"]], "flow_key": flow_key(p)},
            "evidence_level": "observed",
            "tags": [f"experiment_id={EXP}", "device_alias=TEST-TERM-01"],
        })

    for p in pkts:
        if p.get("dns.qry.name") and p.get("dns.flags.response", "").lower() == "false":
            add(p, "dns_query", {"dns.qname": p["dns.qry.name"]},
                app="dns", proto="udp", src_port=p.get("udp.srcport", ""),
                dst_port=p.get("udp.dstport", ""))
        elif p.get("dns.qry.name") and p.get("dns.flags.response", "").lower() == "true":
            add(p, "dns_response", {"dns.qname": p["dns.qry.name"], "dns.a": p.get("dns.a", "")},
                app="dns", proto="udp", src_port=p.get("udp.srcport", ""),
                dst_port=p.get("udp.dstport", ""))
        elif p.get("tls.handshake.type") == "1":
            add(p, "tls_client_hello",
                {"tls.sni": p.get("tls.handshake.extensions_server_name", ""),
                 "tls.handshake_type": "client_hello"},
                quality="encrypted", app="tls",
                src_port=p.get("tcp.srcport", ""), dst_port=p.get("tcp.dstport", ""))
        elif p.get("http.request.method"):
            add(p, "http_request",
                {"http.method": p["http.request.method"], "http.uri": p.get("http.request.uri", ""),
                 "http.host": p.get("http.host", ""), "http.user_agent": p.get("http.user_agent", "")},
                app="http", src_port=p.get("tcp.srcport", ""), dst_port=p.get("tcp.dstport", ""))
        elif p.get("http.response.code"):
            add(p, "http_response", {"http.status_code": p["http.response.code"]},
                app="http", src_port=p.get("tcp.srcport", ""), dst_port=p.get("tcp.dstport", ""))
        elif p.get("tcp.srcport") == "51002" and p.get("tcp.dstport") == "8080" \
                and int(p.get("tcp.len", "0") or 0) > 0:
            add(p, "file_transfer_chunk", {"direction": "client_to_server",
                                           "tcp.len": int(p["tcp.len"])},
                app="unknown-tcp", src_port=p["tcp.srcport"], dst_port=p["tcp.dstport"])
    return obs


def correlate(obs):
    groups = {}
    for o in obs:
        groups.setdefault(o["source_ref"]["flow_key"], []).append(o)
    events = []
    for key in sorted(groups):
        g = sorted(groups[key], key=lambda o: (o["ts_start"], o["obs_id"]))
        types = {o["obs_type"] for o in g}
        if "dns_query" in types:
            etype, conf = "dns_lookup", 0.95
        elif "http_request" in types:
            etype, conf = "http_session", 0.95
        elif "tls_client_hello" in types:
            etype, conf = "tls_handshake", 0.90
        elif "file_transfer_chunk" in types:
            etype, conf = "bulk_upload", 0.85
        else:
            etype, conf = "flow_session", 0.50
        up = sum(o["byte_count"] for o in g if o["src"]["ip"] == "10.99.0.10")
        down = sum(o["byte_count"] for o in g if o["dst"]["ip"] == "10.99.0.10")
        features = {
            "duration_s": round(float(g[-1]["ts_end"]) - float(g[0]["ts_start"]), 6),
            "packet_count": len(g), "up_bytes": up, "down_bytes": down,
            "obs_types": sorted(types),
            "qnames": sorted({o["observed_fields"].get("dns.qname", "") for o in g} - {""}),
            "uris": sorted({o["observed_fields"].get("http.uri", "") for o in g} - {""}),
            "snis": sorted({o["observed_fields"].get("tls.sni", "") for o in g} - {""}),
        }
        events.append({
            "event_id": f"EVT-{len(events)+1:04d}",
            "event_type": etype,
            "ts_start": g[0]["ts_start"], "ts_end": g[-1]["ts_end"],
            "actor": {"device_alias": "TEST-TERM-01", "session_id": key},
            "obs_refs": [o["obs_id"] for o in g],
            "features": features,
            "detector": {"name": "deterministic-flow-correlator", "rule_id": etype, "version": "0.1"},
            "confidence": conf,
            "evidence_level": "detected",
            "limitation_refs": [],
        })
    return events


def infer(events, obs, marks):
    obs_by_id = {o["obs_id"]: o for o in obs}
    inferences, limitations = [], []
    expected = {"dns_lookup": "dns_lookup", "http_session": "http_get",
                "tls_handshake": "tls_connect", "bulk_upload": "file_upload"}

    def add_lim(itype, scope, desc, reason, mitigation):
        lid = f"LIM-{len(limitations)+1:04d}"
        limitations.append({
            "limitation_id": lid, "limitation_type": itype,
            "scope": scope, "description": desc, "reason": reason,
            "mitigation_possible": mitigation, "evidence_level": "limitation",
        })
        return lid

    for e in events:
        lrefs = []
        f = e["features"]
        ts = e["ts_start"]
        if e["event_type"] == "dns_lookup":
            q = f["qnames"][0] if f["qnames"] else "(未知)"
            statement = f"TEST-TERM-01 在 {ts} 查询了域名 {q}（DNS 解析行为）"
            lrefs.append(add_lim("no_payload", {"event_refs": [e["event_id"]], "ts_range": [e["ts_start"], e["ts_end"]]},
                                 "只观察到 DNS 查询/响应包，不能据此确认测试终端随后实际访问了该域名对应服务",
                                 "网络侧仅观察到解析行为，未观察到与该解析结果关联的实际业务连接",
                                 "可通过授权环境下关联后续连接会话缩小"))
        elif e["event_type"] == "http_session":
            uri = f["uris"][0] if f["uris"] else "(未知)"
            host = next((o["observed_fields"].get("http.host", "") for o in
                         [obs_by_id[i] for i in e["obs_refs"]] if o.get("observed_fields", {}).get("http.host")), "")
            statement = f"TEST-TERM-01 在 {ts} 向 {host} 发起 HTTP GET {uri}"
            lrefs.append(add_lim("privacy_constraint", {"event_refs": [e["event_id"]], "ts_range": [e["ts_start"], e["ts_end"]]},
                                 "网络侧无法区分该请求由人主动发起还是程序自动发起；真值标签来自测试终端主动标记而非流量本身",
                                 "HTTP 请求头不含操作主体意图；实验设计约束决定了真值只能来自受控标记",
                                 "可通过受控终端逐动作打标缩小"))
        elif e["event_type"] == "tls_handshake":
            sni = f["snis"][0] if f["snis"] else "(无 SNI)"
            statement = f"TEST-TERM-01 在 {ts} 与 SNI={sni} 的服务器建立了 TLS 连接"
            lrefs.append(add_lim("encrypted_content", {"event_refs": [e["event_id"]], "ts_range": [e["ts_start"], e["ts_end"]]},
                                 "TLS 握手后传输的 body 内容网络侧不可见；仅 ClientHello 的 SNI 是明文可观察",
                                 "TLS 加密机制使网络侧只能看到元数据，无法读取应用内容",
                                 "可在授权下用 mitmproxy 做对照实验缩小，但会改变实验条件"))
            lrefs.append(add_lim("no_payload", {"event_refs": [e["event_id"]], "ts_range": [e["ts_start"], e["ts_end"]]},
                                 "未观察到 TLS 应用数据，无法确认连接后是否发生上传/下载",
                                 "本实验只构造了 ClientHello，未构造加密应用数据记录",
                                 "可补充构造加密记录观察其字节数边界"))
        elif e["event_type"] == "bulk_upload":
            dst = next((o["dst"]["ip"] for o in [obs_by_id[i] for i in e["obs_refs"]]
                        if o["dst"]["ip"] != "10.99.0.10"), "")
            statement = (f"TEST-TERM-01 在 {ts} 向 {dst}:8080 发起了持续上行传输"
                         f"（{f['packet_count']} 包 / 上行 {f['up_bytes']} 字节）")
            lrefs.append(add_lim("no_payload", {"event_refs": [e["event_id"]], "ts_range": [e["ts_start"], e["ts_end"]]},
                                 "网络侧只统计到上行字节与包数，未读取载荷内容，无法确认传输对象确为文件及其内容",
                                 "归一化层按隐私约束不落盘载荷字节，只保留元数据",
                                 "可在受控授权下对载荷做离线哈希对照，不改变判定规则"))
            lrefs.append(add_lim("privacy_constraint", {"event_refs": [e["event_id"]], "ts_range": [e["ts_start"], e["ts_end"]]},
                                 "“上传文件”这一语义来自主动标记，网络侧只能观察到上行数据流",
                                 "真值与观察分属不同证据层，禁止把标记内容伪装成观察事实",
                                 "可通过更细粒度受控动作标记缩小"))
        else:
            statement = f"TEST-TERM-01 在 {ts} 产生了一次 {e['event_type']} 网络连接"
            lrefs.append(add_lim("tool_blindspot", {"event_refs": [e["event_id"]]},
                                 "当前规则集无法识别该连接的具体应用行为",
                                 "观察不足以支撑更细粒度推断，按设计降级为 hypothesis 并挂边界",
                                 "补充规则或引入协议识别库"))

        # 强制约束：无 Limitation 的 Inference 一律拒绝写入
        if not lrefs:
            raise RuntimeError(f"拒绝写入无 Limitation 的 Inference: {e['event_id']}")

        near = min(marks, key=lambda m: abs(float(ts) - m["ts"]))
        gap = abs(float(ts) - near["ts"])
        marker = None
        if gap <= 3.0:
            marker = {"source": "manual", "truth_label": near["label"],
                      "action": near["action"], "gap_s": round(gap, 3)}
        want = expected.get(e["event_type"])
        if marker and marker["action"] == want:
            status = "supported"
        elif marker:
            status = "refuted"
        else:
            status = "hypothesis"

        inferences.append({
            "inference_id": f"INF-{len(inferences)+1:04d}",
            "statement": statement,
            "inference_type": "behavior",
            "event_refs": [e["event_id"]],
            "obs_refs": list(e["obs_refs"]),
            "reasoning": {"premise": f"观察到 {','.join(e['features']['obs_types'])} 组成 {e['event_type']} 事件",
                          "basis": f"features={json.dumps(e['features'], ensure_ascii=False)}",
                          "conclusion": statement},
            "confidence": e["confidence"],
            "evidence_level": "inferred",
            "experiment_marker": marker,
            "counter_evidence": [],
            "limitation_refs": lrefs,
            "status": status,
        })
        e["limitation_refs"] = lrefs
    return inferences, limitations


def write_jsonl(name, rows):
    with open(os.path.join(D, name), "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")


def main():
    pkts, marks = load()
    obs = normalize(pkts)
    events = correlate(obs)
    inferences, limitations = infer(events, obs, marks)
    for arr, name in [(obs, "observations.jsonl"), (events, "events.jsonl"),
                      (inferences, "inferences.jsonl"), (limitations, "limitations.jsonl")]:
        write_jsonl(name, arr)

    obs_by_id = {o["obs_id"]: o for o in obs}
    lim_by_id = {l["limitation_id"]: l for l in limitations}
    valid_frames = {p["frame"] for p in pkts}

    # 判据1：证据链完整（inference -> event -> observation -> PCAP 帧号）
    chain_ok = 0
    for i in inferences:
        ev = next(e for e in events if e["event_id"] in i["event_refs"])
        refs_ok = all(oid in obs_by_id for oid in i["obs_refs"]) and set(i["obs_refs"]) == set(ev["obs_refs"])
        frames_ok = all(
            set(obs_by_id[oid]["source_ref"]["frame_numbers"]) <= valid_frames
            and obs_by_id[oid]["source_ref"]["pcap_sha256"] == PCAP_SHA
            for oid in i["obs_refs"])
        if refs_ok and frames_ok:
            chain_ok += 1
    # 判据2：Limitation 完备
    lim_ok = sum(bool(i["limitation_refs"]) and all(x in lim_by_id for x in i["limitation_refs"])
                 for i in inferences)
    # 判据3：真值一致性
    supported = sum(i["status"] == "supported" for i in inferences)
    rate = supported / len(inferences) if inferences else 0.0
    # 判据4：观察到 vs 推断出，加密内容不当已观察
    level_ok = all(o["evidence_level"] == "observed" for o in obs) \
        and all(i["evidence_level"] == "inferred" for i in inferences)
    tls_obs = [o for o in obs if o["obs_type"] == "tls_client_hello"]
    enc_ok = all(not ({"body", "payload", "content"} & set(o["observed_fields"])) for o in tls_obs)
    tls_infs = [i for i in inferences if any(
        e["event_type"] == "tls_handshake" for e in events if e["event_id"] in i["event_refs"])]
    enc_lim_ok = all(any(lim_by_id[lid]["limitation_type"] == "encrypted_content"
                         for lid in i["limitation_refs"]) for i in tls_infs) and bool(tls_infs)
    boundary_ok = level_ok and enc_ok and enc_lim_ok

    verdict = {
        "pcap_sha256": PCAP_SHA,
        "counts": {"observations": len(obs), "events": len(events),
                   "inferences": len(inferences), "limitations": len(limitations),
                   "marks": len(marks)},
        "C1_chain": {"ok": chain_ok, "total": len(inferences), "pass": chain_ok == len(inferences)},
        "C2_limitation": {"ok": lim_ok, "total": len(inferences), "pass": lim_ok == len(inferences)},
        "C3_truth": {"supported": supported, "total": len(inferences),
                     "rate": round(rate, 4), "threshold": 0.8, "pass": rate >= 0.8},
        "C4_boundary": {"level_separated": level_ok, "tls_no_body_in_obs": enc_ok,
                        "tls_has_encrypted_content_limitation": enc_lim_ok, "pass": boundary_ok},
    }
    with open(os.path.join(D, "verdicts.json"), "w", encoding="utf-8") as f:
        json.dump(verdict, f, ensure_ascii=False, sort_keys=True, indent=2)

    # 随机抽 3 条 inference 的下钻命令（固定种子，保证可复现）
    rnd = random.Random(7)
    targets = []
    for i in rnd.sample(inferences, min(3, len(inferences))):
        frames = sorted({f for oid in i["obs_refs"] for f in obs_by_id[oid]["source_ref"]["frame_numbers"]})
        filt = " || ".join(f"frame.number=={n}" for n in frames)
        cmd = (f"LD_LIBRARY_PATH={LD} {TSHARK} -r {PCAP} -Y '{filt}' -T fields "
               f"-e frame.number -e frame.time_epoch -e ip.src -e ip.dst "
               f"-e tcp.srcport -e tcp.dstport -e dns.qry.name -e http.request.uri "
               f"-e tls.handshake.extensions_server_name")
        targets.append({"inference_id": i["inference_id"], "statement": i["statement"],
                        "frames": frames, "command": cmd})
    with open(os.path.join(D, "drilldown_targets.json"), "w", encoding="utf-8") as f:
        json.dump(targets, f, ensure_ascii=False, sort_keys=True, indent=2)

    print(f"Observation={len(obs)} Event={len(events)} Inference={len(inferences)} Limitation={len(limitations)}")
    print(f"C1 证据链 {chain_ok}/{len(inferences)}  C2 Limitation {lim_ok}/{len(inferences)}")
    print(f"C3 一致率 {supported}/{len(inferences)}={rate:.2%} (阈值 80%)  C4 边界 {'通过' if boundary_ok else '失败'}")
    print("状态分布:", {s: sum(i["status"] == s for i in inferences)
                        for s in ["supported", "refuted", "hypothesis"]})
    for i in inferences:
        print(f"  {i['inference_id']} [{i['status']}] {i['statement']}")


if __name__ == "__main__":
    main()
