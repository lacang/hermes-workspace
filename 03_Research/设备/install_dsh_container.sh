#!/bin/bash
# 容器内装 DSH(Node 26 满足版本门槛) + 配 key + 起 web, 宿主机 nginx 反代 /dsh/
set -u
export http_proxy=http://127.0.0.1:7890 https_proxy=http://127.0.0.1:7890
echo "=== [1] 容器装 DSH ==="
npm install -g @deepseek-ai/dsh@latest --registry=https://registry.npmjs.org 2>&1 | tail -15
DSH=$(which dsh 2>/dev/null)
if [ -z "$DSH" ]; then echo "INSTALL_FAIL"; exit 1; fi
echo "dsh=$DSH node=$(node -v)"
echo "=== [2] 配 key ==="
mkdir -p /root/.dsh
grep '^DEEPSEEK_API_KEY=' /opt/data/.env > /root/.dsh/.env
echo 'DSH_TELEMETRY_DISABLED=1' >> /root/.dsh/.env
chmod 600 /root/.dsh/.env
echo "key 长度=$(grep '^DEEPSEEK_API_KEY=' /root/.dsh/.env | awk -F= '{print length($2)}')"
echo "=== [3] 试跑 --version ==="
timeout 20 dsh --version 2>&1 | head -5; echo "rc=${PIPESTATUS[0]}"
echo "=== [4] 起 web 0.0.0.0:3080 ==="
pkill -f 'dsh web' 2>/dev/null || true; sleep 1
nohup dsh web --host 0.0.0.0 --port 3080 > /opt/data/cache/dsh-web.log 2>&1 &
echo "pid=$!"; sleep 15
echo "--- 日志 ---"; tail -30 /opt/data/cache/dsh-web.log
echo "--- 3080 ---"; (ss -ltnp 2>/dev/null||netstat -ltnp 2>/dev/null)|grep 3080||echo 未监听
echo "=== [5] nginx 反代(宿主机) ==="
ssh -o ConnectTimeout=10 -i /opt/data/.ssh/id_vault root@120.53.91.20 'bash -s' <<'EOSSH'
cp /etc/nginx/conf.d/deploy.conf /etc/nginx/conf.d/deploy.conf.bak-dsh2-$(date +%Y%m%d%H%M%S)
python3 - <<'PY'
p='/etc/nginx/conf.d/deploy.conf'; s=open(p).read()
if 'location /dsh/' in s:
    print('已存在')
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
    i=s.rfind('}'); s=s[:i]+loc+s[i:]; open(p,'w').write(s); print('已写入')
PY
nginx -t 2>&1 && nginx -s reload 2>&1 && echo NGINX_OK || echo NGINX_FAIL
echo "外网检查(应 401): $(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1/dsh/ 2>&1)"
EOSSH
echo "=== DSH2_DONE ==="
