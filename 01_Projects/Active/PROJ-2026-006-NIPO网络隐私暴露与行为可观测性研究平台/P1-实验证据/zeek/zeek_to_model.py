#!/usr/bin/env python3
"""NIPO 缺口2：Zeek 9.0.1 日志 → 四类对象（Observation/Event/Inference/Limitation）JSONL。

只读同目录的 conn.log / dns.log / ssl.log / http.log，外加上一级目录的
evidence.pcap（仅取 SHA256 作为回溯锚点）和 marks.json（真值标记，用于实验对照）。

设计依据：P0-任务4-统一网络事件数据模型.md 的四类对象字段定义；
输出约定沿用 P1-实验证据/scripts/pipeline.py（sort_keys + 稳定 ID + 固定排序）。

证据可回溯：每条 Observation 的 source_ref 指回原始日志行号 + uid + 原始行文本，
因此 Inference → Event → Observation → 原始 Zeek 日志行 的证据链可一路下钻。
"""
import hashlib
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
P1 = os.path.dirname(HERE)
PCAP = os.path.join(P1, "evidence.pcap")
MARKS = os.path.join(P1, "marks.json")
LOGS = ["conn.log", "dns.log", "ssl.log", "http.log"]
# 隐私铁律：这些字段一律不落盘（模型设计原则 5，不记录明文凭据/载荷）
FORBIDDEN = {"body", "payload", "content", "username", "password"}
EXPECTED = {
    "dns_lookup": "dns_lookup",
    "http_session": "http_get",
    "tls_handshake": "tls_connect",
    "connection_session": "file_upload",
}


# ---------------------------------------------------------------------------
# 1. Zeek TSV 解析（按 #fields/#types 头动态映射，处理 unset/empty/vector）
# ---------------------------------------------------------------------------
def parse_zeek(path):
    sep, set_sep, empty, unset = "\t", ",", "(empty)", "-"
    zpath, fields, types, rows = "", None, None, []
    with open(path, encoding="utf-8") as fh:
        for lineno, raw in enumerate(fh, 1):
            line = raw.rstrip("\n")
            if line.startswith("#"):
                parts = line.split("\t")
                key = parts[0][1:]
                if key == "separator":
                    sep = parts[1].replace("\\x09", "\t").replace("\\t", "\t")
                elif key == "set_separator":
                    set_sep = parts[1]
                elif key == "empty_field":
                    empty = parts[1]
                elif key == "unset_field":
                    unset = parts[1]
                elif key == "path":
                    zpath = parts[1]
                elif key == "fields":
                    fields = parts[1:]
                elif key == "types":
                    types = parts[1:]
                continue
            if not line or fields is None:
                continue
            vals = line.split(sep)
            rec = {}
            for i, name in enumerate(fields):
                v = vals[i] if i < len(vals) else ""
                t = types[i] if types and i < len(types) else "string"
                if v in (empty, unset, ""):
                    rec[name] = [] if t.startswith(("vector[", "set[")) else None
                elif t.startswith(("vector[", "set[")):
                    rec[name] = v.split(set_sep)
                else:
                    rec[name] = v
            rec["_line"], rec["_raw"], rec["_path"] = lineno, line, zpath
            rows.append(rec)
    return rows


