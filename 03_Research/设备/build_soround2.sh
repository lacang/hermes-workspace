#!/bin/bash
# 编译 soRound_os：用 idf_tools.py export 导出完整工具链 PATH，绕开 export.sh 的 openocd 检查坑
set -u
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890
VENV=/opt/data/home/.espressif/python_env/idf5.3_py3.13_env/bin
export PATH="$VENV:/usr/bin:/bin"
export IDF_PATH=/opt/data/tools/esp-idf
export IDF_PYTHON_ENV_PATH=/opt/data/home/.espressif/python_env/idf5.3_py3.13_env
# 关键：用 idf_tools.py export 生成工具链环境变量（bash 格式），eval 进来
eval "$("$VENV/python3" "$IDF_PATH/tools/idf_tools.py" export 2>/dev/null)"
echo "编译器: $(which xtensa-esp32s3-elf-gcc 2>/dev/null || echo 未找到)"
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
