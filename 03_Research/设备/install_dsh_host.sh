#!/bin/bash
# 宿主机装 DSH + 配 key + 起 Web + nginx 反代 /dsh/
set -u
LOG=/var/log/dsh-install.log
exec > >(tee -a "$LOG") 2>&1
echo "=== DSH 部署开始 $(date '+%F %T') ==="

echo "=== [1] 装 DSH(npm 国内镜像) ==="
export npm_config_registry=https://registry.npmjs.org
npm install -g @deepseek-ai/dsh@latest 2>&1 | tail -25
if ! command -v dsh >/dev/null 2>&1; then
  echo "INSTALL_FAIL"; echo "=== DSH_DONE rc=1 ==="; exit 1
fi
echo "已装: $(dsh --version 2>&1 | head -1)"

echo "=== [2] 配 key 到 ~/.dsh/.env(不回显) ==="
mkdir -p /root/.dsh
grep '^DEEPSEEK_API_KEY=' /opt/hermes-agent/data/.env > /root/.dsh/.env
echo 'DSH_TELEMETRY_DISABLED=1' >> /root/.dsh/.env
chmod 600 /root/.dsh/.env
echo "key 已写入, 长度=$(grep '^DEEPSEEK_API_KEY=' /root/.dsh/.env | awk -F= '{print length($2)}')"

echo "=== [3] 起 web 服务(3080) ==="
pkill -f 'dsh web' 2>/dev/null || true
sleep 1
nohup dsh web > /var/log/dsh-web.log 2>&1 &
echo "dsh web pid=$!"
sleep 12
echo "--- 启动日志尾部 ---"
tail -25 /var/log/dsh-web.log
echo "--- 3080 监听 ---"
(ss -ltnp 2>/dev/null || netstat -ltnp 2>/dev/null) | grep 3080 || echo "3080 未监听"

echo "=== [4] nginx 反代 /dsh/ + vault 口令 ==="
cp /etc/nginx/conf.d/deploy.conf /etc/nginx/conf.d/deploy.conf.bak-dsh-$(date +%Y%m%d%H%M%S)
python3 - <<'PY'
p='/etc/nginx/conf.d/deploy.conf'
s=open(p).read()
if 'location /dsh/' in s:
    print('dsh location 已存在, 跳过')
else:
    loc='''
    location = /dsh { return 301 /dsh/; }
    location /dsh/ {
        auth_basic "vault";
        auth_basic_user_file /etc/nginx/.wb_htpasswd;
        proxy_pass http://127.0.0.1:3080/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_read_timeout 300s;
    }
'''
    idx=s.rfind('}')
    s=s[:idx]+loc+s[idx:]
    open(p,'w').write(s)
    print('dsh location 已写入')
PY
if nginx -t 2>&1; then nginx -s reload 2>&1 && echo "NGINX_OK"; else echo "NGINX_FAIL"; fi

echo "=== [5] 自检 ==="
echo "本机 3080: $(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:3080/ 2>&1)"
echo "外网 /dsh/(无口令应 401): $(curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1/dsh/ 2>&1)"
echo "=== DSH_DONE rc=0 ==="
