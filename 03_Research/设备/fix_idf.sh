#!/bin/bash
# 修 IDF 环境：用系统 python3.13（3.14 不被 IDF 支持），补 libusb，重建 python 环境
set -u
IDF=/opt/data/tools/esp-idf
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890
# 前置 /usr/bin 让 python3 = 3.13.5，并清掉 Hermes venv 的干扰
export PATH=/usr/bin:/bin:$PATH
echo "python3 = $(python3 --version 2>&1) ($(which python3))"
echo "=== 补 libusb（openocd 依赖，失败不影响编译） ==="
if command -v apt-get >/dev/null && [ "$(id -u)" = "0" ]; then
  apt-get install -y libusb-1.0-0 2>&1 | tail -3
else
  echo "非 root，跳过 apt（openocd 不影响固件编译）"
fi
cd "$IDF"
echo "=== 用 python3.13 重建 IDF 工具/python 环境 ==="
rm -rf /opt/data/home/.espressif/python_env
python3 tools/idf_tools.py install 2>&1 | tail -15
python3 tools/idf_tools.py install-python-env 2>&1 | tail -15
echo "=== 验证 ==="
. ./export.sh 2>&1 | tail -8
python3 tools/idf.py --version 2>&1 | head -3
echo "=== IDF_FIX_DONE ==="
