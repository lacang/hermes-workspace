#!/bin/bash
# 切 ESP-IDF 到 v5.4.2(soRound_os 要求),复用已装工具链,重编
set -u
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890
IDF=/opt/data/tools/esp-idf
VENV=/opt/data/home/.espressif/python_env/idf5.3_py3.13_env/bin
LOG=/opt/data/workspace/03_Research/设备/soRound-编译.log
echo "=== 切 IDF 到 v5.4.2 ==="
cd "$IDF"
git fetch --tags origin 2>&1 | tail -3
git checkout v5.4.2 2>&1 | tail -3
git submodule update --init --recursive 2>&1 | tail -5
echo "=== 版本验证 ==="
"$VENV/python3" "$IDF/tools/idf.py" --version 2>&1 | head -3

echo "=== 重编 soRound ==="
S=/opt/data/workspace/03_Research/设备/stopwatch-src/mature-render/soRound_os/soRound_os-main/GeekTool-IDF
T=/opt/data/home/.espressif/tools
export PATH="$VENV:/usr/bin:/bin:$T/xtensa-esp-elf/esp-13.2.0_20240530/xtensa-esp-elf/bin"
export IDF_PATH="$IDF"
export IDF_PYTHON_ENV_PATH=/opt/data/home/.espressif/python_env/idf5.3_py3.13_env
cd "$S" || exit 1
rm -rf build sdkconfig
"$VENV/python3" "$IDF/tools/idf.py" build > "$LOG" 2>&1
RC=$?
tail -30 "$LOG"
if [ $RC -eq 0 ]; then echo "BUILD_OK"; ls -lh "$S/build"/*.bin 2>/dev/null; else echo "BUILD_FAIL rc=$RC"; fi
echo "=== BUILD_DONE rc=$RC ==="
