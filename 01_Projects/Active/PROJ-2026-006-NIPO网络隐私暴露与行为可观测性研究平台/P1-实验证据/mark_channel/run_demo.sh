#!/usr/bin/env bash
# NIPO P1 真实终端主动标记通道 · 最小本地 demo
# 用法：bash run_demo.sh   （全部输出同时写入 demo_output.txt）
# 只在 mark_channel/ 目录内写文件；不碰串口、不改 P1-实验证据 下的既有证据。
set -euo pipefail
cd "$(dirname "$0")"

PORT="${PORT:-8766}"
MAX_MARKS="${MAX_MARKS:-4}"
SKEW="${SKEW:-37.5}"   # 仅发送端持有；align_check.py 不读取此值

echo "============================================================"
echo "NIPO P1 · 真实终端主动标记通道 最小 demo"
echo "协议：HTTP POST /mark（JSON 体）；凭据：虚构演示 token"
echo "注入设备时钟偏移：${SKEW}s（仅发送端知道，对齐脚本从数据独立估计）"
echo "============================================================"

echo "【1】启动接收端（127.0.0.1:${PORT}/mark，收满 ${MAX_MARKS} 条自动停机）"
python3 mark_receiver.py --port "$PORT" --max-marks "$MAX_MARKS" \
    --out marks_received.jsonl > receiver.log 2>&1 &
RPID=$!

# 等 /health 就绪，避免发送端抢跑。
python3 - "$PORT" <<'PY'
import sys, time, urllib.request
port = sys.argv[1]
for _ in range(200):
    try:
        urllib.request.urlopen("http://127.0.0.1:%s/health" % port, timeout=0.5).read()
        sys.exit(0)
    except Exception:
        time.sleep(0.05)
sys.stderr.write("接收端未就绪\n")
sys.exit(1)
PY
echo "接收端已就绪（详见 receiver.log）"

echo "【2】发送端上报（复用已有 marks.json 作为授权终端的真值事件）"
python3 mark_sender.py --receiver "http://127.0.0.1:${PORT}/mark" \
    --skew "$SKEW" --out marks_sent.jsonl

wait "$RPID" || true

echo "【3】按时间窗对齐验证（接收标记 vs PCAP 派生 events.jsonl）"
python3 align_check.py --received marks_received.jsonl \
    --events ../events.jsonl --out alignment_result.json

echo "【完成】产物：marks_sent.jsonl / marks_received.jsonl / alignment_result.json / receiver.log"
