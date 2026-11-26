#!/bin/bash
# 官方正路:idf_tools.py install 装齐工具链 -> export -> build
set -u
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890
IDF=/opt/data/tools/esp-idf
NEW=/opt/data/home/.espressif/python_env/idf5.4_py3.13_env/bin/python3
export IDF_PATH=$IDF IDF_TOOLS_PATH=/opt/data/home/.espressif
S=/opt/data/workspace/03_Research/设备/stopwatch-src/mature-render/soRound_os/soRound_os-main/GeekTool-IDF
LOG=/opt/data/workspace/03_Research/设备/soRound-编译.log

echo "=== [1] 官方安装工具链(xtensa/riscv 编译器) ==="
"$NEW" "$IDF/tools/idf_tools.py" install xtensa-esp-elf riscv32-esp-elf 2>&1 | tail -25

echo "=== [2] export 验证 ==="
export PATH="/usr/bin:/bin"
eval "$("$NEW" "$IDF/tools/idf_tools.py" export 2>/dev/null)" 2>/dev/null
echo "GCC=$(which xtensa-esp32s3-elf-gcc 2>/dev/null || echo MISSING)"

echo "=== [3] build ==="
cd "$S" || exit 1
rm -rf build sdkconfig
"$NEW" "$IDF/tools/idf.py" build > "$LOG" 2>&1
RC=$?
tail -30 "$LOG"
if [ $RC -eq 0 ]; then echo "BUILD_OK"; ls -lh "$S/build"/*.bin 2>/dev/null; else echo "BUILD_FAIL rc=$RC"; fi
echo "=== FIX_DONE rc=$RC ==="
