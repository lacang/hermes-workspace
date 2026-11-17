---
audience: 机器
permalink: vault/06-operations/worldmonitor-修复记录
---

# WorldMonitor 数据层修复记录（2026-11-16）

> 结论先说：数据层已从「几乎全死」恢复到「单次抓取成功率约 94%」。根因是两个，不是一个——
> **① 出口被墙且应用没有代理配置**；**② redis-rest 的 EVAL 精确白名单缺 2 条脚本**。
> 另有一个隐蔽的网络前置障碍：宿主机 INPUT 默认 DROP，容器访问宿主机端口会被丢包。

---

## 一、根因（实测证据，不是推测）

### 1) 海外 feed 直连被墙（主因）

| 位置 | 命令 | 结果 |
|---|---|---|
| 容器内 | `docker exec worldmonitor wget https://feeds.bbci.co.uk/...` | `SSL_connect` 失败 / `Connection reset by peer` |
| 宿主机 | `curl https://feeds.bbci.co.uk/...` | `000`，0.17s 立即被重置 |
| 走代理 | `curl -x http://<proxy> https://feeds.bbci.co.uk/...` | `200`，0.5–1.4s |

同时确认应用侧**没有任何代理支持**：`grep -rE "ProxyAgent|HTTP_PROXY|NODE_USE_ENV_PROXY" /app` 无命中，
容器 env 里也没有 `HTTP(S)_PROXY`。所以不是「配了但没生效」，而是根本没配。

修复前 60 分钟日志统计：`source=both-failed` **2282 次**，`completed` **0 次**，其它来源 **0 次**。

### 2) Redis 写入被白名单拦掉（EVAL）

`worldmonitor-redis-rest` 对 `EVAL` 做**精确脚本文本**白名单（不是放开命令类）。
日志持续刷：

```
Command not allowed: EVAL (script not in the pinned allowlist)
Request failed (HTTP 500): Command not allowed: EVAL (...)
```

用临时诊断日志定位到拒绝的脚本 sha256 前 16 位 `12ae183ed762c3e6`，正文以
`"\nlocal now = tonumber(ARGV[1])\nlocal gap = tonumber(ARGV[2])..."` 开头，
在容器里 grep 到来源是 **ais-relay** 的 `/app/shared/chokepoint-transit-store.js`
（`MERGE_TRANSIT_GATES`）与 `chokepoint-transit-window.js`（`MERGE_TRANSIT_WINDOW`）。
这两个脚本文本不在 pinned allowlist 里 → 被 500/403 拒。

Redis 本身是健康的：`redis-cli --latency` **0.32ms**，`rejected_connections:0`，
内存 124.95M / maxmemory 256M（`allkeys-lru`），密码一致（用 `.env` 的 `REDIS_PASSWORD` 可认证）。
`[redis] xxx failed: aborted by signal` **不是 Redis 故障**，是摘要 10s 截止时调用方主动 abort 信号，
它会随着抓取变快而减少。

### 3) 隐蔽前置障碍：容器 → 宿主机端口被防火墙丢包

宿主机 `iptables -S INPUT` 是 `-P INPUT DROP` + ufw + 腾讯云 `YJ-FIREWALL-INPUT`。
代理在宿主机上监听后，容器 `net.connect(7893, "172.18.0.1")` **超时**（连 SYN 都进不来）。
放行 `172.18.0.0/16 → tcp/7893` 后立刻通（`TCP_OK`）。

---

## 二、改了什么

### A. 宿主机装一份 mihomo（与容器内同源配置，独立实例）

- 目录 `/opt/mihomo`（`config.yaml` 权限 `600`，节点/订阅信息只存这里，不进仓库、不进日志）。
- 二进制与配置从 `apps/mihomo` 复制；只改监听相关键：
  - `port: 7893`、`socks-port: 7894`（避开容器内的 7890/7891）
  - `allow-lan: true` + `bind-address: 172.18.0.1`（**只**绑 docker 网关，不暴露公网 eth0）
  - `lan-allowed-ips: 172.18.0.0/16, 127.0.0.1/32`
  - `external-controller: 127.0.0.1:9093`、`profile.store-selected: true`
