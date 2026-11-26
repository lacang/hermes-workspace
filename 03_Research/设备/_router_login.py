import hashlib,time,random,json,urllib.request,urllib.parse,http.cookiejar,sys
pw=sys.stdin.read().strip(); base="http://127.0.0.1:18081"   # 经反代，Host 已正确
KEY="a2ffa5c9be07488bbb04a3a47d3c5f6a"
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders=[("User-Agent","Mozilla/5.0")]
# 先取 init_info 拿设备 id
info=json.loads(op.open(base+"/cgi-bin/luci/api/xqsystem/init_info",timeout=8).read().decode())
did=info.get("id",""); print("device_id:",did)
sha1=lambda s: hashlib.sha1(s.encode()).hexdigest()
def attempt(nonce):
    pwd=sha1(nonce+sha1(pw+KEY))
    data=urllib.parse.urlencode({"username":"admin","password":pwd,"logtype":2,"nonce":nonce}).encode()
    req=urllib.request.Request(base+"/cgi-bin/luci/api/xqsystem/login",data=data,
        headers={"Content-Type":"application/x-www-form-urlencoded","Referer":base+"/cgi-bin/luci/web","X-Requested-With":"XMLHttpRequest"})
    return op.open(req,timeout=8).read().decode("utf-8","replace")
# 访登录页建立会话
op.open(base+"/cgi-bin/luci/web",timeout=8).read()
for tag,did_use in [("initid",did),("hardcode","ac:bc:32:86:f5:3f")]:
    nonce="_".join(["0",did_use.replace(":","") ,str(int(time.time())),str(random.randint(0,9999))])
    try:
        r=attempt(nonce); print(tag,"->",r[:200])
        j=json.loads(r)
        if j.get("code")==0:
            print("LOGIN_OK token=",str(j.get("token"))[:40]); print("URL=",j.get("url")); break
    except Exception as e: print(tag,"FAIL",repr(e)[:80])
