#!/bin/bash
# 编译 soRound_os (ESP-IDF + LVGL) 到 C152 16MB 布局
set -u
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890
VENV=/opt/data/home/.espressif/python_env/idf5.3_py3.13_env/bin
export PATH="$VENV:/usr/bin:/bin"
export IDF_PATH=/opt/data/tools/esp-idf
export IDF_PYTHON_ENV_PATH=/opt/data/home/.espressif/python_env/idf5.3_py3.13_env
S=/opt/data/workspace/03_Research/设备/stopwatch-src/mature-render/soRound_os/soRound_os-main/GeekTool-IDF
LOG=/opt/data/workspace/03_Research/设备/soRound-编译.log
cd "$S" || exit 1
echo "=== IDF ==="; "$VENV/python3" "$IDF_PATH/tools/idf.py" --version 2>&1 | head -2
echo "=== set-target esp32s3 ==="; "$VENV/python3" "$IDF_PATH/tools/idf.py" set-target esp32s3 2>&1 | tail -8
echo "=== build ==="
"$VENV/python3" "$IDF_PATH/tools/idf.py" build > "$LOG" 2>&1
RC=$?
tail -30 "$LOG"
if [ $RC -eq 0 ]; then echo "BUILD_OK"; ls -lh "$S/build"/*.bin 2>/dev/null; else echo "BUILD_FAIL rc=$RC"; fi
echo "=== BUILD_DONE rc=$RC ==="