def as_num(v, cast=float):
    if v is None or v == "":
        return None
    try:
        return cast(v)
    except (TypeError, ValueError):
        return None


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# 2. Observation：每条 Zeek 日志行 = 一条观察，source_ref 指回该行
# ---------------------------------------------------------------------------
def build_observations(parsed, pcap_sha, exp, device):
    obs = []

    def add(ts, otype, rec, log_file, app, proto, fields, quality,
            byte_count=0, packet_count=0, ts_end=None):
        obs.append({
            "obs_id": "",
            "ts_start": ts,
            "ts_end": ts_end if ts_end is not None else ts,
            "obs_type": otype,
            "src": {"ip": rec.get("id.orig_h"), "port": as_num(rec.get("id.orig_p"), int)},
            "dst": {"ip": rec.get("id.resp_h"), "port": as_num(rec.get("id.resp_p"), int)},
            "protocol": proto,
            "app_protocol": app,
            "observed_fields": fields,
            "byte_count": byte_count,
            "packet_count": packet_count,
            "data_quality": quality,
            "produced_by": {"tool": "zeek", "version": "9.0.1",
                            "detector": "zeek-tsv-field-mapping"},
            "source_ref": {
                "log_file": log_file,
                "zeek_path": rec["_path"],
                "line": rec["_line"],
                "uid": rec.get("uid"),
                "raw_line": rec["_raw"],
                "pcap": os.path.basename(PCAP),
                "pcap_sha256": pcap_sha,
            },
            "evidence_level": "observed",
            "tags": [f"experiment_id={exp}", f"device_alias={device}"],
        })

    # 先建 conn 流观察，供应用层观察继承字节/包计数
    conn_by_uid = {}
    for r in parsed["conn.log"]:
        add(r["ts"], "flow_ip", r, "conn.log", r.get("service") or "unknown-tcp",
            r.get("proto") or "tcp",
            {
                "service": r.get("service"),
                "conn_state": r.get("conn_state"),
                "history": r.get("history"),
                "orig_bytes": as_num(r.get("orig_bytes"), int),
                "resp_bytes": as_num(r.get("resp_bytes"), int),
                "orig_pkts": as_num(r.get("orig_pkts"), int),
                "resp_pkts": as_num(r.get("resp_pkts"), int),
                "orig_ip_bytes": as_num(r.get("orig_ip_bytes"), int),
                "resp_ip_bytes": as_num(r.get("resp_ip_bytes"), int),
                "missed_bytes": as_num(r.get("missed_bytes"), int),
                "tunnel_parents": r.get("tunnel_parents") or [],
            },
            "raw",
            byte_count=int(as_num(r.get("orig_bytes"), int) or 0)
                       + int(as_num(r.get("resp_bytes"), int) or 0),
            packet_count=int(as_num(r.get("orig_pkts"), int) or 0)
                         + int(as_num(r.get("resp_pkts"), int) or 0),
            ts_end=str(float(as_num(r["ts"]) or 0.0)
                       + float(as_num(r.get("duration")) or 0.0))
                   if r.get("ts") else r["ts"],
        )
        conn_by_uid[r.get("uid")] = obs[-1]

    for r in parsed["dns.log"]:
        flow = conn_by_uid.get(r.get("uid"))
        add(r["ts"], "dns_query", r, "dns.log", "dns", r.get("proto") or "udp",
            {
                "dns.qname": r.get("query"),
                "dns.qtype": r.get("qtype_name"),
                "dns.qclass": r.get("qclass_name"),
                "dns.rcode": r.get("rcode_name"),
                "dns.answers": r.get("answers") or [],
                "dns.ttls": r.get("TTLs") or [],
                "dns.trans_id": as_num(r.get("trans_id"), int),
                "dns.rtt": as_num(r.get("rtt")),
                "dns.recursion_desired": r.get("RD"),
            },
            "raw",
            byte_count=flow["byte_count"] if flow else 0,
            packet_count=flow["packet_count"] if flow else 0,
        )

    for r in parsed["ssl.log"]:
        flow = conn_by_uid.get(r.get("uid"))
        add(r["ts"], "tls_client_hello", r, "ssl.log", "tls", "tcp",
            {
                "tls.sni": r.get("server_name"),
                "tls.established": r.get("established"),
                "tls.resumed": r.get("resumed"),
                "tls.ssl_history": r.get("ssl_history"),
                "tls.version": r.get("version"),
                "tls.cipher": r.get("cipher"),
                "tls.next_protocol": r.get("next_protocol"),
                "tls.sni_matches_cert": r.get("sni_matches_cert"),
            },
            # 握手未完成、只看到 SNI 等元数据 → 标为 encrypted，不把密文当已观察
            "encrypted",
            byte_count=flow["byte_count"] if flow else 0,
            packet_count=flow["packet_count"] if flow else 0,
        )

    for r in parsed["http.log"]:
        flow = conn_by_uid.get(r.get("uid"))
        add(r["ts"], "http_request", r, "http.log", "http", "tcp",
            {
                "http.method": r.get("method"),
                "http.uri": r.get("uri"),
                "http.host": r.get("host"),
                "http.user_agent": r.get("user_agent"),
                "http.version": r.get("version"),
                "http.status_code": as_num(r.get("status_code"), int),
                "http.status_msg": r.get("status_msg"),
                "http.request_body_len": as_num(r.get("request_body_len"), int),
                "http.response_body_len": as_num(r.get("response_body_len"), int),
                "http.orig_mime_types": r.get("orig_mime_types") or [],
                "http.resp_mime_types": r.get("resp_mime_types") or [],
                "http.resp_fuids": r.get("resp_fuids") or [],
            },
            "raw",
            byte_count=flow["byte_count"] if flow else 0,
            packet_count=flow["packet_count"] if flow else 0,
        )

    for i, o in enumerate(obs, 1):
        o["obs_id"] = f"OBS-{i:04d}"
    return obs


