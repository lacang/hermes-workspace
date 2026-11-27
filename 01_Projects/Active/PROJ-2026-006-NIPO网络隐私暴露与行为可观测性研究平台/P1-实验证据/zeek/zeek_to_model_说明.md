---
permalink: vault/01-projects/active/proj-2026-006-nipo-网络隐私暴露与行为可观测性研究平台/p1-实验证据/zeek/zeek-to-model
title: Zeek 日志到四类对象转换说明
type: note
---

# Zeek 日志接入 Observation/Event/Inference/Limitation

补的是 P0 任务 4 设计了四类对象、但 P1 流水线只有 tshark 侧能产出的问题。现在 Zeek 9.0.1 的日志也能走同一套对象模型，且每条记录都能下钻回原始日志行。

运行：在 `P1-实验证据/zeek/` 下执行 `python3 zeek_to_model.py`。只读 `conn.log`/`dns.log`/`ssl.log`/`http.log`，另取 `../evidence.pcap` 的 SHA256 与 `../marks.json` 的真值标记，不写回任何现有证据文件。可重复运行，输出确定性一致。

## 映射规则

- Observation：每条日志行一条，共 7 条。conn.log→flow_ip，dns.log→dns_query，ssl.log→tls_client_hello，http.log→http_request。字段按 P0 任务 4 定义填齐，`observed_fields` 随 obs_type 变化，TLS 因握手未完成标 `data_quality=encrypted`，只留 SNI 等元数据。凭据/载荷字段（username/password/body/payload）一律不落盘。
- Event：按 Zeek `uid`（会话键）聚合，共 4 条。有 dns_query→dns_lookup，有 http_request→http_session，有 tls_client_hello→tls_handshake，只有 conn 层→connection_session。`obs_refs` 指向构成它的观察，上下行字节直接取 conn.log 原始字段。
- Inference：每条 Event 一条行为判断，`event_refs`/`obs_refs` 构成回溯链。`experiment_marker` 只认 `marks.json` 的真值标记，真值来自测试终端主动打标，不是从流量里读出来的；4/4 与真值一致。
- Limitation：全局一条口径差异（真值取会话首包、Zeek 协议日志取协议事件时刻，差 0.03s），另按事件挂 `no_payload`/`privacy_constraint`/`encrypted_content`/`tool_blindspot`，共 6 条。每条 Inference 强制挂至少一条 Limitation。

## 证据指针

每条 Observation 的 `source_ref` 记录 `log_file` + `line`（原始行号）+ `uid` + `raw_line`（原始制表符行文本）+ PCAP 文件名与 SHA256。所以 `Inference → Event → Observation → 原始日志行` 可一路下钻，方向不可反推：观察层不写推断，推断层不冒充事实。

## 这个实验暴露的边界

8080 那条会话（uid C194MG1eIcbHKhDNJ7）Zeek 只给连接层证据：`service=-`、上行 117 B、下行 3 B，files.log 也没有对应 fuid。脚本因此把它标成 `connection_session` 而不是 `bulk_upload`，并挂 `tool_blindspot` Limitation 说明"上传文件"的语义来自真值标记与 tshark 自研端口规则，不是 Zeek 原生能力。这条正好坐实 P1 报告的分工：Zeek 负责标准协议事件，自定行为靠自研规则补，不必二选一。

## 产出文件

- `zeek_to_model.py`：转换脚本，自带 10 项自校验
- `zeek_observations.jsonl`：7 条观察
- `zeek_events.jsonl`：4 条事件
- `zeek_inferences.jsonl`：4 条推断
- `zeek_limitations.jsonl`：6 条边界

自校验结果：source_ref 7/7 命中原始行、字节数 4/4 对齐 conn.log、各层引用全部可解析、每条推断都有边界、无凭据/载荷字段、真值一致率 4/4，连续两次运行哈希一致。
