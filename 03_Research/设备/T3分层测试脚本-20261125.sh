#!/bin/zsh
# T3 分层测试自动化（Mac 本地自执行，全程不依赖 ssh 隧道存活）
# 流程：刷诊断包1.1.2y -> 连ADV热点 -> 分层测(TCP/DNS/HTTPS/NAT) -> 切回家WiFi -> 刷回正式包1.1.2v
PORT=/dev/cu.usbmodem14201
AP_SSID=ADV_PORTAL_TEST
AP_PW=12345678
HOME_SSID=Xiaomi_AEA1_5G
DIAG=/tmp/adv_v112y_portal_full.bin
RELEASE=/tmp/adv_v112v_t3_gw_full.bin
RESULT=/tmp/t3_layered_result.txt
: > "$RESULT"
log(){ echo "$@" | tee -a "$RESULT"; }
log "==== T3 分层测试开始 $(date '+%F %T') ===="

log "--- [0] 刷诊断包 1.1.2y (PORTAL_AUTORUN) ---"
python3 -m esptool --port $PORT --chip esp32s3 write_flash 0x0 $DIAG >>"$RESULT" 2>&1
log "刷诊断包 RC=$?"
log "等待设备重启并自动起热点 22s..."
sleep 22

log "--- [1] 确认 ADV 热点广播 ---"
AIRPORT=/System/Library/PrivateFrameworks/Apple80211.framework/Versions/Current/Resources/airport
if [ -x "$AIRPORT" ]; then "$AIRPORT" -s 2>/dev/null | grep -i "$AP_SSID" | tee -a "$RESULT"; else log "airport命令不可用,跳过扫描"; fi

log "--- [2] 切到 $AP_SSID ---"
networksetup -setairportnetwork en0 "$AP_SSID" "$AP_PW" >>"$RESULT" 2>&1
sleep 8
log "当前SSID: $(networksetup -getairportnetwork en0)"
log "拿到IP: $(ipconfig getifaddr en0)"
log "默认路由:"; netstat -rn | grep '^default' | tee -a "$RESULT"

log "=== [L2] ping 网关 192.168.4.1 (链路层/网关下发) ==="
ping -c 3 -t 3 192.168.4.1 2>&1 | tee -a "$RESULT"

log "=== [L3] ping 上游路由 192.168.31.1 (经设备NAPT) ==="
ping -c 3 -t 3 192.168.31.1 2>&1 | tee -a "$RESULT"

log "=== [L4a] TCP 直连公网IP 120.53.91.20:80 (绕开DNS判NAT) ==="
nc -vz -G 5 120.53.91.20 80 2>&1 | tee -a "$RESULT"

log "=== [L4b] TCP 直连公网IP 120.53.91.20:443 (HTTPS端口判NAT) ==="
nc -vz -G 5 120.53.91.20 443 2>&1 | tee -a "$RESULT"

log "=== [L5a] DNS 经NAT查公网DNS 223.5.5.5 ==="
nslookup example.com 223.5.5.5 2>&1 | tee -a "$RESULT"

log "=== [L5b] DNS 经门户 192.168.4.1 (应劫持) ==="
nslookup example.com 192.168.4.1 2>&1 | tee -a "$RESULT"

log "=== [L6] HTTPS 到公网IP (curl --resolve 绕DNS) ==="
curl -sk --connect-timeout 6 --resolve shenyan.test:443:120.53.91.20 https://shenyan.test/ -o /dev/null -w 'http=%{http_code} connect=%{time_connect}s total=%{time_total}s\n' 2>&1 | tee -a "$RESULT"

log "--- [9] 切回家 WiFi $HOME_SSID (关键: 防失联) ---"
for i in 1 2 3; do
  networksetup -setairportnetwork en0 "$HOME_SSID" >>"$RESULT" 2>&1
  sleep 12
  CUR=$(networksetup -getairportnetwork en0)
  log "切回尝试$i: $CUR"
  echo "$CUR" | grep -q "$HOME_SSID" && break
done
log "切回后 ping 网关:"; ping -c 2 -t 2 192.168.31.1 2>&1 | tee -a "$RESULT"

log "--- [10] 刷回正式包 1.1.2v ---"
python3 -m esptool --port $PORT --chip esp32s3 write_flash 0x0 $RELEASE >>"$RESULT" 2>&1
log "刷回正式包 RC=$?"
sleep 8

log "==== T3 分层测试结束 $(date '+%F %T') ===="
echo "DONE" >> "$RESULT"
echo DONE > /tmp/t3_layered_DONE
