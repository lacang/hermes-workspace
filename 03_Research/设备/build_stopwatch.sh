#!/bin/bash
LOG=/opt/data/workspace/03_Research/设备/StopWatch-编译日志.md
SRC=/opt/data/workspace/03_Research/设备/stopwatch-src/codex-micro-stopwatch
exec > >(tee -a "$LOG") 2>&1
echo "# StopWatch 编译日志"
echo "开始: $(date '+%F %T')"
echo ""
echo "## 1. 装 PlatformIO"
python3 -m pip install --quiet --user platformio 2>&1 | tail -5
export PATH="$HOME/.local/bin:$PATH"
pio --version 2>&1
echo ""
echo "## 2. 检查 platformio.ini"
cat "$SRC/platformio.ini" | head -40
echo ""
echo "## 3. 编译(代理走框架下载)"
cd "$SRC"
HTTPS_PROXY=http://127.0.0.1:7890 HTTP_PROXY=http://127.0.0.1:7890 timeout 900 pio run 2>&1 | tail -40
echo ""
echo "## 4. 产物"
find "$SRC/.pio/build" -name '*.bin' -exec ls -lh {} \; 2>/dev/null
echo "结束: $(date '+%F %T')"
