#!/bin/bash
# ESP-IDF 5.4.2 完整准备 + soRound 重编(一路到底)
set -u
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890
IDF=/opt/data/tools/esp-idf
export IDF_PATH="$IDF"
export IDF_TOOLS_PATH=/opt/data/home/.espressif
LOG=/opt/data/workspace/03_Research/设备/soRound-编译.log
PY313=/usr/bin/python3.13
OLDVENV=/opt/data/home/.espressif/python_env/idf5.3_py3.13_env/bin/python3
NEWVENV=/opt/data/home/.espressif/python_env/idf5.4_py3.13_env/bin/python3

echo "=== 1. 建 5.4 Python 环境 ==="
"$PY313" "$IDF/tools/idf_tools.py" install-python-env 2>&1 | tail -15
if [ ! -x "$NEWVENV" ]; then echo "PYENV_FAIL"; echo "=== PYENV_DONE fail ==="; exit 1; fi
"$NEWVENV" --version

echo "=== 2. 更新 submodule 到 5.4.2 ==="
cd "$IDF"
git submodule update --init --recursive 2>&1 | tail -10
echo "submodule rc=$?"

echo "=== 3. 导出工具链环境 + 重编 soRound ==="
export PATH="/usr/bin:/bin"
EVAL=$("$NEWVENV" "$IDF/tools/idf_tools.py" export 2>/dev/null)
eval "$EVAL"
echo "GCC=$(which xtensa-esp32s3-elf-gcc 2>/dev/null || echo MISSING)"

S=/opt/data/workspace/03_Research/设备/stopwatch-src/mature-render/soRound_os/soRound_os-main/GeekTool-IDF
cd "$S" || exit 1
rm -rf build sdkconfig
"$NEWVENV" "$IDF/tools/idf.py" build > "$LOG" 2>&1
RC=$?
tail -35 "$LOG"
if [ $RC -eq 0 ]; then echo "BUILD_OK"; ls -lh "$S/build"/*.bin 2>/dev/null; else echo "BUILD_FAIL rc=$RC"; fi
echo "=== ALL_DONE rc=$RC ==="
