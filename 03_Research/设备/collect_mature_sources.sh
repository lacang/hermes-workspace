#!/bin/bash
# 一次性后台：等 tinybit 拉完 + 多通道拉 soRound_os + 提取两套关键源码 + 输出判断材料
set -u
ROOT=/opt/data/workspace/03_Research/设备/stopwatch-src/mature-render
REPORT=/opt/data/workspace/03_Research/设备/成熟方案-源码判断材料.md
mkdir -p "$ROOT"

# 1. 等当前 tinybit 克隆完成（最多 180s）
for i in $(seq 1 36); do
  if ! ps aux | grep -q '[p]ull_mature_render'; then break; fi
  sleep 5
done
echo "tinybit 状态: $(find "$ROOT/tinybit5212" -type f 2>/dev/null | wc -l) files"

# 2. 多通道拉 soRound_os（最匹配的圆屏 C++/LVGL 方案）
echo "=== 拉 soRound_os ==="
D="$ROOT/soRound_os"; rm -rf "$D"
for url in \
  "https://ghproxy.net/https://github.com/soBigRice/soRound_os/archive/refs/heads/main.zip" \
  "https://codeload.github.com/soBigRice/soRound_os/zip/refs/heads/main"; do
  /usr/local/bin/python3 - "$D" "$url" <<'PY'
import sys, urllib.request, zipfile, io, os
D, url = sys.argv[1], sys.argv[2]
for proxy in [None, 'http://127.0.0.1:7890']:
    try:
        op = urllib.request.build_opener(urllib.request.ProxyHandler({'https':proxy,'http':proxy}) if proxy else urllib.request.build_opener())
        op.addheaders=[('User-Agent','Mozilla/5.0')]
        data = op.open(url, timeout=90).read()
        z = zipfile.ZipFile(io.BytesIO(data)); z.extractall(D)
        print('ZIP_OK', len(data), 'bytes', len(z.namelist()), 'files'); sys.exit(0)
    except Exception as e:
        print('FAIL', proxy, repr(e)[:70])
PY
  [ -d "$D" ] && [ "$(find "$D" -type f | wc -l)" -gt 5 ] && break
done
if [ ! -d "$D" ]; then
  echo "zip 都失败，试 git"; unset https_proxy http_proxy
  GIT_HTTP_VERSION=1.1 git -c http.postBuffer=524288000 clone --depth 1 https://github.com/soBigRice/soRound_os.git "$D" 2>&1 | tail -3
fi

# 3. 汇总判断材料
{
echo "# 成熟方案源码判断材料"
echo ""
echo "## tinybit/5212"
echo "文件数: $(find "$ROOT/tinybit5212" -type f 2>/dev/null | wc -l)"
echo "--- 绘制核心文件 ---"
find "$ROOT/tinybit5212" -type f \( -name '*.js' -o -name '*.jsx' -o -name '*.svg' -o -name '*.mc' -o -name '*.monkey' \) 2>/dev/null | head -30
echo "--- 盘面几何数据文件 ---"
find "$ROOT/tinybit5212" -type f \( -name '*.json' -o -name '*.ts' \) 2>/dev/null | head -20
echo ""
echo "## soRound_os"
echo "文件数: $(find "$ROOT/soRound_os" -type f 2>/dev/null | wc -l)"
echo "--- 顶层 ---"; ls "$ROOT/soRound_os" 2>/dev/null | head -20
echo "--- 表盘相关文件 ---"
find "$ROOT/soRound_os" -type f \( -iname '*dial*' -o -iname '*watch*' -o -iname '*clock*' -o -name '*.c' -o -name '*.cpp' \) 2>/dev/null | head -40
echo "--- platformio / CMake ---"; find "$ROOT/soRound_os" -name 'platformio.ini' -o -name 'CMakeLists.txt' 2>/dev/null | head -10
} > "$REPORT" 2>&1
echo "报告: $REPORT"
cat "$REPORT" | head -50
echo "=== DONE ==="