- systemd 单元 `/etc/systemd/system/mihomo-host.service`（开机自启、Restart=always）。
- 节点组初始选到一条死节点（`Z 越南A01`，TCP 超时），通过 9093 API 切到可用节点后正常；
  已验证重启后选择保持可用（`bbci 200`）。

### B. 放行容器 → 宿主机代理端口

`/etc/systemd/system/wm-proxy-fw.service`（oneshot，开机执行）：

```
iptables -C INPUT -s 172.18.0.0/16 -p tcp --dport 7893 -j ACCEPT || iptables -I INPUT 1 -s 172.18.0.0/16 -p tcp --dport 7893 -j ACCEPT
```

### C. 给 worldmonitor 容器加代理出口

备份：`/opt/worldmonitor/backup-pre-proxy-20261116-152001/`（含改动前的 `docker-compose.yml` 与 `docker-compose.override.yml`）。

在 `docker-compose.override.yml` 的 `services.worldmonitor` 下新增：

```yaml
    environment:
      HTTP_PROXY: "http://172.18.0.1:7893"
      HTTPS_PROXY: "http://172.18.0.1:7893"
      http_proxy: "http://172.18.0.1:7893"
      https_proxy: "http://172.18.0.1:7893"
      NODE_USE_ENV_PROXY: "1"     # Node 24 需要这个开关，fetch 才读 env 代理
      NO_PROXY: "localhost,127.0.0.1,::1,redis,redis-rest,ais-relay,172.18.0.0/16"
      no_proxy: "localhost,127.0.0.1,::1,redis,redis-rest,ais-relay,172.18.0.0/16"
```

`docker compose config` 校验合并结果无误后 `docker compose up -d worldmonitor`。
容器内验证：`fetch("https://feeds.bbci.co.uk/...")` → **200**。

### D. 补 Redis EVAL 白名单（精确脚本文本，不放开 EVAL）

在 `/opt/worldmonitor/redis-rest/eval-allowlist-additions.mjs` 追加 2 条（base64 存储，byte-identical 校验）：

| 脚本 | sha256(前16) | 来源 |
|---|---|---|
| `MERGE_TRANSIT_GATES` | `12ae183ed762c3e6` | ais-relay 咽喉点过境闸门合并 |
| `MERGE_TRANSIT_WINDOW` | `39d01296bf813a69` | ais-relay 咽喉点过境窗口合并 |

文件重建后 `node --check` 通过、`WM_PIN_ADDITIONS` 长度 23、容器内 sha 命中校验通过，然后重启 redis-rest。
同时在 `redis-rest-proxy.mjs` 的拒绝分支加了一行**纯诊断日志**（`EVAL_REJECT sha=... head=...`），
便于下次再出现脚本漂移时直接定位；原文件备份为 `redis-rest-proxy.mjs.bak-diag`。

**未改动**：`docker-compose.yml` 本体、`ais-relay` 容器、hermes 容器与 `config.yaml`、微信网关、其它应用容器。

### E. 修掉代理带来的副作用：容器 healthcheck 假死

加了 `http_proxy` 后容器状态变成 `unhealthy`（`FailingStreak=15`），原因不是服务挂了，而是镜像自带 healthcheck 用
busybox `wget` 打 `http://127.0.0.1:8080/api/sidecar-health`，busybox wget **不吃 `no_proxy`**，
把回环请求也塞给代理 → 代理拒绝回环 → 探活永远失败。实测：带 env `rc=1`，`env -u ...` 后 `rc=0`。

在 override 里覆盖 healthcheck（仅去掉代理变量，探活目标和语义不变）：

