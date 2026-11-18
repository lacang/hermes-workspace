#!/usr/bin/env python3
"""在宿主机上装：systemd 服务 + nginx 路由 + 总入口第一张卡。幂等。"""
import subprocess, pathlib, sys, os

UNIT = """[Unit]
Description=Hermes 实时页生成（每 2 秒，只读 state.db）
After=network.target

[Service]
Type=simple
Environment=LIVE_DB=file:/opt/hermes-agent/data/state.db?mode=ro
Environment=LIVE_OUT=/srv/www/live/index.html
ExecStart=/usr/bin/python3 /opt/hermes-agent/data/deploy/live/gen_live.py --watch
Restart=always
RestartSec=3
Nice=10

[Install]
WantedBy=multi-user.target
"""

NGINX_BLOCK = """    location = /live { return 301 /live/; }
    location /live/ {
        auth_basic "vault";
        auth_basic_user_file /etc/nginx/.wb_htpasswd;
        alias /srv/www/live/;
        index index.html;
        add_header Cache-Control "no-store";
    }

"""

CARD = """<a class="card hero" href="http://120.53.91.20/live/">
  <div class="row"><span class="name">实时 · 我现在在做什么</span><span class="tag live">LIVE</span></div>
  <div class="desc">每一步工具、命令、耗时；排队几条；本场消耗多少 t</div>
  <div class="url">/live/ · 口令同工作台</div>
</a>

"""

HERO_CSS = """a.card.hero{border-color:#238636;background:linear-gradient(180deg,#132a1c,#161b22 70%);box-shadow:0 0 0 1px rgba(35,134,54,.25),0 6px 18px -8px rgba(63,185,80,.35)}
a.card.hero .name{color:#3fb950}
a.card.hero .tag.live{animation:blink 2.2s infinite}
@keyframes blink{50%{opacity:.45}}
"""

log = []
def run(cmd, check=True):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    log.append((cmd, r.returncode, (r.stdout or r.stderr).strip()[:200]))
    if check and r.returncode != 0:
        print("FAILED:", cmd, r.stderr[:300]); sys.exit(1)
    return r

# 1 systemd
pathlib.Path("/etc/systemd/system/hermes-live.service").write_text(UNIT)
run("systemctl daemon-reload")
run("systemctl enable --now hermes-live.service")
run("systemctl restart hermes-live.service")

# 2 nginx
conf = pathlib.Path("/etc/nginx/conf.d/deploy.conf")
txt = conf.read_text()
if "location /live/" not in txt:
    anchor = "    location = /chat { return 301 /chat/; }"
    if anchor not in txt:
        print("FAILED: 找不到 /chat 锚点"); sys.exit(1)
    conf.write_text(txt.replace(anchor, NGINX_BLOCK + anchor, 1))
    log.append(("nginx 插入 /live/", 0, "ok"))
else:
    log.append(("nginx /live/ 已存在", 0, "skip"))
run("nginx -t")
run("systemctl reload nginx")

# 3 总入口第一张卡
portal = pathlib.Path("/srv/www/sleep-radio/portal.html")
pt = portal.read_text()
if 'href="http://120.53.91.20/live/"' not in pt:
    pt = pt.replace("<h2>应用</h2>\n\n", "<h2>应用</h2>\n\n" + CARD, 1)
    anchor_css = "a.card:active{border-color:#388bfd;background:#1c2430}"
    if anchor_css in pt:
        pt = pt.replace(anchor_css, anchor_css + "\n" + HERO_CSS.strip(), 1)
    portal.write_text(pt)
    log.append(("portal 插入卡片", 0, "ok"))
else:
    log.append(("portal 卡片已存在", 0, "skip"))

for c, rc, out in log:
    print(f"[{rc}] {c} → {out}")

print("\n== 服务状态 ==")
print(subprocess.run("systemctl is-active hermes-live.service; systemctl show -p MainPID --value hermes-live.service",
                     shell=True, capture_output=True, text=True).stdout.strip())
print("== 输出文件 ==")
print(subprocess.run("ls -l /srv/www/live/ | tail -2", shell=True, capture_output=True, text=True).stdout.strip())
