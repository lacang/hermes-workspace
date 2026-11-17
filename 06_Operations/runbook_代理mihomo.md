---
title: 代理 mihomo · 运维手册
date: 2026-11-15
type: runbook
tags:
- 代理
- mihomo
- 运维
- 网络
audience: 机器
permalink: vault/06-operations/runbook-代理-mihomo
---

# 代理 mihomo · 运维手册

> 用途：让这台服务器能访问被阻断的站点（Google、GitHub 网页等）。
> **不记录订阅地址、不记录节点凭据**——它们只存在本机 600 权限文件里。

## 一、为什么不是 `gg`

用户最初要求「用 gg 导入订阅」，但实测结论：

| 检查 | 结果 |
|---|---|
| `command -v gg` | 未安装 |
| 全盘找 `gg*` / `neworld*` 可执行文件 | 无 |
| 已装代理客户端（v2ray/xray/clash/mihomo/sing-box） | 全无 |

`gg` 是 Neworld 的**图形客户端**（Windows/macOS），Linux 服务器上没有对应 CLI，所以 `gg config -w subscription=...`、`gg curl`、`gg loginbylink` 这些命令无从执行。

**但订阅本身是标准的 Clash/Mihomo 配置**（实测 `Content-Type: application/x-yaml`，549 KB，含 `proxies` / `proxy-groups` / `rules`）。也就是说服务端支持标准客户端——于是改用 **mihomo（Clash.Meta）** 完成同样的目标：导入订阅 → 选节点 → 测出口 IP → 持久化。

## 二、部署位置

| 项 | 值 |
|---|---|
| 目录 | `/opt/data/apps/mihomo` |
| 二进制 | `mihomo`（Mihomo Meta v1.19.34 linux/amd64，25.6 MB） |
| 配置 | `config.yaml`（600，435 KB，订阅原样 + 三处安全收紧） |
| 节点凭据 | 在 `config.yaml` 里（600） |
| API 密钥 | `.api_secret`（600，32 位随机） |
| 订阅地址 | `/opt/data/.gg_sub`（600，**不在工作台仓库内，永不提交**） |
| 端口 | HTTP 7890 · SOCKS 7891 · 控制 API 127.0.0.1:9090 |
| 日志 | `logs/mihomo.log`、`logs/watchdog.log` |

## 三、三处安全收紧（**订阅原样是危险的**）

服务端下发的配置里有三项对公网服务器不安全，我在写入时改掉了：

| 键 | 原值 | 改后 | 为什么 |
|---|---|---|---|
| `allow-lan` | `true` | **`false`** | 原值会把代理开放到所有网卡，等于一个公开代理 |
| `external-controller` | `':9090'` | **`127.0.0.1:9090`** | 原值绑定 0.0.0.0 且**没有 secret**，等于把控制 API 敞开 |
| `secret` | 无 | **随机 32 位** | 控制 API 鉴权 |

另外加了 `geo-auto-update: false`，避免运行时反复去外网拉 GeoIP 库。

> **教训**：机场（订阅服务商）下发的配置是按"桌面客户端"场景做的，默认信任局域网。搬到公网服务器上必须先收紧这三项。

## 四、日常用法

```bash
# HTTP 代理
curl -x http://127.0.0.1:7890 https://api.ipify.org

# SOCKS5
curl --socks5-hostname 127.0.0.1:7891 https://api.ipify.org

# 只给某条命令用（不污染全局环境）
https_proxy=http://127.0.0.1:7890 gh repo list
```

**没有设全局 `http_proxy`**。原因：DeepSeek API 在国内，走代理反而绕远；而且全局变量会影响网关与定时任务。需要时按条命令指定即可。

## 五、节点与策略组

- **节点数 12 个**（全部 trojan），区域含香港 / 日本 / 英国 / 越南 / 马来西亚
- **策略组 17 个**：节点选择、自动选择（url-test）、Netflix、OpenAI+Claude、Gemini+Google、Steam、广告拦截、漏网之鱼……

当前配置：`🔰 节点选择` → `♻️ 自动选择`（url-test 自动挑最快的）。

切换节点（走 API，需要 secret）：

```bash
SEC=$(cat /opt/data/apps/mihomo/.api_secret)
curl -X PUT -H "Authorization: Bearer $SEC" \
     -d '{"name":"节点名"}' \
     "http://127.0.0.1:9090/proxies/🔰%20节点选择"
```

**注意**：节点数一律以 API `/proxies` 为准。从 YAML 里用正则数会数错（实测正则得 9，真实 12）——因为 `proxies` 用 flow 映射写法，键序不固定。

## 六、持久化与自愈

| 机制 | 实现 |
|---|---|
| 进程脱离终端 | `setsid nohup`，PPID=1，退出当前 shell 不影响 |
| 配置持久 | `config.yaml` 落盘，600 权限 |
| 掉线自愈 | Hermes cron `2347eb5defed`，每 10 分钟查 7890，不通就拉起 |
| 订阅更新 | Hermes cron `669ef8cb3148`，每日 04:00 重新拉取 + 安全收紧 + 热重载 |

**自愈实测**：`pkill -x mihomo` → 端口断开 → 跑看门狗 → 8 秒内恢复，出口 IP 不变。

## 七、排障

| 症状 | 查什么 |
|---|---|
| 端口不通 | `tail -20 logs/mihomo.log`；多半是配置被改坏 |
| 配置校验失败 | `./mihomo -t -d . -f config.yaml` |
| 报 `can't download MMDB` | 缺 GeoIP 库。`country.mmdb` / `geoip.metadb` 已放在目录里；再缺就从 jsdelivr 的 `MetaCubeX/meta-rules-dat@release` 取 |
| 订阅刷新失败 | 脚本会**保留旧配置**并报警，不会把好配置覆盖成坏的 |
| 想彻底停 | `pkill -x mihomo`（**必须用 `-x`**，见下）并暂停 cron |

### 一个真实踩到的坑

`pkill -f "mihomo -d /opt/data/apps/mihomo"` 会**把执行这条命令的 shell 自己杀掉**——因为 `-f` 匹配整条命令行，而那条命令行里就含这个字符串。实测导致整个命令被 SIGTERM 中断。

**一律用 `pkill -x mihomo`**（按进程名精确匹配）。

## 八、安全边界

- `allow-lan: false` → **只有本机能用**，其他容器、宿主机都连不上
- 控制 API 只在 127.0.0.1，且有 secret
- 订阅地址与节点凭据**不在任何 Git 仓库里**，不在文档里，不在日志里
- 如果哪天要让宿主机也用，需要改 `allow-lan: true` + 防火墙只放行宿主机网段——这是另一个决定，别顺手改