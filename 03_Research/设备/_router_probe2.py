import hashlib,time,json,urllib.request,urllib.parse,http.cookiejar,sys,re
pw=sys.stdin.read().strip(); base="http://192.168.31.1"
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders=[("User-Agent","Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15) AppleWebKit/537.36")]
try:
    home=op.open(base+"/",timeout=8).read().decode("utf-8","replace")
    print("HOME_LEN:",len(home))
    # 找 token/nonce 字段
    for kw in ["token","nonce","serviceToken"]:
        m=re.findall(r'%s["\']?\s*[:=]\s*["\']([^"\']+)'%kw,home)
        if m: print("FOUND",kw,"=",m[0][:60])
    print("COOKIES:",[c.name for c in cj])
except Exception as e:
    print("HOME_FAIL:",repr(e))
# 尝试 init_info 接口拿 nonce
for path in ["/cgi-bin/luci/api/xqsystem/init_info","/cgi-bin/luci/api/misystem/init_info"]:
    try:
        r=op.open(base+path,timeout=6).read().decode("utf-8","replace")
        print(path,"->",r[:300])
    except Exception as e:
        print(path,"FAIL",repr(e)[:60])
