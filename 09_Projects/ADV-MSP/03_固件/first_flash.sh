#!/bin/bash
# 小海豚 Dolphin-U219 / Cardputer ADV 中文固件首刷脚本
# 读取同目录 first_flash_config.json 作为唯一事实源。
# 默认只做只读核对；任何写操作须同时满足：export PORT=... 且第二参数 --confirm。
# 本脚本绝不会自动刷机；写入前强制 flash_id 识别，失败立即停止，不换参数重试。

set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
CFG="$HERE/first_flash_config.json"
FW_DIR="$HERE/firmware"

if [ ! -f "$CFG" ]; then echo "错误：找不到配置 $CFG"; exit 1; fi
cfg(){ python3 -c "import json;print(json.load(open('$CFG'))$1)"; }

CHIP=$(cfg "['flash_params']['chip']")
FMODE=$(cfg "['flash_params']['flash_mode']")
FSIZE=$(cfg "['flash_params']['flash_size']")
FFREQ=$(cfg "['flash_params']['flash_freq']")
FW_FILE=$(cfg "['artifacts']['merged']['file']")
FW_SHA=$(cfg "['artifacts']['merged']['sha256']")
FW_OFF=$(cfg "['artifacts']['merged']['write_offset']")
BK_FILE=$(cfg "['artifacts']['backup']['file']")
BK_SHA=$(cfg "['artifacts']['backup']['sha256']")
BK_OFF=$(cfg "['artifacts']['backup']['write_offset']")
FW_PATH="$FW_DIR/$FW_FILE"
BK_PATH="$FW_DIR/$BK_FILE"
ACTION="${1:-check}"
CONFIRM="${2:-}"
PORT="${PORT:-}"

sha_of(){ if [ -f "$1" ]; then shasum -a 256 "$1" | awk '{print $1}'; else echo "文件不存在"; fi; }

head_info(){
  echo "=== 小海豚首刷配置核对（只读）==="
  echo "芯片=$CHIP  Flash=$FSIZE  mode=$FMODE  freq=$FFREQ"
  echo "固件=$FW_FILE"
  echo "  期望SHA=$FW_SHA"
  echo "  本机SHA=$(sha_of "$FW_PATH")"
  echo "备份=$BK_FILE"
  echo "  期望SHA=$BK_SHA"
  echo "  本机SHA=$(sha_of "$BK_PATH")"
  echo "端口=${PORT:-未指定}（重插会变，现场确认）"
  echo "五级状态: build=true static=true layout=true flash=false functional=false"
  echo "提示: 现场 Mac 需把两个 bin 放到脚本同目录 firmware/ 下。"
}

identify(){
  if [ -z "$PORT" ]; then echo "错误：请先 export PORT=/dev/cu.usbmodemXXXX"; return 1; fi
  echo "只读识别 flash_id（设备须已进 Download 模式）："
  python3 -m esptool --chip "$CHIP" --port "$PORT" --connect-attempts 1 flash_id 2>&1 | tee -a "$HERE/first_flash.log"
  local rc=${PIPESTATUS[0]}
  if [ "$rc" -ne 0 ]; then echo "识别失败（No serial data received 属设备未在下载模式）。按纪律立即停止，不换参数反复试。"; return 1; fi
  return 0
}

write_run(){
  local target="$1" expect="$2" off="$3" label="$4"
  if [ "$CONFIRM" != "--confirm" ]; then
    echo "拒绝：$label 是写操作，须显式加第二参数 --confirm；当前未写入。"
    head_info
    exit 1
  fi
  if [ -z "$PORT" ]; then echo "错误：写操作必须 export PORT=/dev/cu.usbmodemXXXX"; exit 1; fi
  local actual; actual=$(sha_of "$target")
  if [ "$actual" != "$expect" ]; then echo "拒绝：SHA 不一致（期望 $expect，实测 $actual）。核对文件来源，勿刷。"; exit 1; fi
  echo "识别闸门："
  identify || exit 1
  echo "SHA 校验通过，开始写入 $target 到 $off ..."
  python3 -m esptool --chip "$CHIP" --port "$PORT" write_flash --flash_mode "$FMODE" --flash_size "$FSIZE" --flash_freq "$FFREQ" "$off" "$target" 2>&1 | tee -a "$HERE/first_flash.log"
  if [ ${PIPESTATUS[0]} -ne 0 ]; then echo "写入失败：保持设备在下载模式，不要断电；连续 2 次失败停下排查线/串口，不反复试参数。"; exit 1; fi
  echo "写入完成，执行 verify_flash（内容校验，不等于功能验证）..."
  python3 -m esptool --chip "$CHIP" --port "$PORT" verify_flash --flash_mode "$FMODE" --flash_size "$FSIZE" --flash_freq "$FFREQ" "$off" "$target" 2>&1 | tee -a "$HERE/first_flash.log"
  echo "verify 通过仅代表 Flash 内容正确；中文/功能需真机操作验收（见 026/027）。"
  if [ "$label" = "回滚" ]; then echo "回滚后须真机确认真能启动，才算回滚成功。"; fi
}

case "$ACTION" in
  check)    head_info ;;
  identify) identify ;;
  flash)    write_run "$FW_PATH" "$FW_SHA" "$FW_OFF" "烧录固件" ;;
  restore)  write_run "$BK_PATH" "$BK_SHA" "$BK_OFF" "回滚备份" ;;
  *)
    echo "用法：./first_flash.sh [check|identify|flash|restore] [--confirm]"
    echo "  check（默认）  只读核对 SHA/端口/参数"
    echo "  identify       只读识别 flash_id（设备须进 Download 模式）"
    echo "  flash          写固件：须 export PORT=... 且加 --confirm"
    echo "  restore        回滚备份：须 export PORT=... 且加 --confirm"
    ;;
esac
