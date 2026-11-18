#!/usr/bin/env python3
"""实时：我正在处理的这一轮，细到每一步工具。只读 state.db，每 2 秒重生成，0 模型调用。
用法: LIVE_DB=file:/path/state.db?mode=ro LIVE_OUT=/srv/www/live/index.html python3 gen_live.py [session_id] [--watch]
不传 session_id 时自动取最近活跃会话。
"""
import sqlite3, datetime as dt, json, sys, time, os, re

DB = os.environ.get("LIVE_DB", "file:/opt/data/state.db?mode=ro")
OUT = os.environ.get("LIVE_OUT", "/opt/data/cache/scratch/mockup/live.html")
TZ = dt.timezone(dt.timedelta(hours=8))
args = [a for a in sys.argv[1:] if not a.startswith("--")]
SID = args[0] if args else None

TAG = {"terminal": ("命令", "cmd"), "execute_code": ("算数", "cmd"), "browser_exec": ("浏览器", "cmd"),
       "read_file": ("读文件", "file"), "write_file": ("写文件", "file"), "patch": ("改文件", "file"),
       "search_files": ("找文件", "file"), "vision_analyze": ("看图", "file"),
       "web_search": ("上网查", "net"), "web_extract": ("抓网页", "net"),
       "skill_view": ("查技能", "tool"), "clarify": ("问你", "tool"), "memory": ("记笔记", "tool"),
       "delegate_task": ("派子代理", "tool"), "text_to_speech": ("做语音", "tool"),
       "tool_call": ("外部工具", "tool")}

def now(): return dt.datetime.now(TZ).replace(tzinfo=None)
def ts(x): return dt.datetime.fromtimestamp(float(x), TZ).replace(tzinfo=None)

def cut(s, n=54):
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[:n] + "…"

def summarize(name, a):
    """把一次工具调用说成人话。"""
    try:
        if name == "terminal":
            cmd = a.get("command", "")
            if "python3 - <<" in cmd or "python3 -c" in cmd:
                return "跑一段 python 脚本"
            m = re.search(r"([\w\.\-/]+\.(?:py|sh))", cmd)
            if m: return cut("跑脚本 " + os.path.basename(m.group(1)), 40)
            return cut(cmd, 52)
        if name == "execute_code":
            c = a.get("code", "")
            m = re.search(r"^#\s*(.+)", c.strip()) if c else None
            return cut(m.group(1) if m else "改一段代码", 46)
        if name == "browser_exec":
            c = a.get("code", "")
            m = re.search(r"^#\s*(.+)", c.strip()) if c else None
            return cut(m.group(1) if m else "开浏览器操作", 46)
        if name in ("read_file", "write_file", "patch"):
            p = a.get("path", "")
            extra = ""
            if name == "write_file" and a.get("content"):
                extra = f" · {len(a['content'])//1024 or 1} KB"
            return cut(os.path.basename(p) + extra, 44)
        if name == "search_files":
            return cut("找 " + str(a.get("pattern", "")), 40)
        if name == "vision_analyze":
            return cut("看 " + os.path.basename(str(a.get("image_url", ""))), 40)
        if name == "web_search":
            return cut("查「" + str(a.get("query", "")) + "」", 46)
        if name == "web_extract":
            u = a.get("urls") or []
            return cut("抓 " + (u[0].split("/")[2] if u else "网页"), 40)
        if name == "skill_view":
            return cut("查技能 " + str(a.get("name", "")), 40)
        if name == "memory":
            return "写长期记忆（" + str(a.get("target", "memory")) + "）"
        if name == "delegate_task":
            return f"派 {len(a.get('tasks') or [])} 个子代理干活"
        if name == "clarify":
            return cut("向你提问：" + str((a.get("questions") or [{}])[0].get("question", "")), 40)
        return cut(name, 30)
    except Exception:
        return name

