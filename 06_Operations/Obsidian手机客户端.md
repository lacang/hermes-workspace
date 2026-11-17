---
audience: 机器
permalink: vault/06-operations/obsidian-手机客户端
---

# Obsidian 手机客户端（iPhone 可编辑）— 2026-11-16 落地

> **一句话**：宿主机上跑了一个只监听本机的 WebDAV，nginx 在 80 端口的 `/dav/` 上把它挂出来；手机装官方 Obsidian + Remotely Save 插件，填地址和口令即可**双向读写同一个 Vault**（不是只读镜像）。
> 地址：`http://120.53.91.20/dav/` 　用户名：`obsidian` 　口令：见本文第 5 节（不在报告里、也不写在这里）

---

## 1. 三条路对比（都实测过，不是纸上推演）

| 方案 | 结果 | 实测依据 |
|---|---|---|
| **A. 自建 WebDAV + Remotely Save（采用）** | ✅ 服务端全通 | 见第 4 节验证记录：PROPFIND 207 / PUT 201 / GET 200 / MOVE 201 / DELETE 204 / 无口令 401 |
| B. Obsidian Git 插件 + 私有仓库 | ⚠️ 备选，可用但有硬伤 | token 权限实测可克隆可推送；但**容器直连 github.com 克隆 30 秒超时**，走代理才成功 —— 手机没有代理，国内移动网络直连 GitHub 大概率失败 |
| C. 官方 Obsidian Sync | 💰 最省事，要花钱 | Sync Standard **$4/月（按年付 $48）** 或 $5/月（月付），1 个库 / 1GB / 单文件 5MB；Sync Plus $8（年付）或 $10（月付） |

选 A 的理由：数据不出门、不依赖 GitHub 连通性、没有第三方终止 TLS、手机改完 2 秒内 Hermes 就能看到（B 要绕一圈 GitHub，还要处理 pull 冲突）。

### 已知的唯一风险点
iPhone 版 Obsidian（1.5.x 之后）对**明文 http** 有过限制，Remotely Save 早期会直接报 `your webdav address could only be https`。该插件 0.4.x 之后已去掉自身检查（作者 2024-05 实测 iOS 内网 http 可用）。本机**没有 443 可用**（云安全组只放 80 与 8081–8083，实测 443/8443/8000/3000 全部丢包），所以只能走 http。
→ 若手机上真被拦，直接转 B（第 7 节写了完整步骤），或等以后放行 443 后一行配置上 TLS。

---

## 2. 现在是什么（拓扑）

```
iPhone Obsidian + Remotely Save
        │  http://120.53.91.20/dav/   (Basic Auth)
        ▼
宿主机 nginx :80  location /dav/   ──►  127.0.0.1:8094  (rclone serve webdav)
                                              │  以宿主用户 hermes(999:987) 运行
                                              ▼
                              /opt/hermes-agent/data/workspace
                                  ＝ 容器内 /opt/data/workspace（同一个 bind mount）
```

- 服务：`rclone-webdav.service`（systemd，已 `enable`，开机自启）
- 监听：**仅 127.0.0.1:8094**，公网无法直连，必须经 nginx
- 数据目录：真实 Vault 本身，**没有第二份副本**，所以不存在"同步延迟"和"对不上"的问题
- 排除：`.git/**`、`.DS_Store`（手机永远看不到 git 内部，重命名/删除不会伤到仓库）
- 目录缓存：`--dir-cache-time 2s`（Hermes 新写的文件 ≤2 秒出现在手机端列表里）
- 属主：rclone 以 `hermes` 用户运行，手机写的文件属主就是 `999:987`，容器里可以直接编辑／git 提交，不会出现"root 写的文件 hermes 改不了"

---

## 3. 手机上一步步怎么配（iPhone 官方客户端）

> 手上没有 iPhone，无法出真机截图；下面按 Obsidian iOS 的实际界面路径写，每一步都能对上字。

