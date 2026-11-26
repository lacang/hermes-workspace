#!/bin/bash
# 只编译:IDF 5.5.1 + python5.5 + 编译器14.2.0
set -u
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890
IDF=/opt/data/tools/esp-idf
NEW=/opt/data/home/.espressif/python_env/idf5.5_py3.13_env/bin/python3
GC=/opt/data/home/.espressif/tools/xtensa-esp-elf/esp-14.2.0_20241119/xtensa-esp-elf/bin
export IDF_PATH=$IDF IDF_PYTHON_ENV_PATH=/opt/data/home/.espressif/python_env/idf5.5_py3.13_env
export PATH="$GC:/usr/bin:/bin"
echo "IDF=$($NEW $IDF/tools/idf.py --version 2>&1 | head -1)  GCC=$(which xtensa-esp32s3-elf-gcc)"
S=/opt/data/workspace/03_Research/设备/stopwatch-src/mature-render/soRound_os/soRound_os-main/GeekTool-IDF
LOG=/opt/data/workspace/03_Research/设备/soRound-编译.log
cd "$S" || exit 1
rm -rf build sdkconfig
"$NEW" "$IDF/tools/idf.py" build > "$LOG" 2>&1
RC=$?
grep -nE 'error:|Error [0-9]|fatal error' "$LOG" | head -15
tail -12 "$LOG"
if [ $RC -eq 0 ]; then echo "BUILD_OK"; ls -lh "$S/build"/*.bin 2>/dev/null; else echo "BUILD_FAIL rc=$RC"; fi
echo "=== COMPILE_DONE rc=$RC ==="