```yaml
    healthcheck:
      test: ["CMD-SHELL", "env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY wget -qO- http://127.0.0.1:8080/api/sidecar-health >/dev/null 2>&1 || exit 1"]
```

改后 `Up (healthy)`。

---

## 三、修前 / 修后数字

| 指标 | 修前 | 修后 |
|---|---|---|
| `source=both-failed` | 2282 次 / 60 min | 129 次 / 2.5 min（≈0.86/秒 → 见下） |
| `completed`（feed 抓取成功） | **0** | **2060** / 2.5 min |
| 单次抓取成功率 | ~0% | **≈94%**（2060 / (2060+129)） |
| `EVAL_REJECT`（白名单拒绝） | 每分钟数条，持续 | **0** |
| Redis DBSIZE | 22964（几乎不涨） | **23730**（写入恢复增长） |
| Redis 延迟 | — | 0.32 ms，`rejected_connections:0` |
| 页面 `http://120.53.91.20/worldmonitor/` | 200（空壳） | 200（有数据） |
| `freshness floor dropped` | 65 条/次 | 39–102 条/次（存量旧数据在被换掉） |

**复测（最终态，容器 healthy 后 2.5 分钟窗口 15:30:02–15:32:32）**：
`completed=1682`、`both-failed=114`、`digests=6`、`EVAL_REJECT=0` → 成功率 **93.6%**。

**数据真的变新的证据**（不是「接口 200」就算完）：直接读 Redis 里 `rss:feed:v11:*` 的 `fetchedAt`：

```
13s ago  https://en.mehrnews.com/rss
17s ago  https://news.google.com/rss/search?q=site:pajhwok.com ...
57s ago  https://news.google.com/rss/search?q=site:haaretz.com ...
60s ago  https://www.cbsnews.com/latest/rss/main
```

BBC、Google News、CBS 都在分钟级被重新抓取并落 Redis，`DBSIZE` 从 22964 涨到 23730。

**10 分钟观察（每分钟采样，`both-failed`/2min 与 `digest` 数）**：

```
15:25 36/2   15:26 99/5   15:27 94/5   15:28 85/5
15:30 29/2   15:31 90/5   15:32 94/5
```

`both-failed` 绝对值随摘要请求量波动（每个 digest 覆盖 310 个 feed），稳定在「每 digest 约 18 条失败 / 约 280 条成功」，
即 93–94% 成功率，且 `EVAL_REJECT` 全程为 0。

> 注：`both-failed` 是**逐 feed 日志**，次数随摘要请求量波动（每个 digest 覆盖 310 个 feed），
> 所以用「completed / (completed+both-failed)」这个比值看更准。

---

## 四、还有哪些源抓不到（未解决，按影响排序）

1. **news.google.com 批量查询（残余失败的大头，约 30 次/2.5 min）**
   单条 URL 实测走代理是 **200**，失败来自容量：一个 digest 有 310 个 feed、截止 10s、
   全部挤在一个代理节点上 → 大量 `aborted-by-deadline` / `not-started`（最近 10 分钟 286 次）。
   这不是「被墙」，是吞吐不够。
2. **ais-relay 自己的抓取链路没走代理**（本次刻意没动它）：日志里 `[Relay] RSS blocked:
   breakingdefense.com resolves to a private/reserved address`、`[Market] Yahoo HTTP 429`、
   `[Relay] RSS timeout ... whitehouse.gov`。给 ais-relay 加同样的 `HTTP(S)_PROXY` + `NODE_USE_ENV_PROXY=1`
   即可，属于一行改动、可单独做。
3. **少数小站仍取不到**：`www.studiotamani.org`、`www.thestar.com`、`www.cisa.gov`、`www.war.gov`、
   `www.atlanticcouncil.org`、`www.ft.com`（ft 走代理也 `fetch failed`，疑似节点 IP 被拦）。
   占比很小，属于上游反爬/站点自身问题。

---

## 五、回滚方法（每步独立）

