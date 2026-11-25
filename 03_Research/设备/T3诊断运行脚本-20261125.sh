#!/bin/zsh
# T3 根因坐实：刷诊断包1.1.2z -> 连ADV热点 -> AP侧/diag直读g_staOk/g_natOk/naptSet -> 切回WiFi -> 刷回正式包1.1.2v
# 全程本机自执行，nohup 脱离 ssh；切热点会断隧道，脚本不依赖隧道。
PORT=/dev/cu.usbmodem14201
DIAG=/tmp/adv_v112z_t3diag.bin
RELEASE=/tmp/adv_v112v_t3_gw_full.bin
AP_SSID=ADV_PORTAL_TEST
AP_PW=12345678
HOME_SSID=Xiaomi_AEA1_5G
RESULT=/tmp/t3diag_run.txt
: > "$RESULT"
rm -f /tmp/t3diag_DONE
log(){ echo "$@" | tee -a "$RESULT"; }
log "==== T3诊断运行开始 $(date '+%F %T') ===="

log "[1] 刷诊断包 1.1.2z"
python3 -m esptool --chip esp32s3 --port $PORT -b 1500000 write_flash 0x0 $DIAG >>"$RESULT" 2>&1
log "刷诊断包 RC=$?"

log "[2] 等待开机自动起门户 25s"
sleep 25

log "[3] 连 ADV 热点 $AP_SSID"
networksetup -setairportnetwork en0 "$AP_SSID" "$AP_PW" >>"$RESULT" 2>&1
sleep 8
log "当前SSID: $(networksetup -getairportnetwork en0)"
log "拿到IP: $(ipconfig getifaddr en0)"
log "默认路由:"; netstat -rn | grep '^default' | tee -a "$RESULT"

log "[4] 抓 AP 侧 /diag（3次，间隔3s）"
for i in 1 2 3; do
  log "--- diag#$i $(date '+%T') ---"
  curl -s --max-time 6 http://192.168.4.1/diag | tee -a "$RESULT"
  echo "" | tee -a "$RESULT"
  sleep 3
done

log "[5] 根路径 HTTP 状态（确认门户在跑）"
curl -s -o /dev/null -w 'root_http=%{http_code}\n' --max-time 6 http://192.168.4.1/ | tee -a "$RESULT"

log "[6] 切回家 WiFi $HOME_SSID（关键：防失联+恢复隧道）"
for i in 1 2 3; do
  networksetup -setairportnetwork en0 "$HOME_SSID" >>"$RESULT" 2>&1
  sleep 12
  CUR=$(networksetup -getairportnetwork en0)
  log "切回尝试$i: $CUR"
  echo "$CUR" | grep -q "$HOME_SSID" && break
done
log "切回后网关ping:"; ping -c 2 -t 2 192.168.31.1 2>&1 | tee -a "$RESULT"

log "[7] 刷回正式包 1.1.2v"
python3 -m esptool --chip esp32s3 --port $PORT -b 1500000 write_flash 0x0 $RELEASE >>"$RESULT" 2>&1
log "刷回正式包 RC=$?"
sleep 10
log "==== T3诊断运行结束 $(date '+%F %T') ===="
echo DONE > /tmp/t3diag_DONE
