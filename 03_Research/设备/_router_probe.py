import hashlib,time,json,urllib.request,urllib.parse,sys
pw=sys.stdin.read().strip(); base="http://192.168.31.1"
def post(path,data):
    req=urllib.request.Request(base+path,data=urllib.parse.urlencode(data).encode(),
        headers={"Content-Type":"application/x-www-form-urlencoded","Referer":base+"/","User-Agent":"Mozilla/5.0"})
    return urllib.request.urlopen(req,timeout=10).read().decode("utf-8","replace")
# 算法A: md5(admin+pw)
try:
    h=hashlib.md5(("admin"+pw).encode()).hexdigest()
    r=post("/cgi-bin/luci/api/xqsystem/login",{"username":"admin","password":h,"logtype":"2"})
    print("A:",r[:400])
except Exception as e: print("A_FAIL:",repr(e))
# 算法B: nonce + md5(pw)
try:
    n=str(int(time.time())); h2=hashlib.md5((n+hashlib.md5(pw.encode()).hexdigest()).encode()).hexdigest()
    r=post("/cgi-bin/luci/api/xqsystem/login",{"username":"admin","password":h2,"logtype":"2","nonce":n})
    print("B:",r[:400])
except Exception as e: print("B_FAIL:",repr(e))