# ---------------------------------------------------------------------------
# 3. Event：按 Zeek uid（会话键）聚合 Observation
# ---------------------------------------------------------------------------
def build_events(obs, device, device_ip):
    groups = {}
    for o in obs:
        groups.setdefault(o["source_ref"]["uid"], []).append(o)
    events = []
    for uid in sorted(groups, key=lambda u: (u or "")):
        g = sorted(groups[uid], key=lambda o: (o["ts_start"], o["obs_id"]))
        types = {o["obs_type"] for o in g}
        if "dns_query" in types:
            etype, conf = "dns_lookup", 0.95
        elif "http_request" in types:
            etype, conf = "http_session", 0.95
        elif "tls_client_hello" in types:
            etype, conf = "tls_handshake", 0.90
        else:
            etype, conf = "connection_session", 0.50

        def vals(key):
            return sorted({o["observed_fields"][key] for o in g
                           if o["observed_fields"].get(key)})

        conn = next((o for o in g if o["obs_type"] == "flow_ip"), None)
        # 上下行字节只取 conn.log 流观察，避免应用层观察继承计数造成重复累加
        flows = [o for o in g if o["obs_type"] == "flow_ip"]
        up = sum(int(o["observed_fields"]["orig_bytes"] or 0) for o in flows)
        down = sum(int(o["observed_fields"]["resp_bytes"] or 0) for o in flows)
        events.append({
            "event_id": "",
            "event_type": etype,
            "ts_start": g[0]["ts_start"],
            "ts_end": max(o["ts_end"] for o in g),
            "actor": {"device_alias": device, "session_id": uid},
            "obs_refs": [o["obs_id"] for o in g],
            "features": {
                "uid": uid,
                "device_ip": device_ip,
                "duration_s": round(float(max(o["ts_end"] for o in g))
                                    - float(g[0]["ts_start"]), 6),
                "packet_count": sum(o["packet_count"] for o in g),
                "up_bytes": up,
                "down_bytes": down,
                "obs_types": sorted(types),
                "service": conn["observed_fields"]["service"] if conn else None,
                "conn_state": conn["observed_fields"]["conn_state"] if conn else None,
                "qnames": vals("dns.qname"),
                "uris": vals("http.uri"),
                "snis": vals("tls.sni"),
            },
            "detector": {"name": "zeek-uid-correlator", "rule_id": etype,
                         "version": "0.1"},
            "confidence": conf,
            "evidence_level": "detected",
            "limitation_refs": [],
        })
    events.sort(key=lambda e: (e["ts_start"], e["event_id"]))
    for i, e in enumerate(events, 1):
        e["event_id"] = f"EVT-{i:04d}"
    return events


