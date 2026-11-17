---
audience: 机器
permalink: vault/06-operations/hermes-手机入口-已上线
---

# Hermes 手机入口（已上线）

> 2026-11-16 10:20 CST 完成。全程只动了两处：容器 `config.yaml` 的 `dashboard.basic_auth` 段、宿主机 `/etc/nginx/conf.d/deploy.conf`。未改主模型/provider，未重启微信网关（网关 PID 41721 全程未变）。

## 一、访问方式

| 项 | 值 |
|---|---|
| 地址 | <http://120.53.91.20/hermes/> |
| 用户名 | `admin` |
| 密码 | 见容器内 `/opt/data/.hermes_dashboard_pass`（权限 600，仅一行） |
| 打开后 | 登录 → 会话列表（当前 20 条，含微信会话）→ 点 Chat 进聊天页 |
| iPhone | Safari 打开 → 分享 → 添加到主屏幕 |

**为什么密码不写在文档里**：明文只落 `/opt/data/.hermes_dashboard_pass`（600）；`config.yaml` 里只有 scrypt 哈希。取密码：`docker exec <容器> cat /opt/data/.hermes_dashboard_pass`，或直接问我。

**生效机制（实测）**：dashboard 进程环境里本来就有 `HERMES_DASHBOARD_BASIC_AUTH_PASSWORD`（48 位随机串），**env 优先级高于 config**，所以真正生效的是它；我把它写进 600 文件，同时把 `config.yaml` 的 `password_hash` 改成同一口令的 scrypt 哈希，这样即使 env 丢失也能用同一个密码登录。

## 二、改了哪两处

### 1. 容器 config.yaml（备份：`/opt/data/config.yaml.bak-20261116-101318`）

```yaml
dashboard:
  basic_auth:
    username: admin
    password_hash: scrypt$...      # 同一口令的哈希，不落明文
    secret: <random 64 hex>        # 让登录态跨 dashboard 重启有效
```

只重启 dashboard（`s6-svc -r /run/service/dashboard`），**没有碰网关**：重启前后 `gateway run --replace` 的 PID 都是 41721。

### 2. 宿主机 nginx（备份：`/home/ag/nginx-backup-20261116-1016.tgz`）

在 `/etc/nginx/conf.d/deploy.conf` 的 80 端口 server 块里加了一个 location：

```nginx
location = /hermes { return 301 /hermes/; }
location /hermes/ {
    proxy_pass http://127.0.0.1:9119/;
    proxy_http_version 1.1;
    proxy_set_header Host $http_host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_set_header X-Forwarded-Prefix /hermes;   # 官方支持的子路径机制
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection $http_connection;
    proxy_read_timeout 3600s;
    proxy_send_timeout 3600s;
    proxy_buffering off;
    client_max_body_size 64m;                       # 图片上传
}
```

`nginx -t` 通过后才 reload。Hermes 自带 `X-Forwarded-Prefix` 处理：index.html 里的 `/assets/...` 会被改写成 `/hermes/assets/...`，登录后 `next` 也是 `/hermes/`。

## 三、验证证据（全部为真实请求）

| 检查 | 结果 |
|---|---|
| 外网 `GET http://120.53.91.20/hermes/` | `302 → /hermes/login?next=%2Fhermes%2F` |
| 登录页 | `200`，10,212 字节，标题 `Sign in`，表单指向 `/hermes/auth/password-login` |
| 用密码登录 | `200 {"ok":true,"next":"/hermes/"}`，下发 3 个 cookie |
| 会话列表接口 | `200`，20 条 |
| 静态资源 | `/hermes/assets/index-*.css` → `200 text/css`，113,977 字节 |
| WebSocket | 取 `/hermes/api/auth/ws-ticket` 后连 `ws://.../hermes/api/ws?ticket=...` → 握手成功并收到 `gateway.ready` 事件 |
| 旧站 `/`、`/vault/`、8081、8082、8083 | 全部 `200`，未被影响 |

## 四、多模态实测结论

### 图片：能传，也能读（主模型可直接看图）

