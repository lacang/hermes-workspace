#!/bin/bash
# 路线2：多方式拉取成熟表盘渲染项目源码（不自己画）
set -u
D=/opt/data/workspace/03_Research/设备/stopwatch-src/mature-render
mkdir -p "$D"; cd "$D"
try_git() {
  local name=$1 url=$2
  echo "=== git $name <- $url ==="
  rm -rf "$name"
  for proxy in "http://127.0.0.1:7890" ""; do
    if [ -n "$proxy" ]; then export https_proxy=$proxy http_proxy=$proxy; else unset https_proxy http_proxy; fi
    GIT_HTTP_VERSION=1.1 git -c http.postBuffer=524288000 clone --depth 1 "$url" "$name" 2>&1 | tail -3
    [ -d "$name" ] && { echo "GIT_OK $name (proxy=${proxy:-none})"; return 0; }
  done
  echo "GIT_FAIL $name"; return 1
}
try_zip() {
  local name=$1 url=$2
  echo "=== zip $name <- $url ==="
  /usr/local/bin/python3 - "$name" "$url" <<'PY'
import sys, urllib.request, zipfile, io, os
name, url = sys.argv[1], sys.argv[2]
for proxy in ['http://127.0.0.1:7890', None]:
    try:
        h = urllib.request.build_opener(urllib.request.ProxyHandler({'https':proxy,'http':proxy}) if proxy else urllib.request.build_opener())
        h.addheaders=[('User-Agent','Mozilla/5.0')]
        data = h.open(url, timeout=60).read()
        z = zipfile.ZipFile(io.BytesIO(data))
        z.extractall(name)
        print('ZIP_OK', name, len(data), 'bytes', len(z.namelist()), 'files')
        sys.exit(0)
    except Exception as e:
        print('ZIP_FAIL', proxy, repr(e)[:70])
PY
}
try_git tinybit5212 https://github.com/tinybit/5212.git
try_zip tinybit5212zip https://codeload.github.com/tinybit/5212/zip/refs/heads/main
try_git lvgl https://github.com/lvgl/lvgl.git
try_git watchface_esp32 https://github.com/fbiego/esp32-lvgl-watchface.git
echo "=== 结果结构 ==="
find "$D" -maxdepth 3 -type f 2>/dev/null | head -60
echo "=== 表盘绘制源码线索 ==="
grep -rlE 'watchface|dial|clock|analog' "$D" --include='*.c' --include='*.cpp' --include='*.h' 2>/dev/null | head -30
echo "=== DONE ==="
