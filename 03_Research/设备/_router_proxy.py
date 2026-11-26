import http.server, http.client, re

UPSTREAM_HOST, UPSTREAM_PORT = "127.0.0.1", 18080   # ssh -L 隧道出口
REAL_HOST = "192.168.31.1"
LOCAL = "127.0.0.1:18081"

class H(http.server.BaseHTTPRequestHandler):
    def _handle(self):
        try:
            conn = http.client.HTTPConnection(UPSTREAM_HOST, UPSTREAM_PORT, timeout=12)
            headers = {}
            for k, v in self.headers.items():
                kl = k.lower()
                if kl in ("host", "connection", "accept-encoding", "proxy-connection"):
                    continue
                headers[k] = v
            headers["Host"] = REAL_HOST
            length = int(self.headers.get("Content-Length", "0") or 0)
            body = self.rfile.read(length) if length else None
            conn.request(self.command, self.path, body=body, headers=headers)
            resp = conn.getresponse()
            data = resp.read()
            ctype = resp.getheader("Content-Type", "")
            # 重写 body/html/js 里的绝对地址，让浏览器继续走本地代理
            if "javascript" in ctype or "html" in ctype or "json" in ctype or "text" in ctype:
                try:
                    s = data.decode("utf-8", "replace")
                    s = re.sub(r"(?:(?:https?):)?//192\.168\.31\.1(?::\d+)?", "//" + LOCAL, s)
                    s = s.replace("http://192.168.31.1", "http://" + LOCAL)
                    data = s.encode("utf-8", "replace")
                except Exception:
                    pass
            self.send_response(resp.status)
            for k, v in resp.getheaders():
                kl = k.lower()
                if kl in ("content-length", "transfer-encoding", "connection", "content-encoding"):
                    continue
                if kl == "location":
                    v = re.sub(r"(?:(?:https?):)?//192\.168\.31\.1(?::\d+)?", "//" + LOCAL, v)
                self.send_header(k, v)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            conn.close()
        except Exception as e:
            try:
                self.send_error(502, "proxy: " + repr(e))
            except Exception:
                pass
    do_GET = do_POST = do_PUT = do_DELETE = do_OPTIONS = _handle
    def log_message(self, *a):
        pass

print("proxy on http://127.0.0.1:18081 -> ssh tunnel ->", REAL_HOST, flush=True)
http.server.ThreadingHTTPServer(("127.0.0.1", 18081), H).serve_forever()
