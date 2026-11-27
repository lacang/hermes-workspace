---
audience: 机器+人
阶段: P1 缺口补齐 · 真实终端主动标记通道
性质: 设计 + 可复现实测
permalink: vault/01-projects/active/proj-2026-006-nipo-网络隐私暴露与行为可观测性研究平台/p1-实验证据/mark-channel
---

# P1 缺口 · 真实终端主动标记通道

> 证据档位：协议选型、字段定义、边界机制是**设计决策**；demo 的命中率、偏移估计、拒绝码是**本机真实执行输出**（见 demo_output.txt / boundary_output.txt / alignment_result.json）。未实测的部分在末尾"边界与未验证项"逐条列出，不把设计说成已证实事实。

## 结论

选 **HTTP POST**（JSON 体，端点 `POST /mark`），不选 UDP。理由按重要性排序：

1. **真实终端可达性**：浏览器 JS 没有原始 UDP socket；HTTP 用 `fetch()` 就能从真实浏览器/手机 WebView 发出。UDP 要写原生 App 或改系统权限，违背"授权终端开箱可上报"的目标。
2. **不静默丢标记**：标记是证据链里的真值标签（对应数据模型的 `experiment_marker`）。TCP/HTTP 有确认与重传，接收端回 `200 + ts_receiver`；UDP 丢了不知道，会直接让下游推断失去真值锚点而无人察觉。
3. **可审计**：JSON + 状态码 + 服务端落盘时间戳，逐条可复现、可对账；demo 已经把"发送留档 vs 接收落盘"做成 4/4 逐条核对。
4. **频率不匹配 UDP 的优势**：标记是离散事件（一次 DNS/一次上传一条），不是高吞吐遥测，无缓冲/乱序压力，UDP 的低开销没有收益。

代价：标记流量本身也会出现在同一段抓包里。真实实验应把标记通道放到独立管理网/独立网卡，避免污染证据流——这一条是部署约束，见末节。

## 数据形状

一条标记（`nipo.mark.v1`）：

| 字段 | 来源 | 含义 |
|---|---|---|
| schema | 终端 | 版本标识，拒绝未来不兼容版本 |
| mark_id | 终端 | 唯一标记号，用于对账 |
| experiment_id | 终端 | 实验批次，接收端强校验 |
| device_alias | 终端 | 授权设备别名，接收端白名单 |
| ts_terminal | 终端 | 事件发生时刻（终端钟，epoch 秒，浮点） |
| event_type | 终端 | 终端侧动作词汇：dns_lookup/http_get/tls_connect/file_upload… |
| label | 终端 | 人类可读描述（虚构测试对象，不含真实凭据） |
| produced_by | 终端 | 标明"主动授权上报"，与抓包派生数据区分 |

接收端在落盘时补：`ts_receiver`（服务端收到时刻）、`recv_seq`、`source_ip`、`evidence_level=marked`、`produced_by` 接收端组件名。它**不记录** User-Agent 或任何未声明的请求头——这是"不做隐蔽收集"的实现级约束。

标记与 PCAP 派生事件的词汇映射（依据 marks.json 与 events.jsonl 的实际取值）：

```
dns_lookup  -> dns_lookup
http_get    -> http_session
tls_connect -> tls_handshake
file_upload -> bulk_upload
```

## 时间窗对齐方法

终端钟与采集钟有偏移 S。对一条已匹配的标记/事件对：

```
delta = ts_terminal - event.ts_start  ≈  S + 会话建立延迟(亚秒)
S_hat = median(delta)                # 中位抗单点抖动
ts_corrected = ts_terminal - S_hat
命中条件: event.ts_start - 0.5 <= ts_corrected <= event.ts_end + 0.5
```

初筛用 ±60s 时间窗 + 同类事件 + 同设备 + 一事件只被一标记占用，避免串到别的会话。`align_check.py` **不读取**发送端注入的偏移值，S_hat 完全从数据估计。

## 实测结果（本机真实执行）

```
发送端：4/4 条标记被接收端 200 确认
初筛命中（同类 + ±60s）：4/4
校正前落在事件窗内（±0.5s）：0/4      ← 说明确有偏移，不是"本来就对齐"
估计时钟偏移：37.470000 s             ← 注入值 37.5s，仅发送端知道
校正后命中：4/4 (100%)
残差：dns +0.030s，其余 0.000s        ← 会话首包相对标记时刻的亚秒级延迟
alignment_result.json sha256 = e7a6e1e25aaa2e040a1ae9df3a69c448f763525cd022ccc7ca1d3115eefc6dfc
```