def build():
    c = sqlite3.connect(DB, uri=True); c.row_factory = sqlite3.Row
    sid = SID
    if not sid:
        try:
            r = c.execute("select conversation_id as sid from session_turn_leases order by acquired_at desc limit 1").fetchone()
        except Exception:
            r = None
        sid = r[0] if r else (c.execute("select id from sessions order by started_at desc limit 1").fetchone() or [""])[0]
    s = c.execute("select * from sessions where id=?", (sid,)).fetchone(); s = dict(s) if s else {}
    lease = c.execute("select * from session_turn_leases where conversation_id=?", (sid,)).fetchone()
    lease = dict(lease) if lease else {}
    msgs = [dict(r) for r in c.execute(
        "select id,timestamp,role,tool_name,tool_calls,tool_call_id,content from messages "
        "where session_id=? order by timestamp desc,timestamp desc limit 30", (sid,))]
    msgs.reverse()
    q = [dict(r) for r in c.execute(
        "select seq from session_admissions where target_session_id=? and status='started'", (sid,))]
    subs = [dict(r) for r in c.execute(
        "select delegation_id,state from async_delegations where origin_session like '%weixin%' "
        "and state not in ('completed','failed','cancelled')")]

    N = now()
    calls = {}          # call_id -> (时间, 工具名, 摘要)
    events = []         # (时间, 类别, 标签, 文本, 额外)
    for m in msgs:
        t = ts(m["timestamp"]) if m["timestamp"] else None
        if m["role"] == "assistant" and m["tool_calls"]:
            try:
                tcs = json.loads(m["tool_calls"])
            except Exception:
                tcs = []
            for tc in tcs:
                fn = (tc.get("function") or {})
                nm = fn.get("name") or "tool"
                try: aa = json.loads(fn.get("arguments") or "{}")
                except Exception: aa = {}
                cid = tc.get("call_id") or tc.get("id")
                label, cls = TAG.get(nm, ("工具", "tool"))
                idx = len(events)
                calls[cid] = (t, nm, summarize(nm, aa), label, idx)
                events.append((t, "call:" + cls, "我", f"{label} · {summarize(nm, aa)}", None))
        elif m["role"] == "tool":
            cid = m.get("tool_call_id")
            info = calls.get(cid)
            n = len((m.get("content") or "").splitlines())
            sec = (t - info[0]).total_seconds() if (info and t and info[0]) else None
            if info:
                used = ""
                if sec is not None:
                    used = f" · {sec:.1f} 秒" if sec < 90 else f" · {sec/60:.0f} 分钟"
                txt = f"{info[3]} · {info[2]} → 回来 {n} 行{used}"
                events[info[4]] = (info[0], "done", "我", txt, None)
            else:
                events.append((t, "done", "我", f"{m.get('tool_name') or '工具'} 回来 {n} 行", None))
        elif m["role"] == "user":
            txt = (m.get("content") or "")
            if "Gateway message origin" in txt:
                continue
            events.append((t, "user", "你", cut(txt.replace("\n", " "), 60), None))
        elif m["role"] == "assistant":
            txt = (m.get("content") or "").strip()
            if not txt:
                continue
            events.append((t, "me", "我", cut(txt.replace("\n", " "), 60), None))

    stream = []
    for t, cls, who, txt, _ in events[-12:]:
        secs = int((N - t).total_seconds()) if t else 0
        ago = f"{secs} 秒前" if secs < 60 else (f"{secs//60} 分前" if secs < 3600 else f"{secs//3600} 小时前")
        stream.append(f'<div class="ev {cls}"><span class="et">{t.strftime("%H:%M:%S") if t else "--"}</span>'
                      f'<span class="who {cls}">{who}</span><span class="ex">{txt}</span>'
                      f'<span class="ea">{ago}</span></div>')

    # 当前状态：最后一条是什么，就知道我在等谁
    last = msgs[-1] if msgs else {}
    lr = last.get("role")
    if lr == "tool":
        st_txt, st_col = "我在看刚跑完的结果，接着往下做", "var(--ok)"
    elif lr == "assistant" and last.get("tool_calls"):
        st_txt, st_col = "我正在跑工具", "var(--ok)"
    elif lr == "user":
        st_txt, st_col = "你的消息到了，我开始处理", "var(--cy)"
    else:
        st_txt, st_col = "我在写回复给你", "var(--ok)"
    if not lease:
        st_txt, st_col = "空闲，等你说话", "var(--dim)"

    started = ts(lease["acquired_at"]) if lease.get("acquired_at") else None
    elapsed = int((N - started).total_seconds()) if started else 0
    turn_no = c.execute("select count(*) from messages where session_id=? and role='user'", (sid,)).fetchone()[0]

    inp = int(s.get("input_tokens") or 0); out = int(s.get("output_tokens") or 0)
    cache = int(s.get("cache_read_tokens") or 0); reas = int(s.get("reasoning_tokens") or 0)
    mt = (inp + out + cache + reas) / 1e6
    cost = float(s.get("estimated_cost_usd") or 0) * 7.2
    dur_all = int((N - ts(s["started_at"])).total_seconds() / 60) if s.get("started_at") else 0

    doc = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="refresh" content="2">
<title>实时 · 我现在在做什么</title><style>
:root{{--bg:#06080a;--line:#151b21;--dim:#5b6570;--fg:#e9eef2;--ok:#2ee6a0;--cy:#38e0d0;--us:#7aa2ff;--warn:#ffb020}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--fg);padding:14px;
 font:14px/1.5 -apple-system,BlinkMacSystemFont,"PingFang SC",sans-serif;
 background-image:radial-gradient(130% 50% at 50% -8%,rgba(46,230,160,.11),transparent 66%)}}