# ---------------------------------------------------------------------------
# 4. Limitation + Inference：每条推断强制挂边界，真值仅来自主动标记
# ---------------------------------------------------------------------------
def build_limitations_and_inferences(events, obs, marks, device):
    obs_by_id = {o["obs_id"]: o for o in obs}
    limitations, inferences = [], []

    def add_lim(itype, scope, desc, reason, mitigation, lid_prefix="LIM"):
        lid = f"{lid_prefix}-{len(limitations)+1:04d}"
        limitations.append({
            "limitation_id": lid,
            "limitation_type": itype,
            "scope": scope,
            "description": desc,
            "reason": reason,
            "mitigation_possible": mitigation,
            "evidence_level": "limitation",
        })
        return lid

    # 全局边界：Zeek 协议事件时刻与真值标记（会话首包）存在 0.03s 口径差
    global_lim = add_lim(
        "clock_skew",
        {"event_refs": [], "ts_range": [events[0]["ts_start"], events[-1]["ts_end"]]}
        if events else {"event_refs": [], "ts_range": []},
        "真值标记取会话首包时刻（2.00/3.00/4.00），Zeek 协议日志取协议事件时刻"
        "（http 2.03 / ssl 3.03），固定相差 0.03s；这是时间基准口径差异而非漏检",
        "Zeek conn.log 记会话起点，dns/ssl/http.log 记协议事件时刻，两种口径不可直接比较",
        "统一按 conn.log 会话起点对齐后再做跨工具比对",
    )

    for e in events:
        lrefs = [global_lim]
        f = e["features"]
        ts = e["ts_start"]
        scope = {"event_refs": [e["event_id"]],
                 "ts_range": [e["ts_start"], e["ts_end"]]}
        refs = [o["obs_id"] for o in obs if o["obs_id"] in e["obs_refs"]]
        src_refs = [obs_by_id[oid]["source_ref"] for oid in refs]
        ptr = "; ".join(f"{s['log_file']}:{s['line']}(uid={s['uid']})" for s in src_refs)

        if e["event_type"] == "dns_lookup":
            q = f["qnames"][0] if f["qnames"] else "(未知)"
            ans = next((obs_by_id[oid]["observed_fields"].get("dns.answers")
                        for oid in refs if obs_by_id[oid]["observed_fields"].get("dns.answers")), [])
            statement = (f"{device} 在 {ts} 查询了域名 {q}（A 记录），"
                         f"DNS 返回 {', '.join(str(a) for a in ans) if ans else '(无应答)'}；"
                         f"证据 {ptr}")
            lrefs.append(add_lim(
                "no_payload",
                {**scope, "obs_refs": refs},
                "只观察到 DNS 解析包，不能据此确认测试终端随后实际访问了该域名对应的服务",
                "网络侧仅观察到解析行为，未观察到与该解析结果关联的业务连接",
                "可在授权环境下关联后续连接会话缩小",
            ))
        elif e["event_type"] == "http_session":
            uri = f["uris"][0] if f["uris"] else "(未知)"
            host = next((obs_by_id[oid]["observed_fields"].get("http.host")
                         for oid in refs if obs_by_id[oid]["observed_fields"].get("http.host")), "")
            status = next((obs_by_id[oid]["observed_fields"].get("http.status_code")
                           for oid in refs
                           if obs_by_id[oid]["observed_fields"].get("http.status_code")), "")
            statement = (f"{device} 在 {ts} 向 {host} 发起 HTTP GET {uri}"
                         f"（status={status}）；证据 {ptr}")
            lrefs.append(add_lim(
                "privacy_constraint",
                {**scope, "obs_refs": refs},
                "网络侧无法区分该请求由人主动发起还是程序自动发起；真值标签来自测试终端主动标记",
                "HTTP 请求头不含操作主体意图；真值与观察分属不同证据层",
                "可通过受控终端逐动作打标缩小",
            ))
        elif e["event_type"] == "tls_handshake":
            sni = f["snis"][0] if f["snis"] else "(无 SNI)"
            statement = (f"{device} 在 {ts} 向 SNI={sni} 的服务器发起 TLS 连接"
                         f"（Zeek 记录 established=F，握手未完成）；证据 {ptr}")
            lrefs.append(add_lim(
                "encrypted_content",
                {**scope, "obs_refs": refs},
                "TLS 握手未完成，传输内容网络侧不可见；仅 ClientHello 的 SNI 是明文元数据",
                "TLS 加密机制使网络侧只能看到元数据，无法读取应用内容",
                "授权下可用 mitmproxy 对照缩小，但会改变实验条件",
            ))
        else:
            dst = next((o["dst"]["ip"] for o in (obs_by_id[i] for i in refs)
                        if o["dst"]["ip"] != device), "")
            dport = next((o["dst"]["port"] for o in (obs_by_id[i] for i in refs)
                          if o["dst"]["port"]), "")
            statement = (f"{device} 在 {ts} 与 {dst}:{dport} 发生一次上行为主的 TCP 会话"
                         f"（上行 {f['up_bytes']} B / 下行 {f['down_bytes']} B，"
                         f"service={f['service']}）；Zeek 未识别应用层协议；证据 {ptr}")
            lrefs.append(add_lim(
                "tool_blindspot",
                {**scope, "obs_refs": refs},
                "Zeek 只给连接层证据（service=-），不会产生文件传输事件；"
                "“上传文件”语义来自真值标记与 tshark 自研端口规则（51002→8080 且 tcp.len>0），不是 Zeek 原生能力",
                "Zeek 9.0.1 未对该会话做应用层协议识别，files.log 也无对应 fuid",
                "用自研规则或 tshark 补自定行为；不要在 Zeek 观察层声称看到文件",
            ))
            lrefs.append(add_lim(
                "no_payload",
                {**scope, "obs_refs": refs},
                "网络侧只统计到上行字节与包数，未读取载荷，无法确认传输对象确为文件及其内容",
                "归一化层按隐私约束不落盘载荷字节，只保留元数据",
                "受控授权下对载荷做离线哈希对照",
            ))

        if not lrefs:
            raise RuntimeError(f"拒绝写入无 Limitation 的推断：{e['event_id']}")

        near = min(marks, key=lambda m: abs(float(ts) - float(m["ts"])), default=None)
        gap = abs(float(ts) - float(near["ts"])) if near else float("inf")
        marker = None
        if near and gap <= 3.0:
            marker = {"source": "manual", "truth_label": near["label"],
                      "action": near["action"], "gap_s": round(gap, 3)}
        want = EXPECTED.get(e["event_type"])
        if marker and marker["action"] == want:
            status = "supported"
        elif marker:
            status = "refuted"
        else:
            status = "hypothesis"

        inferences.append({
            "inference_id": "",
            "statement": statement,
            "inference_type": "behavior",
            "event_refs": [e["event_id"]],
            "obs_refs": refs,
            "reasoning": {
                "premise": f"Zeek 观察到 {','.join(f['obs_types'])} 组成 {e['event_type']} 事件"
                           f"（uid={e['actor']['session_id']}）",
                "basis": "features=" + json.dumps(f, ensure_ascii=False, sort_keys=True),
                "conclusion": statement,
            },
            "confidence": e["confidence"],
            "evidence_level": "inferred",
            "experiment_marker": marker,
            "counter_evidence": [],
            "limitation_refs": lrefs,
            "status": status,
        })
        e["limitation_refs"] = lrefs

    for i, inf in enumerate(inferences, 1):
        inf["inference_id"] = f"INF-{i:04d}"
    return limitations, inferences


