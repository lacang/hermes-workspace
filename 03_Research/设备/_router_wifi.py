import json,urllib.request,http.cookiejar,sys
stok=sys.argv[1]; base="http://127.0.0.1:18081/cgi-bin/luci/;stok="+stok
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders=[("User-Agent","Mozilla/5.0"),("Referer",base+"/web/home")]
def get(p):
    try:
        r=op.open(base+p,timeout=8).read().decode("utf-8","replace")
        try: return json.loads(r)
        except: return {"_raw":r[:200]}
    except Exception as e: return {"_err":repr(e)[:70]}
# 小米固件的 WiFi 配置接口候选
paths=["/api/misystem/get_wifi","/api/xqnetwork/get_wifi","/api/misystem/wifi_repeater",
       "/api/xqnetwork/wifi_bands","/api/misystem/set_wifi","/api/miwifi/wifi",
       "/api/xqsystem/wifi","/api/misystem/status"]
for p in paths:
    d=get(p); print("==",p,"==",json.dumps(d,ensure_ascii=False)[:250])
