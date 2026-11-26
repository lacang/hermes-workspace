#!/bin/bash
# 装 ESP-IDF 到 /opt/data/tools/esp-idf（后台，代理），供 soRound_os 编译
set -u
IDF=/opt/data/tools/esp-idf
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890
mkdir -p /opt/data/tools
echo "=== 下载 esp-idf (v5.3.2, 浅克隆) ==="
if [ ! -d "$IDF/.git" ]; then
  git clone --depth 1 --branch v5.3.2 https://github.com/espressif/esp-idf.git "$IDF" 2>&1 | tail -5
fi
cd "$IDF" || exit 1
echo "=== 安装 esp32s3 工具链 ==="
./install.sh esp32s3 2>&1 | tail -30
echo "=== 验证 ==="
. ./export.sh 2>/dev/null
idf.py --version 2>&1 | head -3
echo "=== IDF_DONE ==="