```bash
# 1) 只回滚容器代理（最快，界面立刻回到修前状态）
cd /opt/worldmonitor
cp backup-pre-proxy-20261116-152001/docker-compose.override.yml docker-compose.override.yml
docker compose up -d worldmonitor

# 2) 回滚 Redis 白名单
cp /opt/worldmonitor/redis-rest/redis-rest-proxy.mjs.bak-diag /opt/worldmonitor/redis-rest/redis-rest-proxy.mjs
#   eval-allowlist-additions.mjs 里删掉以 WM_PIN_MERGE_TRANSIT_ 开头的 2 条 const 及数组中对应 2 行
docker restart worldmonitor-redis-rest

# 3) 关掉宿主机代理与放行规则（彻底回滚）
systemctl disable --now wm-proxy-fw.service
iptables -D INPUT -s 172.18.0.0/16 -p tcp --dport 7893 -j ACCEPT
systemctl disable --now mihomo-host.service
```

回滚后 `rm -rf /opt/mihomo` 即可清掉代理配置（含节点信息，权限 600，不在 git 里）。

---

## 六、附：本次新增的可复用脚本

- `/opt/data/scripts/hx.sh`：在宿主机执行命令（`hx "cmd"`、`hx -s` 走 sudo）。
- `/opt/data/scripts/hxt.sh`：把本地脚本文件以 root 在宿主机执行（stdin 管道，避免引号地狱）。
- `/opt/data/cache/scratch/wm_sel.py`：通过 mihomo API 切换节点组。

---

## 七、时间预算调整（2026-11-16 15:30–16:40）

### 7.1 那个 10.7 秒是怎么来的

`/app/api/news/v1/[rpc].js`（容器内，镜像自带，非宿主目录）里：

```js
var VERCEL_INITIAL_RESPONSE_LIMIT_MS = 25e3;   // 假设的响应上限
var POST_FETCH_HEADROOM_MS = 15e3;             // 留给「抓完之后」的处理
var OVERALL_DEADLINE_MS = 25e3 - 15e3;         // = 10 秒，就是日志里那个
var BATCH_CONCURRENCY = 20;                    // 同时 20 个 feed
```

抓取截止 10s 一到就 `abort()`，没轮到的源记 `not-started`，正在飞的记 `aborted-by-deadline`。

### 7.2 改了什么（4 处，全部在挂载副本里，镜像本体未动）

新建 `/opt/worldmonitor/patch/news-rpc.js`（从容器 `docker cp` 出来改，`node --check` 通过），
用 `docker-compose.override.yml` 只读挂回 `/app/api/news/v1/[rpc].js`：

| 改动 | 原值 | 现值 | 作用 |
|---|---|---|---|
| 抓取截止 | 10 s | **22 s** | 每轮多 12 秒预算 |
| 响应上限 / 尾部处理预留 | 25 s / 15 s | 45 s / 23 s | 让 publish 在截止后仍来得及落库 |
| 3 个坏源 | 每轮都抓 | 拉黑 | studiotamani / thenarwhal / dfrlab，源数 310→307 |
| 轮转 | 无（每轮都从表头开始） | 交替半区 | Redis 键 `news:digest-rotate:v1:full` 计数，偶数轮把后半区提到最前 |

并发仍保持 20：实测单节点代理吞吐约 3–5 feed/s，加并发只会把 8s 的 per-feed 超时打满
（曾试 40→`relay-failure` 从 8–17 涨到 23–33，故回退）。

### 7.3 为什么不是 30 秒

`POST_FETCH_HEADROOM_MS` 是硬约束：抓取一结束，stories/importance/publish 还要跑 6–8 秒。
- 30s 截止 + 45s 上限时，`publish skipped (over deadline budget)`（elapsed 27.9–39.8s > cutoff 37s），随后 `build-error`、`digest-serving outcome=stale`，页面拿不到新数据；
- 22s 截止 + 45s 上限时，`publish cutoff`=37s，实测 16.4s 就自然跑完（`deadline_aborted=false`），正常发布。

