#!/bin/bash
# 编译 soRound_os：手写完整 PATH（绕开 idf_tools.py export 的 openocd 缺库坑）
set -u
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890
VENV=/opt/data/home/.espressif/python_env/idf5.3_py3.13_env/bin
T=/opt/data/home/.espressif/tools
# 所有工具链 bin 一次性拼进 PATH
export PATH="$VENV:/usr/bin:/bin:\
$T/xtensa-esp-elf/esp-13.2.0_20240530/xtensa-esp-elf/bin:\
$T/riscv32-esp-elf/esp-13.2.0_20240530/riscv32-esp-elf/bin:\
$T/esp32ulp-elf/2.38_20240113/esp32ulp-elf/bin:\
$T/xtensa-esp-elf-gdb/14.2_20240403/xtensa-esp-elf-gdb/bin:\
$T/riscv32-esp-elf-gdb/14.2_20240403/riscv32-esp-elf-gdb/bin"
export IDF_PATH=/opt/data/tools/esp-idf
export IDF_PYTHON_ENV_PATH=/opt/data/home/.espressif/python_env/idf5.3_py3.13_env
echo "GCC: $(which xtensa-esp32s3-elf-gcc)"; echo "cmake: $(which cmake)"; echo "ninja: $(python3 -c 'import ninja; print(ninja.__file__)' 2>/dev/null || echo none)"
S=/opt/data/workspace/03_Research/设备/stopwatch-src/mature-render/soRound_os/soRound_os-main/GeekTool-IDF
LOG=/opt/data/workspace/03_Research/设备/soRound-编译.log
cd "$S" || exit 1
rm -rf build
echo "=== build ==="
"$VENV/python3" "$IDF_PATH/tools/idf.py" build > "$LOG" 2>&1
RC=$?
tail -35 "$LOG"
if [ $RC -eq 0 ]; then echo "BUILD_OK"; ls -lh "$S/build"/*.bin 2>/dev/null; else echo "BUILD_FAIL rc=$RC"; fi
echo "=== BUILD_DONE rc=$RC ==="
