#!/bin/bash
# 下载 GhostESP CardputerADV 最新预编译包并解包
set -u
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890
OUT=/opt/data/workspace/03_Research/设备/固件包/GhostESP
mkdir -p "$OUT/cardputer"
cd "$OUT/cardputer"
URL="https://github.com/GhostESP-Revival/GhostESP/releases/download/v2.2.3-pre4/CardputerADV.zip"
echo "=== 下载 CardputerADV.zip ==="
curl -fL --retry 3 --max-time 300 "$URL" -o CardputerADV.zip
echo "rc=$? size=$(stat -c%s CardputerADV.zip 2>/dev/null)"
echo "=== 解包 ==="
python3 -c "import zipfile; zipfile.ZipFile('CardputerADV.zip').extractall('fw')" 2>&1
find fw -type f | head -40
echo "=== 文件详情 ==="
find fw -type f -exec ls -lh {} \; | head -40
echo "=== DONE ==="
