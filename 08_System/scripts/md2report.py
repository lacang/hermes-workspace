#!/usr/bin/env python3
"""报告 Markdown → 可复制的移动端网页。

用法：
    python3 md2report.py <报告.md> [输出目录，默认 /opt/data/cache/reports_out]

生成后在右上角有固定「复制全文」按钮，手机上点一下复制整篇。
"""
import sys, os, re, html, pathlib
import markdown

TPL = """<!DOCTYPE html>
<html lang="zh-CN"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>__TITLE__</title>
<style>
:root{--fg:#1c1c1e;--bg:#fbfbfd;--muted:#6b7280;--line:#e3e3e8;--accent:#0a84ff;--code:#f2f2f7}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);
 font:16px/1.75 -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
 -webkit-text-size-adjust:100%;}
#bar{position:fixed;top:0;left:0;right:0;height:52px;display:flex;align-items:center;
 justify-content:space-between;padding:0 14px;background:rgba(251,251,253,.92);
 backdrop-filter:saturate(180%) blur(14px);border-bottom:1px solid var(--line);z-index:99}
#bar .t{font-size:14px;color:var(--muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:52%}
#copy{border:0;border-radius:999px;background:var(--accent);color:#fff;font-size:14px;
 padding:9px 18px;font-weight:600;cursor:pointer;white-space:nowrap;transition:.15s}
#copy:active{transform:scale(.96)}
#copy.done{background:#34c759}
#wrap{max-width:760px;margin:0 auto;padding:70px 18px 80px}
h1{font-size:22px;line-height:1.4;margin:.2em 0 .8em;letter-spacing:-.01em}
h2{font-size:18px;margin:2em 0 .6em;padding-top:.6em;border-top:1px solid var(--line)}
h3{font-size:16px;margin:1.6em 0 .5em;color:#2c2c2e}
h4{font-size:15px;margin:1.2em 0 .4em}
p,li{word-break:break-word}
ul,ol{padding-left:1.3em}
li{margin:.25em 0}
table{width:100%;border-collapse:collapse;display:block;overflow-x:auto;font-size:14px;margin:1em 0}
th,td{border:1px solid var(--line);padding:7px 9px;text-align:left;vertical-align:top}
th{background:var(--code);font-weight:600;white-space:nowrap}
code{background:var(--code);padding:.12em .38em;border-radius:5px;font-size:.9em;
 font-family:ui-monospace,SFMono-Regular,Menlo,monospace}
pre{background:var(--code);padding:12px 14px;border-radius:10px;overflow-x:auto;font-size:13px;line-height:1.55}
pre code{background:none;padding:0}
blockquote{margin:1em 0;padding:.6em 1em;border-left:3px solid var(--accent);
 background:rgba(10,132,255,.06);color:#3a3a3c;border-radius:0 8px 8px 0}
blockquote p{margin:.3em 0}
hr{border:0;border-top:1px solid var(--line);margin:2em 0}
a{color:var(--accent)}
strong{font-weight:650}
</style></head><body>
<div id="bar"><div class="t">__SHORTTITLE__</div><button id="copy">复制全文</button></div>
<article id="wrap">__BODY__</article>
<script>
(function(){
  var btn=document.getElementById('copy'), art=document.getElementById('wrap');
  function done(){btn.textContent='已复制';btn.classList.add('done');
    setTimeout(function(){btn.textContent='复制全文';btn.classList.remove('done')},2000);}
  function fallback(t){
    var ta=document.createElement('textarea');ta.value=t;ta.style.position='fixed';
    ta.style.top='-9999px';document.body.appendChild(ta);ta.select();
    try{document.execCommand('copy');done();}catch(e){alert('复制失败，请长按选择');}
    document.body.removeChild(ta);
  }
  btn.addEventListener('click',function(){
    var t=art.innerText||art.textContent;
    if(navigator.clipboard&&window.isSecureContext){
      navigator.clipboard.writeText(t).then(done,function(){fallback(t)});
    }else{fallback(t);}
  });
})();
</script></body></html>"""

def convert(md_path, outdir):
    p = pathlib.Path(md_path)
    text = p.read_text(encoding="utf-8")
    # 去掉 YAML frontmatter
    text = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.S)
    title = p.stem
    m = re.search(r"^#\s+(.+)$", text, flags=re.M)
    if m: title = m.group(1).strip()
    body = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists", "nl2br"])
    out = TPL.replace("__TITLE__", html.escape(title)) \
             .replace("__SHORTTITLE__", html.escape(title[:26])) \
             .replace("__BODY__", body)
    os.makedirs(outdir, exist_ok=True)
    dst = pathlib.Path(outdir) / (p.stem + ".html")
    dst.write_text(out, encoding="utf-8")
    return dst

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: md2report.py <报告.md> [输出目录]"); sys.exit(1)
    outdir = sys.argv[2] if len(sys.argv) > 2 else "/opt/data/cache/reports_out"
    print(convert(sys.argv[1], outdir))