重跑核对：连续两次 `run_demo.sh`，`alignment_result.json` **字节级一致**；发送/接收各 4 条。`marks_received.jsonl` 里的 `ts_receiver` 是真实挂钟时间，每次不同，不参与对齐，故不要求稳定。

边界验证（黑盒 HTTP，5 条非法 + 1 条合法）：

```
错误 token       -> 401 token_rejected
未授权设备       -> 403 device_not_authorized
非白名单事件类型 -> 400 event_type_not_allowed
schema 不匹配    -> 400 schema_mismatch
缺必填字段       -> 400 missing_fields
合法标记         -> 200 ok
落盘核对：1 条，且 mark_id=MK-B-06（非法请求全部未落盘）
```

这说明"授权设备 + 虚构凭据 + 显式上报"是代码 enforced 的，不是文档声明。

## 怎么跑

在 `P1-实验证据/mark_channel/` 下：

```bash
bash run_demo.sh            # 一键：起接收端 -> 发 4 条 -> 对齐验证；输出写入 demo_output.txt
python3 boundary_check.py   # 授权/凭据边界黑盒验证；输出写入 boundary_output.txt
```

单独跑也可以：`python3 mark_receiver.py --port 8766 --out marks_received.jsonl` 起服务（默认只监听 127.0.0.1），另一个终端 `python3 mark_sender.py` 发送，`python3 align_check.py` 对账。端口被占用时给三者/pass `--port` 或 `--receiver` 指定同一空闲端口。仅用 Python 3 标准库，无第三方依赖。

真实浏览器/手机 WebView 的等价上报（凭据须替换为实验授权流程签发的值）：

```js
await fetch("http://<采集端>:8766/mark", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
    "X-NIPO-Mark-Token": "<实验授权签发的凭据>"
  },
  body: JSON.stringify({
    schema: "nipo.mark.v1",
    mark_id: "MK-<设备>-<序号>",
    experiment_id: "NIPO-P1-EXP-001",
    device_alias: "<授权设备别名>",
    ts_terminal: Date.now() / 1000,
    event_type: "http_get",
    label: "<用户可理解的虚构事件描述>"
  })
});
```

## 边界与未验证项

这些是设计取舍或未实测项，明确列出，不冒充已证实：

- **冷启动偏移未解决**：本 demo 的偏移估计用了已有 marks.json 作为"已知真值"来配对。真实首次实验若没有预先标注，S 需要独立时间源（NTP/PTP 对时，或一次往返探测）才能估计。当前脚本不解决无先验标注的冷启动对时。
- **发送延迟未单独测量**：`ts_receiver - ts_terminal` = 偏移 + 事件到上报的应用延迟 + 网络延迟。对齐只用 `ts_terminal`，把这些延迟并入了残差；dns 那 +0.030s 就是会话首包相对标记时刻的差。要拆分需终端记录"事件发生→发出"的内部耗时，当前未做。
- **样本是合成流量**：对齐对象是 `gen_pcap.py` 生成的 4 条事件，不是真实终端抓包。线速/GB 级下的标记到达顺序、乱序、重传行为未验证。
- **通道流量污染证据流**：demo 走回环口，不进 evidence.pcap；真实部署若与抓包同网段，标记 POST 包会被抓进去。用独立管理网/网卡规避，尚未实测该部署。
- **凭据是静态共享串**：demo 的 `NIPO-FICTIONAL-DEMO-TOKEN-0001` 是虚构常量，只为演示形状。真实部署须一机一密、可轮换、走 TLS；本实现未含 TLS 与凭据分发。
- **事件类型白名单固定**：新行为类别要接入需改 `--event-types` 或代码常量，尚无动态注册机制。

## 文件清单

- 脚本：`mark_receiver.py`、`mark_sender.py`、`align_check.py`、`boundary_check.py`、`run_demo.sh`
- 实测输出：`demo_output.txt`、`boundary_output.txt`、`alignment_result.json`、`receiver.log`、`boundary_receiver.log`
- 逐条证据：`marks_sent.jsonl`（4 条发送留档）、`marks_received.jsonl`（4 条接收落盘）、`boundary_received.jsonl`（1 条合法落盘，非法请求未落盘）
- 本文：`README.md`

未改动 `P1-实验证据/` 下任何既有文件（marks.json / events.jsonl / evidence.pcap 等只读引用）。