| 证据 | 结果 |
|---|---|
| 前端能力 | `ChatPage` 支持粘贴/拖拽/选择 `image/png,jpeg,gif,webp,bmp`，上限 25 MB |
| 上传接口（走公网 `/hermes/`） | `POST /hermes/api/chat/image-upload` → `200`，落盘 `/opt/data/cache/images/dashboard_*.png` |
| 直连 DeepSeek（512×512 测试图） | `200`，模型回答“一个大的圆形，被分割成垂直彩条…”，即**确实读到了图** |
| Hermes 判定 | `vision native fast path = True`：图片直接以像素块随消息发给 deepseek-flash，不走外部 OCR |
| 注意 | 1×1 的极小 PNG 会被 API 以 `400 unsupported image` 拒绝；正常手机照片没问题 |

**结论：手机网页里传图可用，deepseek-flash 能读。**（原先“传了也读不出”的判断被实测推翻。）

### 语音：网页端没有入口；本地转写可行，但需另起一个服务

| 检查 | 结果 |
|---|---|
| ChatPage 是否有麦克风/录音 | 无（无 `MediaRecorder`/`getUserMedia`，只有图片上传） |
| Hermes 内置 STT | 配置存在（`stt.enabled: true`，`local` 走 faster-whisper），但 `/opt/hermes/.venv` **没有装 faster_whisper**，且该目录 root 只读，不能就地补装 |
| 本机 whisper small | 在 `/opt/data/apps/dycap/models/small`（CTranslate2，483 MB），dycap 的 venv 已装 faster-whisper |
| 实测转写（40 秒中文口播） | 模型加载 1.1 s，转写 35.7 s，**RTF 0.893**（60 秒音频约 54 秒），峰值内存 691 MB，中文识别准确 |

**能不能做成入口：能，但要加一个旁路服务。** 最小形态：一个手机网页（录音按钮 → MediaRecorder 录成 webm）→ 容器内一个本地转写服务（用 dycap 的 venv + whisper small）→ 返回文字 → 贴进 Hermes 聊天框。工作量约 1–2 小时，不碰网关、不改模型。

另一条更省事的路：微信语音本来就会走 Hermes 的中央 STT，只要把 `stt` 配成这条本地命令，微信里发语音就能自动出文字——**但这需要改 config + 重启网关**，本次硬约束不允许，没做。

## 五、回滚

```bash
# 1) 只回滚 dashboard 登录（保留入口）
cd /opt/data && cp config.yaml.bak-20261116-101318 config.yaml
s6-svc -r /run/service/dashboard

# 2) 回滚 nginx（在宿主机，ag 用户）
sudo tar xzf /home/ag/nginx-backup-20261116-1016.tgz -C /etc
sudo nginx -t && sudo systemctl reload nginx

# 3) 彻底关掉入口（连同上面第 2 步一起）
#    确认 http://120.53.91.20/hermes/ 变 404 即可
```

## 六、2026-11-18 03:2x 故障与恢复（已修复）

现象：手机打开 `http://120.53.91.20/hermes/` 返回 **502**；容器内 `127.0.0.1:9119` 连不上。
原因：dashboard 进程在约 01:51 被 SIGTERM 杀掉后没被拉回来，s6 槽位一直 `down … normally up`（不是 nginx 问题）。
处置：宿主机 `docker exec hermes-gateway /command/s6-svc -u /run/service/dashboard`。注意 `s6-svc -r` 对该槽位无效（返回 0 但时间戳不变），且 `s6-svc` 不认识 `-v`。
复验：`s6-svstat` → `up (pid …)`；公网 `/hermes/` → 302 登录页；登录（JSON + `provider: basic`）→ `{"ok":true}`；`/hermes/chat` → 200；`/api/sessions` 返回会话列表；`/vault/` 仍 200。

## 七、风险与后续

1. **明文 HTTP**：口令在公网以明文传输，只靠 48 位随机口令守卫；dashboard 等于容器内的管理面。若要更安全，下一步上 HTTPS（域名 + Cloudflare 隧道）或 Tailscale。
2. 密码存在**容器 env**里（`HERMES_DASHBOARD_BASIC_AUTH_PASSWORD`），容器重建若换了值，以新 env 为准；`config.yaml` 的哈希是同一口令的兜底。
3. 未做：登录限速（nginx `limit_req`）、语音入口、HTTPS。需要就单独开单子。