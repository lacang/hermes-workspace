#!/bin/bash
# 自愈式编译:等环境就绪 -> 验证 -> submodule -> 编译,每步自动判断,一条龙
set -u
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890
IDF=/opt/data/tools/esp-idf
export IDF_PATH="$IDF"
export IDF_TOOLS_PATH=/opt/data/home/.espressif
NEWVENV=/opt/data/home/.espressif/python_env/idf5.4_py3.13_env/bin/python3
S=/opt/data/workspace/03_Research/设备/stopwatch-src/mature-render/soRound_os/soRound_os-main/GeekTool-IDF
LOG=/opt/data/workspace/03_Research/设备/soRound-编译.log

echo "=== [1] 等 install-python-env 结束(最多 6 分钟) ==="
for i in $(seq 1 36); do
  if ! pgrep -f 'idf_tools.py install-python-env' >/dev/null; then echo "env 装完了"; break; fi
  echo "  等环境... $i/36"; sleep 10
done

echo "=== [2] 验证 5.4 环境 ==="
"$NEWVENV" "$IDF/tools/idf.py" --version 2>&1 | head -2

echo "=== [3] 验证工具链 ==="
export PATH="/usr/bin:/bin"
eval "$("$NEWVENV" "$IDF/tools/idf_tools.py" export 2>/dev/null)" 2>/dev/null
echo "GCC=$(which xtensa-esp32s3-elf-gcc 2>/dev/null || echo MISSING)"

echo "=== [4] 编译 ==="
cd "$S" || exit 1
rm -rf build sdkconfig
"$NEWVENV" "$IDF/tools/idf.py" build > "$LOG" 2>&1
RC=$?
tail -30 "$LOG"
if [ $RC -eq 0 ]; then echo "BUILD_OK"; ls -lh "$S/build"/*.bin 2>/dev/null; else echo "BUILD_FAIL rc=$RC"; fi
echo "=== AUTO_DONE rc=$RC ==="