.hd{{display:flex;justify-content:space-between;font-size:10.5px;color:var(--dim);letter-spacing:.1em;margin-bottom:10px}}
.led{{display:inline-block;width:6px;height:6px;border-radius:50%;background:{st_col};box-shadow:0 0 8px {st_col};margin-right:5px;animation:p 1.4s infinite}}
@keyframes p{{50%{{opacity:.25}}}}
.now{{border:1px solid var(--line);border-radius:13px;padding:12px 13px;background:rgba(255,255,255,.03)}}
.st{{font-size:14.5px;font-weight:700;color:{st_col}}}
.sb{{font-size:11px;color:#93a0aa;margin-top:5px;line-height:1.65}}
.sb b{{color:var(--cy);font-variant-numeric:tabular-nums}}
.grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;margin:10px 0 2px}}
.k{{background:rgba(255,255,255,.03);border:1px solid var(--line);border-radius:9px;padding:7px 5px;text-align:center}}
.k b{{display:block;font-size:15px;font-weight:800;font-variant-numeric:tabular-nums}}
.k span{{display:block;font-size:8.5px;color:var(--dim);margin-top:1px}}
h2{{font-size:9.5px;color:var(--dim);letter-spacing:.14em;font-weight:600;margin:14px 0 6px}}
.ev{{display:flex;align-items:flex-start;gap:6px;padding:5px 0;border-bottom:1px solid #0e1317;font-size:11.5px;line-height:1.45}}
.et{{width:48px;color:#525c66;font-variant-numeric:tabular-nums;font-size:10px;padding-top:1px}}
.who{{width:18px;height:16px;border-radius:4px;font-size:9px;text-align:center;line-height:16px;flex:none;margin-top:1px;
 background:#1b2229;color:#8b959f}}
.who.user{{background:rgba(122,162,255,.18);color:#9db8ff}}
.who.call{{background:rgba(56,224,208,.16);color:#5ee6d8}}
.who.done{{background:rgba(46,230,160,.14);color:#6fdcae}}
.who.me{{background:rgba(255,255,255,.08);color:#c3ccd4}}
.ex{{flex:1;color:#bcc6cf;word-break:break-word}}
.ev.done .ex{{color:#8fa0ab}} .ev.user .ex{{color:#c8d6ff}}
.ea{{color:#3f4952;font-size:9.5px;white-space:nowrap;padding-top:2px}}
.note{{margin-top:10px;font-size:10.5px;border-radius:9px;padding:8px 10px}}
.warn{{color:var(--warn);border:1px solid rgba(255,176,32,.3);background:rgba(255,176,32,.06)}}
.okmsg{{color:#7fd6b0;border:1px solid rgba(46,230,160,.22);background:rgba(46,230,160,.05)}}
.ft{{margin-top:10px;font-size:9.5px;color:#39424b;text-align:center}}
</style></head><body>

<div class="hd"><span>现在 {N.strftime("%H:%M:%S")}</span><span><i class="led"></i>每 2 秒刷新</span></div>

<div class="now">
  <div class="st">{st_txt}</div>
  <div class="sb">你的第 <b>{turn_no}</b> 条 · 这一轮 <b>{elapsed//60} 分 {elapsed%60} 秒</b>
   · 这场聊天开了 {dur_all} 分钟</div>
</div>

<div class="grid">
  <div class="k"><b>{len(q)}</b><span>排队中</span></div>
  <div class="k"><b>{len(subs)}</b><span>子代理在跑</span></div>
  <div class="k"><b>{mt:.1f}</b><span>本场 Mt</span></div>
  <div class="k"><b>¥{cost:.1f}</b><span>本场估算</span></div>
</div>

<h2>一步一步（最新 12 步）</h2>
{"".join(stream) or '<div class="ex" style="color:#4a5460">这一轮还没开始动</div>'}

{'<div class="note warn">你有 ' + str(len(q)) + ' 条消息在排队，我手上这条处理完就接</div>' if q else '<div class="note okmsg">没有排队，你说一句我就在处理</div>'}

<div class="ft">读运行库生成于 {N.strftime("%H:%M:%S")} · 不调模型 · 消耗单位 t</div>
</body></html>'''
    open(OUT, "w").write(doc)
    return {"轮次": turn_no, "状态": st_txt, "排队": len(q), "事件": len(events),
            "本场Mt": round(mt, 2), "最近一步": events[-1][3] if events else "-"}

if __name__ == "__main__":
    if "--watch" in sys.argv:
        while True:
            try: print(build(), flush=True)
            except Exception as e: print("ERR", e, flush=True)
            time.sleep(2)
    else:
        print(build())
