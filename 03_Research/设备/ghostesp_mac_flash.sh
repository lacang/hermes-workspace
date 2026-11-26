#!/bin/bash
# 在 Mac 上运行：刷 GhostESP 到 Cardputer ADV
# 用法：bash ~/ghostesp_flash/flash.sh
set -u
cd ~/ghostesp_flash
echo "=== 当前串口 ==="
ls /dev/cu.usbmodem* /dev/cu.usbserial* 2>/dev/null

echo ""
echo "=== 请选择 ADV 的串口号(粘贴完整路径,如 /dev/cu.usbmodem14201) ==="
read -r PORT
if [ -z "$PORT" ] || [ ! -e "$PORT" ]; then echo "串口无效:$PORT"; exit 1; fi

echo "=== 用 $PORT 刷机(先擦除再烧 merged.bin 到 0x0) ==="
python3 -m esptool --chip esp32s3 --port "$PORT" --baud 921600 erase_flash
python3 -m esptool --chip esp32s3 --port "$PORT" --baud 921600 write_flash 0x0 merged.bin
RC=$?
if [ $RC -eq 0 ]; then
  echo "=== 刷机完成,校验 ==="
  python3 -m esptool --chip esp32s3 --port "$PORT" verify_flash 0x0 merged.bin
  echo "=== 按 ADV 复位键或重新上电,等开机 ==="
else
  echo "=== 刷机失败 rc=$RC ==="
fi
