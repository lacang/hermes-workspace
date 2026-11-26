import json, urllib.request, http.cookiejar, urllib.parse, sys, time

STOK = sys.argv[1]
MODE = sys.argv[2] if len(sys.argv) > 2 else "apply"
BASE = "http://127.0.0.1:18081/cgi-bin/luci/;stok=" + STOK
PWD = open("/opt/data/.router_pass").read().strip()

cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders = [("User-Agent", "Mozilla/5.0"),
                 ("Referer", "http://127.0.0.1:18081/cgi-bin/luci/web")]

def api(path, data=None):
    url = BASE + path
    if data is None:
        req = urllib.request.Request(url)
    else:
        body = urllib.parse.urlencode(data).encode()
        req = urllib.request.Request(url, data=body,
              headers={"Content-Type": "application/x-www-form-urlencoded",
                       "X-Requested-With": "XMLHttpRequest"})
    return json.loads(op.open(req, timeout=10).read().decode("utf-8", "replace"))

def read_wifi():
    return api("/api/xqnetwork/wifi_detail_all")

# 1) 备份当前配置
cur = read_wifi()
with open("/opt/data/workspace/03_Research/设备/_router_wifi_backup.json", "w") as f:
    json.dump(cur, f, ensure_ascii=False, indent=2)
print("已备份当前 WiFi 配置到 _router_wifi_backup.json")

def fiveg(info):
    return next(x for x in info if x.get("ifname") == "wl0")

w5 = fiveg(cur["info"])
print("改前 5G: channel=%s bandwidth=%s txpwr=%s ssid=%s" %
      (w5.get("channel"), w5.get("bandwidth"), w5.get("txpwr"), w5.get("ssid")))

if MODE == "dryrun":
    print("DRYRUN 参数:", {"wifiIndex": 1, "channel": "36", "bandwidth": "40",
          "txpwr": w5.get("txpwr"), "encryption": w5.get("encryption"),
          "hidden": w5.get("hidden"), "on": w5.get("status")})
    sys.exit(0)

# 2) 提交：仅改 5G 信道/频宽，其余原样回填
payload = {
    "wifiIndex": 1,                       # wl0 = 5G
    "on": w5.get("status", "1"),
    "ssid": w5.get("ssid"),
    "pwd": PWD,
    "encryption": w5.get("encryption"),
    "channel": "36",                      # 5.2G 低频段，穿透优于 161(5.8G)
    "bandwidth": "40",                    # 从 80MHz 收窄，穿透/稳定性提升
    "hidden": w5.get("hidden", "0"),
    "txpwr": w5.get("txpwr", "max"),
}
print("提交 set_wifi (5G: 36 / 40MHz) ...")
rsp = api("/api/xqnetwork/set_wifi", payload)
print("set_wifi 响应:", json.dumps(rsp, ensure_ascii=False)[:300])
if rsp.get("code") != 0:
    print("提交失败，未生效。无需回滚。")
    sys.exit(1)

# 3) 等待 WiFi 重启（页面提示约 30s），带重试验证
print("等待 45 秒让 WiFi 重启 ...")
time.sleep(45)
for attempt in range(6):
    try:
        after = read_wifi()
        w5a = fiveg(after["info"])
        print("验证[%d]: channel=%s bandwidth=%s signal=%s" %
              (attempt, w5a.get("channel"), w5a.get("bandwidth"), w5a.get("signal")))
        if str(w5a.get("channel")) in ("36",) :
            print("RESULT_OK: 5G 已切到信道 36")
            sys.exit(0)
    except Exception as e:
        print("验证[%d] 连接异常(可能正在重启): %s" % (attempt, repr(e)[:80]))
    time.sleep(10)
print("RESULT_UNCONFIRMED: 未能确认生效，请人工复查（配置已备份，可回滚）")
