import json,urllib.request,http.cookiejar,urllib.parse,sys
stok=sys.argv[1]; BASE="http://127.0.0.1:18081/cgi-bin/luci/;stok="+stok
PWD=open("/opt/data/.router_pass").read().strip()
bk=json.load(open("/opt/data/workspace/03_Research/设备/_router_wifi_backup.json"))
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders=[("User-Agent","Mozilla/5.0"),("Referer","http://127.0.0.1:18081/cgi-bin/luci/web")]
def post(idx,w):
    d={"wifiIndex":idx,"on":w.get("status","1"),"ssid":w["ssid"],"pwd":PWD,
       "encryption":w["encryption"],"channel":w["channelInfo"]["channel"],
       "bandwidth":w["channelInfo"]["bandwidth"],"hidden":w.get("hidden","0"),"txpwr":w.get("txpwr","max")}
    req=urllib.request.Request(BASE+"/api/xqnetwork/set_wifi",data=urllib.parse.urlencode(d).encode(),
        headers={"Content-Type":"application/x-www-form-urlencoded","X-Requested-With":"XMLHttpRequest"})
    return json.loads(op.open(req,timeout=10).read().decode())
# 回滚：info[1]=wl1 原是 2.4G，wifiIndex=1 对应它
w1=bk["info"][1]
print("回滚 wl1 ->",w1["ssid"],w1["channelInfo"],"响应:",post(1,w1))
