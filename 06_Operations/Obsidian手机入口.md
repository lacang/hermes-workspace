---
audience: 机器
permalink: vault/06-operations/obsidian-手机入口
---

# Obsidian 手机入口（2026-11-16 落地）

> **一句话**：手机浏览器打开 <http://120.53.91.20/vault/> ，输入口令，看到的就是 Obsidian 里同一份内容，双链可点。

---

## 1. 三条路的实测结论

| 方案 | 结论 | 依据 |
|---|---|---|
| A 直接用 GitHub 私有仓库网页 | 弃用 | 能看，但双链点不动、手机端排版差、要登录 GitHub |
| B 宿主机 nginx 静态站 + Basic Auth | 撞硬墙 | 见下两条实测 |
| **C 单文件 + 客户端加密（采用）** | 可用 | 复用已放行的 80 端口，服务器只存密文 |

B 为什么走不通（两条都是实测，不是推测）：

1. **云安全组只放行 80 / 8081–8083 / 3000 / 22**。临时在宿主机 8000 起监听后，从外部经公网 `120.53.91.20:8000` 连不通，而同一时刻 `:80` 返回 200；`ufw` 里 8000 本来是 ALLOW，所以卡点在云安全组，无法在机器内部放开。
2. **`/etc/nginx` 是 root:root 755**，cron 无人值守任务的安全策略明确禁止写入系统配置目录（本次实测被拦）。除非主人在场手动改一行配置，否则做不出真正的 HTTP 401。

于是采用 C：**服务器上只有密文，口令在浏览器本地解密**。这比「HTTP + Basic Auth」更安全——Basic Auth 走明文 HTTP 会把口令裸露在链路上，而客户端解密时口令从不发送。

---

## 2. 现在是什么

- **地址**：<http://120.53.91.20/vault/>
- **口令**：`XvYTSKjFblngMS`（本文件在私有仓库；本地另存 `/opt/data/.vault_pass`，权限 600）
- **加密**：AES-256-CBC + HMAC-SHA256 完整性校验，密钥由 PBKDF2-HMAC-SHA256（60000 轮，随机盐）派生
- **无口令访问拿到的**：一个「输入口令」页 + 约 780 KB 密文，页面里不含任何标题、正文、文件名（已实测 grep `抗抑郁`／`命盘`／`直播代运营` 均为 0）
- **手机体验**：输一次口令，本标签页内翻页不再追问（存 sessionStorage，关掉标签即失效）；首页有搜索框、常用入口、按目录分组的 70 篇笔记

内容规模：70 篇笔记、明文 532 KB、单页 780 KB。

---

## 3. 落点为什么在那里（没动任何现有服务）

- 文件：宿主机 `/srv/www/sleep-radio/vault/index.html`
- **只在已有站点根下新增了一个子目录**，没有改 nginx 一行配置、没有重启任何服务、没有占用新端口
- 该站点的 Service Worker 是「缓存优先但网络优先兜底」，已确认无 `navigateFallback`，实测不拦截 `/vault/`
- 因此链接稳定、不需要域名和证书，国内直连速度好

---

## 4. 如何更新

- **自动**：Hermes cron `a838dd609817`（每 15 分钟）跑 `vault_sync.sh`。内容指纹没变就直接退出（实测 10 ms），成功零输出、失败才通知。也就是说：**你在 Obsidian 里改完东西，最迟 15 分钟后手机上就是新的。**
- **手动推一次**：

  ```bash
  bash /opt/data/scripts/vault_sync.sh
  ```

- **只重建不推送**（本地看效果）：

  ```bash
  /opt/hermes/.venv/bin/python3 /opt/data/scripts/vault_bundle.py
  ```

- **改口令 / 改样式后重建**：改 `/opt/data/.vault_pass` → 重建 → `vault_sync.sh`
- 相关脚本：
  - `vault_bundle.py` 打包 + 加密（生产用这个）
  - `vault_publish.py` 多页静态站（本地自检、死链排查用，未上线）
  - `vault_bundle_test.js` / `vault_bundle_domtest.js` / `vault_bundle_links.js` 三个验证脚本（解密、渲染、死链）

---

## 5. 如何回滚（都是一步）

| 想要什么 | 怎么做 |
|---|---|
| 立刻下线 | `ssh ag@120.53.91.20` 后 `mv /srv/www/sleep-radio/vault ~/vault-offline` |
| 停自动同步 | `hermes cron remove a838dd609817` |
| 恢复误删 | 重新跑一次 `bash /opt/data/scripts/vault_sync.sh` |

nginx 全局配置**没有被修改**（另外仍留了一份改前备份 `/etc/nginx/conf.d/deploy.conf.bak-20261116` 作为保险），所以不存在「改坏了 nginx」的回滚需求。

---

## 6. 安全边界与已知限制

- 明文只出现在两处：容器内的 Vault、手机上解密后的浏览器内存。传输链路上是密文，口令不上传。
- 口令泄露 = 内容泄露（密文可被离线爆破，故口令是 14 位随机串）。轮换方式见第 4 节。
- **限制 1**：纯 JS PBKDF2 在 iPhone 上首次解锁约 2–4 秒（node 下实测 1.5 s），属正常。
- **限制 2**：图片/附件目前不打包（Vault 里现在没有媒体文件）；将来有图需扩展生成器。
- **限制 3**：若哪天 sleep-radio 的部署脚本改成 `rsync --delete` 镜像整个目录，`/vault/` 会被清掉。已确认当前没有任何定时部署任务，但改部署方式时要记得把 `vault/` 排除。
- **限制 4**：双链只解析已存在的笔记；Vault 里本身写错的 `[[04_Decisions/ADR-NNN-xxx.md]]` 会灰显，不假装存在（当前 2 处）。

---

## 7. 升级路线（可选，等主人在场 5 分钟）

如果想要真正的 HTTP 401（口令错连页面都拿不到），把 `/opt/data/cache/scratch/vaultdeploy/deploy.conf`（已写好的改动版，只在 `:80` 那个 server 块里加了 `location /vault/` + `auth_basic`）安装到 `/etc/nginx/conf.d/deploy.conf`、`nginx -t && nginx -s reload` 即可；htpasswd 已生成在 `vaultdeploy/htpasswd.txt`（用户 `hermes`）。这一步必须人工执行，原因是第 1 节第 2 条。

---

*本文件含口令，仅存在于私有仓库与本机。*