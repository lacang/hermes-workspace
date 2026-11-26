#!/bin/bash
LOG=/opt/data/workspace/03_Research/设备/StopWatch-编译日志.md
SRC=/opt/data/workspace/03_Research/设备/stopwatch-src/codex-micro-stopwatch
PIO=/opt/data/tools/pio-venv/bin/pio
exec > >(tee -a "$LOG") 2>&1
echo ""
echo "=== 重新编译 $(date '+%F %T') ==="
echo "## PlatformIO: $($PIO --version 2>&1)"
cd "$SRC"
HTTPS_PROXY=http://127.0.0.1:7890 HTTP_PROXY=http://127.0.0.1:7890 \
https_proxy=http://127.0.0.1:7890 http_proxy=http://127.0.0.1:7890 \
PLATFORMIO_CORE_DIR=/opt/data/tools/.platformio \
timeout 900 $PIO run 2>&1 | tail -50
echo ""
echo "## 产物"
find "$SRC/.pio/build" -name '*.bin' -exec ls -lh {} \; 2>/dev/null
echo "结束: $(date '+%F %T')"