1. **App Store 装 Obsidian**（官方，免费）。
2. 打开 → `Create new vault`（新建仓库）→ 名字随便，例如 `Hermes工作台` → 位置选 **On My iPhone**（别选 iCloud，否会变成 iCloud 与 WebDAV 两套同步互相打架）。
3. 右下角齿轮 **Settings** → **Community plugins** → `Turn on community plugins`（关掉安全模式）。
4. **Browse** → 搜 `Remotely Save`（作者 fyears）→ **Install** → **Enable**。
5. **Settings → Remotely Save**，按下表填：

   | 字段 | 填什么 |
   |---|---|
   | Choose Remote Service | `Webdav` |
   | Server Address | `http://120.53.91.20/dav/` |
   | Username | `obsidian` |
   | Password | 第 5 节那道命令读出来的 24 位串（**末尾不要带换行/空格**） |
   | Auth Type | `basic` |
   | Depth Header | `1` |

6. 点 **Check Connectivity**，出现 `Successfully connected` 即通（失败码对照见第 6 节）。
7. 返回笔记列表 → 命令面板（左下角 `⌘` 图标或下拉）→ **Remotely Save: Start sync**。首次会拉下 105 篇 Markdown + `.obsidian` 配置，约 1–3 秒（实测整库 711KB、1.5 秒）。
8. 想自动：Settings → Remotely Save → `Auto sync` 打开，间隔建议 `5 min`（太频繁没必要，Hermes 侧改动是分钟级的）。

日常：改完等自动同步，或手动 `Start sync` 一次。

---

## 4. 验证记录（2026-11-16 14:27–14:36，全部是真实 curl 输出）

| 检查项 | 结果 |
|---|---|
| 无口令 PROPFIND `/dav/` | `401` |
| 错口令 PROPFIND `/dav/` | `401` |
| 正确口令 PROPFIND `Depth: 1` | `207`（16 条 response） |
| PUT 新文件 | `201` |
| GET 回读 | `200`，内容一致 |
| MOVE（改名，Remotely Save 用它） | `201` |
| DELETE | `204` |
| 中文文件名 PUT/GET/DELETE | `201` / 内容一致 / `204` |
| 文件 PROPFIND 属性 | 有 `getcontentlength` / `getlastmodified` / `getetag`（Remotely Save 必需） |
| 目录 PROPFIND | `resourcetype` 正确返回 `<D:collection/>` |
| 手机侧写入后容器可见 | `00_Inbox` 新文件立即可读，属主 `999:987` |
| 容器侧写入后手机可见 | ≤1–2 秒（`--dir-cache-time 2s`） |
| Hermes 写的新文件出现在手机列表 | t=1s 命中 |
| 1MB 上行/下行 | 67 MB/s ／ 88 MB/s（走内网，不是瓶颈） |
| 现有站点回归 | `/` 200、`/vault/` 200、`/hermes/` 302、`/ci/` 200、`/media/` 401、`/up/` 401、`:8081` 200、`:8082` 200、`:8083` 200 —— **全部照旧** |
| 15 分钟加密页同步脚本 | 重跑 `vault_sync.sh` 退出码 0 |

---

## 5. 口令在哪（不写在这份文件里）

- 容器内：`/opt/data/.webdav_pass`（权限 600，24 位随机串）
- 宿主机：`/etc/rclone-webdav.env`（`root:root 600`，rclone 从 systemd `EnvironmentFile` 读）
- 查看口令：
  ```bash
  ssh ag@120.53.91.20   # 或在本机
  cat /opt/data/.webdav_pass
  ```

**换口令**：改 `/opt/data/.webdav_pass` → 把新值同步到宿主机 `/etc/rclone-webdav.env` 的 `RCLONE_PASS=` → `sudo systemctl restart rclone-webdav` → 手机上 Remotely Save 改密码重连。

---

## 6. 出了状况怎么查

| 手机现象 | 原因/处理 |
|---|---|
| `Connection failed` / 401 | 口令末尾多了空格；或 `/etc/rclone-webdav.env` 里 `RCLONE_PASS` 与 `.webdav_pass` 不一致 |
| `404` | 地址少了结尾斜杠 —— 必须是 `http://120.53.91.20/dav/` |
| 提示 `could only be https` | iOS 端 http 被拦，按第 7 节转 B |
| 同步很慢 | 首次拉全库；之后只传改动。可在手机看 Remotely Save 的 sync plan |
| 两侧同时改同一篇 | Remotely Save 生成 `xxx.conflict.md`，两份都保留，手动合并后删冲突文件 |
| 服务端排查 | `sudo systemctl status rclone-webdav`；`sudo journalctl -u rclone-webdav -n 50`；`sudo tail -f /var/log/nginx/vault-dav.access.log` |