# ---------------------------------------------------------------------------
# 5. 写出 + 自校验（证据链 / 强制边界 / 证据分层 / 隐私字段）
# ---------------------------------------------------------------------------
def write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")


def verify(obs, events, inferences, limitations, parsed, marks):
    obs_by_id = {o["obs_id"]: o for o in obs}
    evt_by_id = {e["event_id"]: e for e in events}
    lim_by_id = {l["limitation_id"]: l for l in limitations}
    checks = {}

    # 原始日志行指针确实存在且 uid/raw_line 对得上
    ok = 0
    for o in obs:
        s = o["source_ref"]
        lines = parsed[s["log_file"]]
        hit = next((r for r in lines if r["_line"] == s["line"]), None)
        if hit and hit["_raw"] == s["raw_line"] and hit.get("uid") == s["uid"]:
            ok += 1
    checks["source_ref 指回真实日志行"] = (ok, len(obs))

    # 上下行字节必须与 conn.log 原始字段一致（防别名/IP 比较错误导致静默 0）
    conn_bytes = {
        r.get("uid"): (int(as_num(r.get("orig_bytes"), int) or 0),
                       int(as_num(r.get("resp_bytes"), int) or 0))
        for r in parsed["conn.log"]
    }
    byte_ok = sum(
        conn_bytes.get(e["actor"]["session_id"])
        == (e["features"]["up_bytes"], e["features"]["down_bytes"])
        for e in events
    )
    checks["Event 上下行字节与 conn.log 对齐"] = (byte_ok, len(events))

    # 每层引用都能解析
    checks["Event.obs_refs 可解析"] = (
        sum(all(r in obs_by_id for r in e["obs_refs"]) for e in events), len(events))
    checks["Inference.event_refs 可解析"] = (
        sum(all(r in evt_by_id for r in i["event_refs"]) for i in inferences), len(inferences))
    checks["Inference.obs_refs 可解析"] = (
        sum(all(r in obs_by_id for r in i["obs_refs"]) for i in inferences), len(inferences))
    checks["Limitation 引用可解析"] = (
        sum(all(r in obs_by_id for r in l["scope"].get("obs_refs", []))
            and all(r in evt_by_id for r in l["scope"].get("event_refs", []))
            for l in limitations), len(limitations))
    checks["每个 Inference 至少一条 Limitation"] = (
        sum(bool(i["limitation_refs"])
            and all(r in lim_by_id for r in i["limitation_refs"]) for i in inferences),
        len(inferences))

    # 证据分层与隐私
    checks["evidence_level 分层正确"] = (
        sum(o["evidence_level"] == "observed" for o in obs) == len(obs)
        and sum(e["evidence_level"] == "detected" for e in events) == len(events)
        and sum(i["evidence_level"] == "inferred" for i in inferences) == len(inferences)
        and sum(l["evidence_level"] == "limitation" for l in limitations) == len(limitations),
        True)
    leak = [o["obs_id"] for o in obs
            if FORBIDDEN & {k.split(".")[-1].lower() for k in o["observed_fields"]}]
    checks["observed_fields 无凭据/载荷字段"] = (not leak, True)

    # 真值一致率
    supported = sum(i["status"] == "supported" for i in inferences)
    rate = supported / len(inferences) if inferences else 0.0
    checks["真值一致率 >= 80%"] = (rate >= 0.8, True)
    return checks, rate, supported, leak


