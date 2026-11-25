#!/usr/bin/env python3
"""审批点选原型（隔离，仅本地回环，零外部依赖）。

- GET  /              中文页面：审批项 + cron 任务状态 + 历史决定
- GET  /api/state     当前 state（JSON）
- POST /api/decide    {"id","title","decision":"approve|reject","source","note"}
                      决定写入 approval-decisions.json（带时间戳，原子写）

边界：只写本地 state 文件；不遥控生产审批、不发外部消息、不改生产 config/cron/模型。
"""
import json, os, threading
from datetime import datetime, timezone, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
ITEMS = os.path.join(HERE, "items.json")
STATE = os.path.join(HERE, "approval-decisions.json")
CST = timezone(timedelta(hours=8))
LOCK = threading.Lock()

VALID = {"approve", "reject"}


def load_state():
    try:
        return json.load(open(STATE, encoding="utf-8"))
    except Exception:
        return {"decisions": []}


def save_state(data):
    data.setdefault("decisions", [])
    tmp = STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, STATE)


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def render():
    items = {"approvables": [], "cron_tasks": [], "counts": {}}
    try:
        items = json.load(open(ITEMS, encoding="utf-8"))
    except Exception as e:
        items["load_error"] = str(e)
    state = load_state()
    # 最新决定按 id 索引
    latest = {}
    for d in state["decisions"]:
        latest[d["id"]] = d
    n_appr = sum(1 for d in state["decisions"] if d["decision"] == "approve")
    n_rej = sum(1 for d in state["decisions"] if d["decision"] == "reject")

    rows = []
    for it in items.get("approvables", []):
        iid = it["id"]
        dec = latest.get(iid)
        if dec:
            badge = ("<span class='b ok'>已批准</span>" if dec["decision"] == "approve"
                     else "<span class='b no'>已拒绝</span>")
            when = esc(dec.get("timestamp", ""))
            btns = f"<button class='ghost' data-id='{esc(iid)}' data-act='approve'>改批准</button> " \
                   f"<button class='ghost' data-id='{esc(iid)}' data-act='reject'>改拒绝</button>"
        else:
            badge = "<span class='b wait'>待决定</span>"
            when = "—"
            btns = f"<button class='yes' data-id='{esc(iid)}' data-act='approve'>批准</button> " \
                   f"<button class='no' data-id='{esc(iid)}' data-act='reject'>拒绝</button>"
        detail = esc(it.get("detail", ""))
        rows.append(f"""<div class="card">
  <div class="t">{esc(it['title'])}</div>
  <div class="meta">{esc(it.get('source',''))} · {badge} · 最近决定：{when}</div>
  {f'<div class="d">{detail}</div>' if detail else ''}
  <div class="acts">{btns}</div>
</div>""")

    cron_rows = []
    for it in items.get("cron_tasks", []):
        st = it.get("status", "")
        cls = "ok" if st in ("ok", "启用/无近期状态") else "no"
        cron_rows.append(f"<div class='crow'><span>{esc(it['title'])}</span>"
                         f"<span class='b {cls}'>{esc(st)}</span></div>")

    hist_rows = []
    for d in reversed(state["decisions"]):
        tag = "批准" if d["decision"] == "approve" else "拒绝"
        cls = "ok" if d["decision"] == "approve" else "no"
        note = esc(d.get("note", ""))
        hist_rows.append(f"<div class='hrow'><span class='b {cls}'>{tag}</span> "
                         f"<span class='ht'>{esc(d.get('title',''))}</span> "
                         f"<span class='hm'>{esc(d.get('timestamp',''))}</span>"
                         f"{f'<div class=hn>{note}</div>' if note else ''}</div>")

    gen = esc(items.get("generated_at", "未知"))
    return f"""<!doctype html>
<html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>审批点选原型</title>
<style>
*{{box-sizing:border-box}}body{{font-family:-apple-system,'PingFang SC',sans-serif;background:#f5f6f8;color:#1c2430;margin:0;padding:18px}}
.wrap{{max-width:760px;margin:auto}}h1{{font-size:20px;margin:0 0 4px}}.sub{{color:#6b7480;font-size:13px;margin-bottom:18px;line-height:1.6}}
.note{{background:#fff8e6;border:1px solid #f0d999;color:#7a5b12;padding:10px 12px;border-radius:8px;font-size:12.5px;line-height:1.6;margin-bottom:18px}}
h2{{font-size:15px;margin:22px 0 10px}}
.card{{background:#fff;border:1px solid #e6e9ee;border-radius:10px;padding:13px 14px;margin-bottom:10px}}
.card .t{{font-weight:600;font-size:14.5px;line-height:1.5}}.meta{{color:#8a929e;font-size:12px;margin-top:5px}}
.d{{color:#5a6470;font-size:12.5px;line-height:1.55;margin-top:7px;background:#f8f9fb;padding:7px 9px;border-radius:6px}}
.acts{{margin-top:10px}}button{{font-size:13px;border:0;border-radius:7px;padding:7px 15px;cursor:pointer;margin-right:6px}}
.yes{{background:#1a9c6b;color:#fff}}.no{{background:#d94a4a;color:#fff}}.ghost{{background:#eef0f3;color:#49525e}}
.b{{display:inline-block;font-size:11px;padding:2px 7px;border-radius:5px}}
.b.ok{{background:#e3f6ed;color:#137a52}}.b.no{{background:#fdeaea;color:#b32d2d}}.b.wait{{background:#eef0f3;color:#6b7480}}
.crow{{display:flex;justify-content:space-between;gap:10px;background:#fff;border:1px solid #e6e9ee;border-radius:8px;padding:8px 12px;margin-bottom:6px;font-size:12.5px}}
.crow>span:first-child{{flex:1}}.hrow{{font-size:12.5px;padding:8px 0;border-bottom:1px solid #eceff3}}
.ht{{font-weight:600}}.hm{{color:#9aa2ae;margin-left:6px}}.hn{{color:#6b7480;margin-top:3px}}
#msg{{position:fixed;bottom:20px;left:50%;transform:translateX(-50%);background:#1c2430;color:#fff;padding:9px 18px;border-radius:8px;font-size:13px;opacity:0;transition:.2s;pointer-events:none}}
.empty{{color:#9aa2ae;font-size:13px;padding:12px;background:#fff;border-radius:8px}}
</style></head><body><div class="wrap">
<h1>审批点选原型</h1>
<div class="sub">待拍板 {len(items.get('approvables',[]))} 项 · cron 任务 {len(items.get('cron_tasks',[]))} 项 · 已批准 {n_appr} · 已拒绝 {n_rej}<br>数据生成：{gen} · 数据源 jobs.json / TASKS.md / B-项目总台账.md（均只读）</div>
<div class="note"><b>边界</b>：点按钮只把决定写入本地 approval-decisions.json，不遥控生产审批、不发外部消息、不改生产配置/定时任务/模型。将来接官方安全接口的方式见 README。</div>
<h2>待拍板（可点批准 / 拒绝）</h2>
{''.join(rows) if rows else '<div class="empty">没有待拍板项</div>'}
<h2>历史决定</h2>
<div class="card">{''.join(hist_rows) if hist_rows else '<div class="empty">还没有任何决定</div>'}</div>
<h2>cron 任务状态（只读展示，非审批项）</h2>
{''.join(cron_rows)}
</div><div id="msg"></div>
<script>
function toast(t){{var m=document.getElementById('msg');m.textContent=t;m.style.opacity=1;setTimeout(()=>m.style.opacity=0,1800)}}
document.querySelectorAll('button[data-id]').forEach(b=>b.onclick=async()=>{{
  var id=b.dataset.id,act=b.dataset.act;
  var note=act==='reject'?prompt('拒绝理由（可留空）：'):'';
  if(note===null)return;
  var res=await fetch('/api/decide',{{method:'POST',headers:{{'Content-Type':'application/json'}},
    body:JSON.stringify({{id:id,decision:act,note:note||''}})}});
  var j=await res.json();
  if(j.ok){{toast((act==='approve'?'已批准':'已拒绝')+'，已写入本地 state');location.reload()}}
  else{{toast('写入失败：'+(j.error||'未知'))}}
}});
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="text/html; charset=utf-8"):
        raw = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/state":
            self.send(200, json.dumps(load_state(), ensure_ascii=False), "application/json; charset=utf-8")
        elif path in ("/", "/index.html"):
            self.send(200, render())
        else:
            self.send(404, "未找到", "text/plain; charset=utf-8")

    def do_POST(self):
        path = urlparse(self.path).path
        if path != "/api/decide":
            self.send(404, json.dumps({"ok": False, "error": "路径不存在"}), "application/json; charset=utf-8")
            return
        try:
            n = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(n).decode("utf-8"))
        except Exception as e:
            self.send(400, json.dumps({"ok": False, "error": "请求体错误: " + str(e)}), "application/json; charset=utf-8")
            return
        iid = str(body.get("id", ""))
        decision = str(body.get("decision", ""))
        if not iid or decision not in VALID:
            self.send(400, json.dumps({"ok": False, "error": "id 或 decision 非法"}), "application/json; charset=utf-8")
            return
        # 从 items.json 反查标题/来源，防止前端伪造
        title, source = iid, ""
        try:
            items = json.load(open(ITEMS, encoding="utf-8"))
            for it in items.get("approvables", []):
                if it["id"] == iid:
                    title, source = it["title"], it.get("source", "")
                    break
        except Exception:
            pass
        decision_obj = {
            "id": iid,
            "title": title,
            "source": source,
            "decision": decision,
            "note": str(body.get("note", ""))[:300],
            "timestamp": datetime.now(CST).isoformat(timespec="seconds"),
        }
        with LOCK:
            state = load_state()
            state["decisions"].append(decision_obj)
            save_state(state)
        self.send(200, json.dumps({"ok": True, "decision": decision_obj}, ensure_ascii=False), "application/json; charset=utf-8")


if __name__ == "__main__":
    host = os.environ.get("APPROVAL_UI_HOST", "127.0.0.1")
    port = int(os.environ.get("APPROVAL_UI_PORT", "8765"))
    srv = ThreadingHTTPServer((host, port), Handler)
    print(f"审批点选原型启动: http://{host}:{port}  (仅本地回环，未配公网)")
    srv.serve_forever()