另有一条外部约束：**ais-relay 的 warm 客户端 35s 就超时**（`news-digest-warm.cjs` 里 `DIGEST_WARM_REQUEST_TIMEOUT_MS=35_000`，本次未动该容器），
所以单次响应必须留在 35s 内，30s 截止会顶到这条线。

### 7.4 调整前后数字

同一台机器、同一批源（307 个）、20 并发：

| 指标 | 调整前（10.7s） | 调整后（22s） |
|---|---|---|
| completed（单轮） | 176（用户实测）/ 134–199（本次复测） | **164–268**，稳态 **248–266** |
| not-started | 86 | 冷缓存轮 60–205，**稳态 0** |
| aborted-by-deadline | 18 | 8–18（冷）/ **0**（稳态） |
| 单轮耗时 | 恒 10.0–10.7s（被截断） | 0.2–22.4s，跑完就不截断 |
| 源总数 | 310 | **307**（3 个坏源已停用） |
| zh digest（页面用的那份） | 259/310 feed、333 条 | **268/307 feed、333 条**，最新条目标题 12 分钟前 |
| 内存 | 0.55G | **0.31G 峰值**（容器 ~300MB，远低于 2G） |
| CPU | 7% | **1–15%**（抓取峰值 15.5%） |

近 16 分钟 29 轮里，13 轮 `not-started=0`、completed 248–266（整个目录都轮到了），
其余是冷缓存轮（缓存被清后的头几轮），仍会撞 22s 上限。

### 7.5 还差什么（按影响排序）

1. **真正瓶颈是代理吞吐，不是时间预算。** 24 个 feed 并发走宿主机 mihomo，wall 8.2 秒（≈3 feed/s），
   单条 4–8s。310 个源在 22s 里物理上最多扫 ~100–250 个。要彻底解决要么多节点负载均衡
   （已试：单节点 4–8s → 负载均衡 1–3.6s，但有 25% 请求被分到故障节点超时，已回退到「自动选择」），
   要么把 digest 拆成多轮（现在靠 feed 缓存 1h + 轮转来摊）。
2. **redis-rest 的 EVAL 白名单又缺 4 条脚本**（`71e55de6fd6ff73e`、`efc4b8420dcbab24`、
   `8d7b2ab72d8667f7`、`029c88de268e1972`），每分钟 9–12 次 `EVAL_REJECT`，
   其中 `029c88d…` 对应 `FORECAST_EVIDENCE_KEEP_LINK_SCRIPT`。表现为偶发
   `digest-serving … redis-unreadable` 与 `503 rate-limit`（warm 日志里的 `full:xx:http-503`）。
   本次未动（避免再改 redis-rest），是下一个该修的。
3. 冷缓存（Redis 被清 / 大面积过期）后的头几轮仍会截断，靠轮转 + 缓存 1h 自然恢复，
   约 2–3 个周期（每周期 17 分钟）回到稳态。

### 7.6 回滚（本次改动独立，一条命令）

```bash
cd /opt/worldmonitor
# 回到官方 10s 截止
cp backup-pre-deadline-20261116-153506/news-rpc.js.orig patch/news-rpc.js
docker compose restart worldmonitor
# 或者彻底去掉挂载：删掉 docker-compose.override.yml 里 ./patch/news-rpc.js 那行，再 up -d
```

备份目录：`/opt/worldmonitor/backup-pre-deadline-20261116-153506/`
（`news-rpc.js.orig` 原始、`.pass1` 30s 版、`.pass2` 加轮转版、`docker-compose.override.yml.orig`）。

mihomo 侧：`/opt/mihomo/config.yaml.bak-lb-2026*`（负载均衡组是实验性改动，节点选择已切回「♻️ 自动选择」，
组本身留着不影响流量，删掉那 6 行即可）。