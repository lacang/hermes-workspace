#!/bin/bash
# 多方式拉 tinybit/5212，拿可复用的矢量盘面绘制资产
set -u
D=/opt/data/workspace/03_Research/设备/stopwatch-src/tinybit5212
mkdir -p "$D"
cd "$D"
echo "=== 方式1: codeload zip ==="
if curl -sSL --max-time 90 -x http://127.0.0.1:7890 "https://codeload.github.com/tinybit/5212/zip/refs/heads/main" -o /tmp/5212.zip 2>/tmp/e1 && [ -s /tmp/5212.zip ]; then
  echo "codeload OK $(stat -c%s /tmp/5212.zip) bytes"; unzip -q -o /tmp/5212.zip -d "$D" 2>&1 | head -3
elif [ -s /tmp/5212.zip ]; then echo "codeload 文件异常 $(stat -c%s /tmp/5212.zip)"; fi
echo "=== 方式2: 直连 codeload (不走代理) ==="
if [ ! -d "$D/5212-main" ]; then
  curl -sSL --max-time 90 "https://codeload.github.com/tinybit/5212/zip/refs/heads/main" -o /tmp/5212b.zip 2>/tmp/e2
  [ -s /tmp/5212b.zip ] && { echo "直连 OK $(stat -c%s /tmp/5212b.zip)"; unzip -q -o /tmp/5212b.zip -d "$D" 2>&1 | head -3; }
fi
echo "=== 结果结构 ==="
find "$D" -maxdepth 4 -type f 2>/dev/null | head -60
echo "=== 盘面/绘图源码 ==="
find "$D" -type f \( -name '*.svg' -o -name '*.png' -o -name '*.js' -o -name '*.py' -o -name '*.json' \) 2>/dev/null | head -40
echo "=== DONE ==="
