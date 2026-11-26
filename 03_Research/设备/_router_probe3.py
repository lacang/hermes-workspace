import hashlib,time,json,urllib.request,urllib.parse,http.cookiejar,sys,re
pw=sys.stdin.read().strip(); base="http://192.168.31.1"
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders=[("User-Agent","Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15) AppleWebKit/537.36 Chrome/120")]
def get(p):
    return op.open(base+p,timeout=8).read().decode("utf-8","replace")
# 1) 走 luci 建立会话
try:
    luci=get("/cgi-bin/luci/")
    print("LUCI_LEN:",len(luci))
    for kw in ["token","nonce","serviceToken","_token"]:
        m=re.findall(r'%s["\']?\s*[:=]\s*["\']([^"\']{1,80})'%kw,luci)
        if m: print("FOUND",kw,"=",m[0])
    print("COOKIES_AFTER_LUCI:",[c.name for c in cj])
except Exception as e: print("LUCI_FAIL:",repr(e))
# 2) 完整 init_info 找 nonce
try:
    info=json.loads(get("/cgi-bin/luci/api/xqsystem/init_info"))
    print("INIT_KEYS:",list(info.keys()))
    for k in info:
        if any(x in k.lower() for x in ["nonce","token","key","time"]): print("  ",k,"=",str(info[k])[:80])
except Exception as e: print("INFO_FAIL:",repr(e))
# 3) 多种登录尝试
def login(tag,params,extra=None):
    hdr={"Content-Type":"application/x-www-form-urlencoded","Referer":base+"/cgi-bin/luci/","X-Requested-With":"XMLHttpRequest"}
    if extra: hdr.update(extra)
    try:
        req=urllib.request.Request(base+"/cgi-bin/luci/api/xqsystem/login",data=urllib.parse.urlencode(params).encode(),headers=hdr)
        r=op.open(req,timeout=8).read().decode("utf-8","replace")
        print(tag,"->",r[:200]); return r
    except Exception as e: print(tag,"FAIL",repr(e)[:80])
md5=lambda s: hashlib.md5(s.encode()).hexdigest()
# 尝试 nonce 来自 init_info 或时间戳
nonce=str(info.get("nonce",int(time.time()))) if 'info' in dir() else str(int(time.time()))
login("plain_md5",{"username":"admin","password":md5(pw),"logtype":"2"})
login("admin_plus",{"username":"admin","password":md5("admin"+pw),"logtype":"2"})
login("nonce_md5",{"username":"admin","password":md5(nonce+pw),"logtype":"2","nonce":nonce})
login("nonce_md5md5",{"username":"admin","password":md5(nonce+md5(pw)),"logtype":"2","nonce":nonce})
