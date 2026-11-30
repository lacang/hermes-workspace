---
permalink: vault/08-system/工程交接/04-codex-中转工作说明
title: Codex 中转工作说明
type: note
---

# Codex 中转工作说明

## 为什么用中转

你无法从沙箱直连服务器：SSH 22 和 443 端口都已从外部实测可登录，但你发起的连接对 `120.53.91.20` 一律返回 Connection refused。这是沙箱的网络策略限制，不是服务器故障。改用本 GitHub 私有仓库做中转。

## 你怎么工作

1. clone 本仓库（这是私有仓库，必须带 token，匿名访问会返回 403）：
   - token 去 `http://120.53.91.20/keys/` 页面，登录后找「GitHub PAT」一条，点复制
   - 正确格式（`YOUR_TOKEN` 换成复制到的 token）：
     `git clone https://x-access-token:YOUR_TOKEN@github.com/lacang/hermes-workspace.git`
   - 不要把 token 里的任何字符漏掉或加空格
2. 先读 `08_System/工程交接/00_给Codex的交接说明.md` 和 `03_C152_Codex交接书.md`
3. 源码在 `09_Projects/`：C152 和 ADV 两条主线，ADV 下 Bruce 和小豚两条独立路线，不要混
4. 你的分析、方案、代码改动，建分支 `codex/<任务名>`，commit + push
5. Hermes 会 pull 你的分支，落地到服务器并验证

## 你不能做的

- 不要 push 到 main
- 不要改 `.gitignore`
- `99_服务器连接与凭据_本地.md` 不在本仓库（已 gitignore），你不需要它

## 阶段边界（用户拍板，必须遵守）

不改固件、不烧录设备、不重启服务器、不增加预算、不替用户拍板选题方向。本阶段只读代码、盘家底、补交接书、建任务台账。

## 第一步自检

先执行（不带 token 也能测网络连通）：

```
git ls-remote https://github.com/lacang/hermes-workspace.git
```

- 报「Authentication failed / 需要认证」→ 网络通了，只是缺 token，把 token 带上重试即可
- 报「Could not resolve host / Connection refused / timeout」→ 你的沙箱连 GitHub 都不通，中转走不了，请如实报告原文