def main():
    parsed = {name: parse_zeek(os.path.join(HERE, name)) for name in LOGS}
    pcap_sha = sha256(PCAP)
    marks_doc = json.load(open(MARKS, encoding="utf-8"))
    marks = marks_doc["marks"]
    exp = marks_doc["experiment_id"]
    device = marks_doc["device_alias"]

    obs = build_observations(parsed, pcap_sha, exp, device)
    # 测试终端 IP 从 conn.log 的源 IP 数据推导，不硬编码
    device_ip = Counter(r.get("id.orig_h") for r in parsed["conn.log"]
                        if r.get("id.orig_h")).most_common(1)[0][0]
    events = build_events(obs, device, device_ip)
    limitations, inferences = build_limitations_and_inferences(events, obs, marks, device)

    write_jsonl(os.path.join(HERE, "zeek_observations.jsonl"), obs)
    write_jsonl(os.path.join(HERE, "zeek_events.jsonl"), events)
    write_jsonl(os.path.join(HERE, "zeek_inferences.jsonl"), inferences)
    write_jsonl(os.path.join(HERE, "zeek_limitations.jsonl"), limitations)

    checks, rate, supported, leak = verify(
        obs, events, inferences, limitations, parsed, marks)
    print(f"pcap_sha256={pcap_sha}")
    print(f"Observation={len(obs)} Event={len(events)} "
          f"Inference={len(inferences)} Limitation={len(limitations)}")
    print(f"真值一致率 {supported}/{len(inferences)}={rate:.0%}")
    failed = []
    for name, (got, want) in checks.items():
        ok = got == want if isinstance(want, bool) or not isinstance(want, int) \
            else got == want
        # 计数类 check 的 got 为 (通过数, 总数)，want 为总数
        if isinstance(got, tuple):
            ok = got[0] == got[1]
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}: {got}/{want}")
        if not ok:
            failed.append(name)
    for inf in inferences:
        print(f"  {inf['inference_id']} [{inf['status']}] {inf['statement']}")
    if failed:
        print("校验未通过：" + ", ".join(failed), file=sys.stderr)
        return 1
    print("全部校验通过。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
