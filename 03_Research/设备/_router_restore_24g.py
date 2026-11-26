import json, urllib.request, http.cookiejar, urllib.parse, sys, time
stok = sys.argv[1]
BASE = "http://127.0.0.1:18081/cgi-bin/luci/;stok=" + stok
PWD = open("/opt/data/.router_pass").read().strip()
bk = json.load(open("/opt/data/workspace/03_Research/设备/_router_wifi_backup.json"))

cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders = [("User-Agent", "Mozilla/5.0"),
                 ("Referer", "http://127.0.0.1:18081/cgi-bin/luci/web")]

def post(idx, w):
    ci = w["channelInfo"]
    d = {"wifiIndex": idx, "on": w.get("status", "1"), "ssid": w["ssid"],
         "pwd": PWD, "encryption": w["encryption"],
         "channel": ci["channel"] if ci.get("channel") not in (None, "nil") else w.get("channel"),
         "bandwidth": ci["bandwidth"] if ci.get("bandwidth") not in (None, "nil") else w.get("bandwidth"),
         "hidden": w.get("hidden", "0"), "txpwr": w.get("txpwr", "max")}
    req = urllib.request.Request(BASE + "/api/xqnetwork/set_wifi",
          data=urllib.parse.urlencode(d).encode(),
          headers={"Content-Type": "application/x-www-form-urlencoded",
                   "X-Requested-With": "XMLHttpRequest"})
    return json.loads(op.open(req, timeout=10).read().decode()), d

# 恢复 2.4G：备份 info[0]=wl1，wifiIndex=1
w24 = bk["info"][0]
rsp, sent = post(1, w24)
print("恢复2.4G wifiIndex=1 ssid=%s ch=%s bw=%s -> %s" %
      (sent["ssid"], sent["channel"], sent["bandwidth"], json.dumps(rsp)))
