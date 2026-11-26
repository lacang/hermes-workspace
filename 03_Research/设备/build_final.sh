#!/bin/bash
# 编译 soRound:5.4.2 + 14.2.0 编译器(openocd 与编译无关,直接给编译器路径)
set -u
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890
IDF=/opt/data/tools/esp-idf
NEW=/opt/data/home/.espressif/python_env/idf5.4_py3.13_env/bin/python3
T=/opt/data/home/.espressif/tools
export IDF_PATH=$IDF
export IDF_PYTHON_ENV_PATH=/opt/data/home/.espressif/python_env/idf5.4_py3.13_env
# 编译器栈全部显式给路径(绕过 openocd 校验失败导致的 export 中断)
export PATH="$NEW/..:/usr/bin:/bin:\
$T/xtensa-esp-elf/esp-14.2.0_20241119/xtensa-esp-elf/bin:\
$T/riscv32-esp-elf/esp-14.2.0_20241119/riscv32-esp-elf/bin:\
$T/xtensa-esp-elf-gdb/14.2_20240403/xtensa-esp-elf-gdb/bin:\
$T/riscv32-esp-elf-gdb/14.2_20240403/riscv32-esp-elf-gdb/bin"
echo "GCC=$(which xtensa-esp32s3-elf-gcc 2>/dev/null || echo MISSING)"
S=/opt/data/workspace/03_Research/设备/stopwatch-src/mature-render/soRound_os/soRound_os-main/GeekTool-IDF
LOG=/opt/data/workspace/03_Research/设备/soRound-编译.log
cd "$S" || exit 1
rm -rf build sdkconfig
"$NEW" "$IDF/tools/idf.py" build > "$LOG" 2>&1
RC=$?
tail -35 "$LOG"
if [ $RC -eq 0 ]; then echo "BUILD_OK"; ls -lh "$S/build"/*.bin 2>/dev/null; else echo "BUILD_FAIL rc=$RC"; fi
echo "=== SOROUND_DONE rc=$RC ==="
