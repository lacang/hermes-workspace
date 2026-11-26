import json,urllib.request,http.cookiejar,sys,re
stok=sys.argv[1]; base="http://127.0.0.1:18081/cgi-bin/luci/;stok="+stok
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders=[("User-Agent","Mozilla/5.0"),("Referer",base+"/web/home")]
def get(path):
    try:
        r=op.open(base+path,timeout=8).read().decode("utf-8","replace")
        try: return json.loads(r)
        except: return {"_raw":r[:300]}
    except Exception as e: return {"_err":repr(e)[:80]}
apis={
 "系统状态":"/api/misystem/status",
 "设备列表":"/api/misystem/devicelist",
 "网络信息":"/api/misystem/net_info",
 "WAN":"/api/misystem/wan_info",
 "DHCP":"/api/misystem/dhcp",
 "WiFi高级":"/api/misystem/wifi_detail",
 "已连接设备":"/api/xqnetdetect/netstate",
 "QoS":"/api/miqos/qos_info",
 "防火墙":"/api/misystem/firewall",
 "系统信息":"/api/misystem/sys_info",
 "UPnP":"/api/misystem/upnp_status",
 "路由表":"/api/misystem/route",
}
out={}
for name,p in apis.items():
    d=get(p); out[name]=d
    print("======",name,"======")
    print(json.dumps(d,ensure_ascii=False)[:600])
with open("/opt/data/workspace/03_Research/设备/_router_diag.json","w") as f:
    json.dump(out,f,ensure_ascii=False,indent=2)
