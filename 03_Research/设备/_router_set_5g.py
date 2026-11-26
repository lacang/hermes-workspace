import json, urllib.request, http.cookiejar, urllib.parse, sys, time
stok = sys.argv[1]
BASE = "http://127.0.0.1:18081/cgi-bin/luci/;stok=" + stok
PWD = open("/opt/data/.router_pass").read().strip()

cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders = [("User-Agent", "Mozilla/5.0"),
                 ("Referer", "http://127.0.0.1:18081/cgi-bin/luci/web")]

def api(path, data=None):
    if data is None:
        req = urllib.request.Request(BASE + path)
    else:
        req = urllib.request.Request(BASE + path, data=urllib.parse.urlencode(data).encode(),
              headers={"Content-Type": "application/x-www-form-urlencoded",
                       "X-Requested-With": "XMLHttpRequest"})
    return json.loads(op.open(req, timeout=10).read().decode())

def fiveg():
    d = api("/api/xqnetwork/wifi_detail_all")
    return next(x for x in d["info"] if x["ifname"] == "wl0")  # wl0=5G

def set5g(channel, bandwidth, w):
    d = {"wifiIndex": 2, "on": w.get("status", "1"), "ssid": w["ssid"],
         "pwd": PWD, "encryption": w["encryption"],
         "channel": channel, "bandwidth": bandwidth,
         "hidden": w.get("hidden", "0"), "txpwr": w.get("txpwr", "max")}
    return api("/api/xqnetwork/set_wifi", d)

before = fiveg()
print("改前 5G: ch=%s bw=%s" % (before["channelInfo"]["channel"], before["channelInfo"]["bandwidth"]))
old_ch = before["channelInfo"]["channel"]        # 161
old_bw = before["channelInfo"]["bandwidth"]      # nil

print("提交 5G -> ch36 / bw40 ...")
print("响应:", json.dumps(set5g("36", "40", before)))

print("等待 45 秒 WiFi 重启 ...")
time.sleep(45)
ok = False
for i in range(6):
    try:
        w = fiveg()
        ch = w["channelInfo"]["channel"]; bw = w["channelInfo"]["bandwidth"]
        print("验证[%d] 5G ch=%s bw=%s ssid=%s" % (i, ch, bw, w["ssid"]))
        if str(ch) == "36":
            ok = True; break
    except Exception as e:
        print("验证[%d] 连接中: %s" % (i, repr(e)[:60]))
    time.sleep(10)

if ok:
    print("RESULT_OK: 5G 已切到 36 / 40MHz")
else:
    print("RESULT_FAIL: 未生效，自动回滚 5G 到 ch%s/bw%s ..." % (old_ch, old_bw))
    try:
        print("回滚响应:", json.dumps(set5g(old_ch, old_bw, before)))
    except Exception as e:
        print("回滚异常:", repr(e)[:80])
