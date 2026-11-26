#!/bin/bash
# 容器内装 DSH 到自可控 prefix(Node 26), 配 key, 起 web, 宿主机 nginx 反代 /dsh/
set -u
PREFIX=/opt/data/.dsh_npm
DSH=$PREFIX/bin/dsh
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890
echo "node=$(node -v) prefix=$PREFIX"

echo "=== [1] 装 DSH 到 $PREFIX ==="
mkdir -p "$PREFIX"
npm install -g @deepseek-ai/dsh@latest --prefix "$PREFIX" --registry=https://registry.npmjs.org 2>&1 | tail -12
if [ ! -x "$DSH" ]; then echo "INSTALL_FAIL 找 dsh:"; find "$PREFIX" -name dsh -type l 2>/dev/null|head; exit 1; fi
echo "dsh=$DSH"

echo "=== [2] 验证 CLI 真能跑(Node26) ==="
timeout 20 "$DSH" --version 2>&1 | head -5; echo "ver_rc=${PIPESTATUS[0]}"
timeout 20 "$DSH" --help 2>&1 | head -8; echo "help_rc=${PIPESTATUS[0]}"

echo "=== [3] 配 key ==="
mkdir -p /root/.dsh 2>/dev/null || mkdir -p /opt/data/.dsh
KDIR=/root/.dsh; [ -w /root/.dsh ] || KDIR=/opt/data/.dsh
grep '^DEEPSEEK_API_KEY=' /opt/data/.env > "$KDIR/.env"
echo 'DSH_TELEMETRY_DISABLED=1' >> "$KDIR/.env"
chmod 600 "$KDIR/.env"
echo "env=$KDIR/.env keylen=$(grep '^DEEPSEEK_API_KEY=' "$KDIR/.env"|awk -F= '{print length($2)}')"
export DSH_HOME="$KDIR"

echo "=== [4] 起 web 0.0.0.0:3080 ==="
pkill -f 'dsh web' 2>/dev/null || true; sleep 1
DSH_HOME="$KDIR" nohup "$DSH" web --host 0.0.0.0 --port 3080 > /opt/data/cache/dsh-web.log 2>&1 &
echo "pid=$!"; sleep 18
echo "--- 日志 ---"; tail -40 /opt/data/cache/dsh-web.log
echo "--- 3080 ---"; (ss -ltnp 2>/dev/null||netstat -ltnp 2>/dev/null)|grep 3080||echo 未监听
echo "--- 本地探测 ---"; curl -s -o /dev/null -w '3080=%{http_code}\n' http://127.0.0.1:3080/ 2>&1

echo "=== [5] nginx 反代(宿主机) ==="
ssh -o ConnectTimeout=10 -i /opt/data/.ssh/id_vault root@120.53.91.20 'bash -s' <<'EOSSH'
cp /etc/nginx/conf.d/deploy.conf /etc/nginx/conf.d/deploy.conf.bak-dsh3-$(date +%Y%m%d%H%M%S)
python3 - <<'PY'
p='/etc/nginx/conf.d/deploy.conf'; s=open(p).read()
if 'location /dsh/' in s:
    print('已存在 /dsh/ location, 跳过写入')
else:
    loc='''
    location = /dsh { return 301 /dsh/; }
    location /dsh/ {
        auth_basic "vault";
        auth_basic_user_file /etc/nginx/.wb_htpasswd;
        proxy_pass http://172.17.0.2:3080/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_read_timeout 300s;
    }
'''
    i=s.rfind('}'); s=s[:i]+loc+s[i:]; open(p,'w').write(s); print('已写入 /dsh/ location')
PY
nginx -t 2>&1 && nginx -s reload 2>&1 && echo NGINX_OK || echo NGINX_FAIL
echo "外网无口令(应401): $(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1/dsh/)"
EOSSH
echo "=== DSH3_DONE ==="