---

## 7. 备选方案 B：Obsidian Git（真被 http 卡住时用）

实测：用现有 token **可以克隆也可以推送**（已用临时分支验证后删除）。

1. 手机上：Obsidian → Settings → Community plugins → 装 `Obsidian Git`。
2. 需要一枚 **fine-grained PAT**：github.com → Settings → Developer settings → Fine-grained tokens → 只勾 `lacang/hermes-workspace`，权限 `Contents: Read and write`。
3. Obsidian Git 设置里 `Authentication` 填 token，`Clone an existing remote repo` → `https://github.com/lacang/hermes-workspace.git`。
4. 缺点：token 存在手机上；国内直连 GitHub 不稳（容器实测裸连 30 秒超时，走代理才通）；手机改完要等 Hermes 侧 `git pull` 才进库，多一道冲突面。

**方案 C（Obsidian Sync）价格**：Standard $4/月（年付，$48/年）或 $5/月；Plus $8/月（年付）或 $10/月。付款要主人自己开通，本文不代买。

---

## 8. 隐私边界（必须知道）

- WebDAV 直接读真实目录，**包括 gitignore 掉的 `02_Knowledge/Personal/私密-*.md`**（健康、心理咨询那些）。手机端会看到它们；它们仍然不进 GitHub（`.gitignore` 未变）。
- 链路是**明文 http + Basic Auth**（口令 base64）。服务器只开放 `/dav/` 且 rclone 仅监听 127.0.0.1，但链路上可被同网段/运营商看到口令。口令 24 位随机，爆破不现实；如果将来安全组放行 443，加 `listen 443 ssl` + 证书即可，nginx 侧只多两行。
- 手机端 Remotely Save 的配置（含口令）会写进 `.obsidian/plugins/remotely-save/`，已加进 `.gitignore`，**不会进仓库**。

---

## 9. 回滚（三步，都是一条命令）

```bash
# 1) 关服务（立刻停掉公网入口的上游）
sudo systemctl disable --now rclone-webdav

# 2) 还原 nginx（备份是本次改动前自动打的）
sudo cp /etc/nginx/conf.d/deploy.conf.bak-dav-20261116-142744 /etc/nginx/conf.d/deploy.conf
sudo nginx -t && sudo systemctl reload nginx

# 3) 清残留
sudo rm -f /etc/systemd/system/rclone-webdav.service /etc/rclone-webdav.env
sudo systemctl daemon-reload
rm -f /opt/data/.webdav_pass
```

- 只停不删：`sudo systemctl stop rclone-webdav`（nginx 的 `/dav/` 会返回 502，其他站点不受影响）。
- **Vault 数据不会被回滚**：WebDAV 是直接读写真实目录，没有独立副本要清理；手机删掉的文件在 git 里还能找回（每日 03:30 自动提交推送，或手动 `cd /opt/data/workspace && git add -A && git commit -m "手机端改动"`）。
- nginx 改动范围：只在 `:80` 那个 server 块里**新增**一个 `location /dav/`，原有 `/`、`/vault/`、`/hermes/`、`/ci/`、`/media/`、`/up/`、`/out/` 一行未动。

---

## 10. 运维速查

```bash
sudo systemctl status|restart|stop rclone-webdav      # 服务
sudo journalctl -u rclone-webdav -f                   # 实时日志
sudo ss -lntp | grep 8094                             # 确认只听 127.0.0.1
bash /opt/data/scripts/webdav_smoke.sh                # 一键冒烟（含四个现有站点回归）
```

单元文件 `/etc/systemd/system/rclone-webdav.service`，关键行：

```
User=hermes
EnvironmentFile=/etc/rclone-webdav.env
ExecStart=/usr/bin/rclone serve webdav /opt/hermes-agent/data/workspace \
  --addr 127.0.0.1:8094 --baseurl /dav \
  --user ${RCLONE_USER} --pass ${RCLONE_PASS} \
  --exclude ".git/**" --dir-cache-time 2s --umask 002
```

*本文件不含口令；口令位置见第 5 节。*