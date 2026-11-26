#!/bin/bash
# 切 IDF 5.5(源码原生版本)一条龙:拉tag->submodule->pyenv->编译
# 已知坑全固化:openocd缺库不管,直接给编译器路径
set -u
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890
IDF=/opt/data/tools/esp-idf
export IDF_PATH=$IDF IDF_TOOLS_PATH=/opt/data/home/.espressif
PY313=/usr/bin/python3.13
S=/opt/data/workspace/03_Research/设备/stopwatch-src/mature-render/soRound_os/soRound_os-main/GeekTool-IDF
LOG=/opt/data/workspace/03_Research/设备/soRound-编译.log

echo "=== [1] 找 5.5 最新 tag ==="
cd "$IDF"
git fetch --depth 1 origin tag v5.5.1 2>&1 | tail -2 || true
TAG=v5.5.1
git rev-parse -q --verify "refs/tags/$TAG" >/dev/null || TAG=v5.5
echo "用 $TAG"
git checkout "$TAG" 2>&1 | tail -2

echo "=== [2] submodule ==="
git submodule update --init --recursive 2>&1 | tail -3

echo "=== [3] 建 5.5 python env ==="
NEW=/opt/data/home/.espressif/python_env/idf5.5_py3.13_env/bin/python3
if [ ! -x "$NEW" ]; then
  "$PY313" tools/idf_tools.py install-python-env 2>&1 | tail -5
fi
[ -x "$NEW" ] || { echo "PYENV_FAIL"; exit 1; }
"$NEW" tools/idf.py --version 2>&1 | head -2

echo "=== [4] 装 5.5 需要的编译器(若版本不同) ==="
"$NEW" tools/idf_tools.py install xtensa-esp-elf riscv32-esp-elf 2>&1 | tail -6

echo "=== [5] 探测编译器路径并编译 ==="
GC=$(find /opt/data/home/.espressif/tools/xtensa-esp-elf/esp-14.2.0_20241119 -name xtensa-esp32s3-elf-gcc -type f 2>/dev/null | head -1)
GD=$(dirname "$GC")
echo "编译器目录: $GD"
export PATH="$GD:/usr/bin:/bin"
echo "GCC=$(which xtensa-esp32s3-elf-gcc 2>/dev/null || echo MISSING)"
cd "$S" || exit 1
rm -rf build sdkconfig
"$NEW" "$IDF/tools/idf.py" build > "$LOG" 2>&1
RC=$?
grep -nE 'error:|Error [0-9]|fatal error' "$LOG" | head -20
tail -12 "$LOG"
if [ $RC -eq 0 ]; then echo "BUILD_OK"; ls -lh "$S/build"/*.bin 2>/dev/null; else echo "BUILD_FAIL rc=$RC"; fi
echo "=== IDF55_DONE rc=$RC ==="
