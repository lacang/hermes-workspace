---
title: Hermes 能力缺口与验收标准 v2
date: 2026-11-16
type: audit
project: PROJ-2026-001
author: Hermes
status: v2
audience: 机器
permalink: vault/08-system/hermes-能力地图-v2
---

# Hermes 缺口与验收标准 v2

> 上游：`08_System/Hermes能力地图_v1.md`（57 项：28 可用 / 4 待验证 / 11 缺失 / 6 故障 / 8 需授权）
> 本版只做一件事：**从缺口里挑 8 项，把“修好了”翻译成一条能判真假的命令。**
> 不做方案堆砌；每条都写清工作量、风险、今晚能不能动手。

---

## 相对上版多出了什么

1. **从 57 项收敛到 8 项（G1–G8）**，按“出事时会不会瞎”排序，不按“技术好不好玩”排序。
2. **每项都有唯一一条验收命令 + 明确期望值**（PASS / 数字阈值 / HTTP 码 / 文件大小），没有“稳定”“正常”这类无法判定的词。
3. **每项新增“今晚能不能做”与阻塞点**（L3/L4、需谁拍板、是否要重启网关），可以直接排班。
4. **新增“本期不做”清单**（webapp、MCP、图像生成、删数据），防止路线图再次膨胀成许愿池。
5. **新增依赖顺序与总工时**（约 5.5 h），并标出哪几项必须串行、哪几项可并行。

---

## 判定口径（先统一，避免自欺）

| 词 | 含义 |
|---|---|
| 已修复 | 验收命令输出 PASS（或约定值），**且** 连续 2 个自然日复跑仍 PASS |
| 部分修复 | 命令 PASS，但只覆盖一条路径（例如只修了工作台备份、没修 CIW 备份） |
| 未修复 | 命令 FAIL，或根本没跑 |

> 任何一项在报告里写“完成”但没贴命令输出的，一律按“未修复”处理。

---

## G1 夜间告警断链（P0）

**解决什么问题**：03:00–08:00 微信会话窗口关闭，cron 的 `delivery_outcome=failed` 已连续 9 次；夜里采集/备份/发布真出事，没人知道。

**做法（不改现有 11 个任务）**：新增一个 08:05 的 agent 任务「夜间告警早报」，只读 `cron/executions.db` 的失败记录 + `/opt/data/cron/output/*/` 昨夜输出，合成一条消息投递；发送成功后写 `alert_outbox/.last_digest_sent`。现有任务一个都不动，回滚=删任务。

**验收（次日 08:10 后跑一条）**：
```bash
grep -q "$(date +%F)" /opt/data/alert_outbox/.last_digest_sent && echo PASS || echo FAIL
```
期望：`PASS`。补充硬指标：`hermes cron doctor 2>&1 | grep -c 'not delivered'` 从 4 → **0**。

**工作量**：1.5 h ｜ **风险**：低（只加只读任务）｜ **今晚能做**：✅ 能，不需要重启网关

---

## G2 无模型降级链（P0）

**解决什么问题**：`fallback_providers` 为空，flash 被限流/故障时整条链路直接停，夜间任务全挂。

**做法**：`hermes fallback add` 增加 `deepseek / deepseek-v4-pro`（同账号，不引入新凭据）；保留 `/opt/data/config.yaml.bak-*`，回滚一条 `hermes fallback clear`。

**验收（一条命令，同时验“链在”和“目标模型真能调”）**：
```bash
hermes fallback list | grep -q 'deepseek-v4-pro' && hermes -m deepseek-v4-pro -z '只回复 OK' 2>/dev/null | tail -1 | grep -qx 'OK' && echo PASS || echo FAIL
```
期望：`PASS`。
**诚实边界**：这条只证明“降级目标可用”，**不证明 429 时真的会切**——那需要故障注入，本期不做，留到 W6 的演练。

**工作量**：20 min ｜ **风险**：中（动模型路由，写错会导致主模型也走错）｜ **今晚能做**：✅ 能，**需 L3 点头**

---

## G3 Dashboard 登录关死（P1）

**解决什么问题**：9119 有完整聊天页，但 basic auth 只配了用户名、没密码，`POST /auth/password-login` 永远 401；手机入口等于白建。

**做法**：按 `06_Operations/Hermes手机入口方案.md` §4 第 1 步设密码（优先 `password_hash`，不落明文），只 `s6-svc -r /run/service/dashboard`，**不重启微信网关**。

**验收（一条命令）**：
```bash
test "$(curl -s -o /dev/null -w '%{http_code}' -X POST -H 'Content-Type: application/json' \
  -d '{"provider":"basic","username":"admin","password":"'"$DASH_PW"'"}' \
  http://127.0.0.1:9119/auth/password-login)" = 200 && echo PASS || echo FAIL
```
期望：`PASS`。回滚：`hermes config unset dashboard.basic_auth.password` + 重启 dashboard 进程。

**工作量**：10 min ｜ **风险**：低（只重启 dashboard）｜ **今晚能做**：✅ 能，**需你给口令或同意我生成**（L3）

---

## G4 GITHUB_TOKEN 没接进 Hermes（P1）

**解决什么问题**：PAT 已在 `/opt/data/.github_token`（600），但 `hermes doctor` 仍报 `No GITHUB_TOKEN (60 req/hr)`、`gh` 也未登录；脚本各自读文件，任一处漏读就 403。

**做法**：把 token 写入 `/opt/data/.env` 的 `GITHUB_TOKEN=`，`gh auth login --with-token`；重启网关让进程读到（或确认 Hermes 每次调用重读 .env，若重读则免重启）。

**验收（一条命令）**：
```bash
hermes doctor 2>&1 | grep -q '✓ GitHub' && echo PASS || echo FAIL
```
期望：`PASS`。硬指标：`gh api rate_limit --jq .rate.limit` → **5000**（当前匿名 60）。

**工作量**：15 min ｜ **风险**：低；但凭据落盘属 **L4**，且可能需重启网关 → 微信断几十秒

---

## G5 git 直连 GitHub 不稳 + 备份脚本无代理（P1）

**解决什么问题**：同一台机器 `git ls-remote` 3 次里 2 次 25–50 s 超时、1 次成功；带 `ALL_PROXY=127.0.0.1:7890` 1/1 成功。03:30 备份脚本没设代理，push 可能静默失败。

**做法**：仓库级 `git config http.proxy http://127.0.0.1:7890`（只影响 `/opt/data/workspace`，不动全局、不动生产配置）；备份脚本显式 `export HTTPS_PROXY` 并在 push 后做 `git ls-remote` 校验。

**验收（一条命令，连跑 3 次都过才算）**：
```bash
cd /opt/data/workspace && for i in 1 2 3; do timeout 20 git ls-remote origin >/dev/null || { echo FAIL; exit 1; }; done; echo PASS
```
期望：`PASS`（3/3）。
**为什么必须 3 次**：单次成功可能只是网络抖动，2/3 失败的历史说明一次不算数。

**工作量**：15 min ｜ **风险**：低（代理挂掉时 push 会失败，需保留 `git config --unset http.proxy` 回滚）

---

## G6 异地备份只有同一个 GitHub 账号（P1）

**解决什么问题**：工作台 push 到 `lacang/hermes-workspace`，CIW 资产发到同一账号的 release；账号级故障（封号/欠费/误删）会让“异地副本”同时消失。

**做法**：每日备份后 `scp` 一份到已验通的宿主机 `ag@120.53.91.20:/srv/hermes-backup/`，写 `latest.sha256`；保留 7 份。SSH 已实测可用（A16）。

**验收（一条命令）**：
```bash
ssh -i /opt/data/.ssh/id_vault -o BatchMode=yes ag@120.53.91.20 'cd /srv/hermes-backup && sha256sum -c latest.sha256' 2>&1 | grep -q ': OK' && echo PASS || echo FAIL
```
期望：`PASS`（输出含 `latest.tar.gz: OK`）。

**工作量**：40 min ｜ **风险**：低（只增加一份副本；需先确认宿主机剩余空间 ≥ 5 GB）

---

## G7 TTS 不可用（P2）

**解决什么问题**：`text_to_speech` 26.9 s 后报 `No TTS provider available`；语音早报、语音提醒都做不了。

**做法**：`hermes pm install --extra edge-tts`（或 `hermes setup tts` 选本地 NeuTTS）；Edge TTS 若被网络挡，走 7890 代理。

**验收（一条命令）**：
```bash
hermes -z '用 tts 工具合成：测试' >/dev/null 2>&1; f=$(ls -t /opt/data/audio_cache/* 2>/dev/null | head -1); [ -n "$f" ] && [ "$(stat -c %s "$f")" -gt 10000 ] && echo PASS || echo FAIL
```
期望：`PASS`（生成文件 > 10 KB）。

**工作量**：20 min ｜ **风险**：低（装包，不碰配置）

---

## G8 没有每日体检，缺口只能靠人发现（P1）

**解决什么问题**：本次 57 项是人工盘出来的；没有每日自检，能力退化（端口没了、备份没推、cron 静默失败）只能等下次大审计才发现。

**做法**：新增 04:30 的 `no_agent` 任务「每日体检」：跑 `capability_selftest.sh` + 5 条关键断言（8765/9119/8642 端口、备份 sha、cron 心跳、磁盘余量），输出写 `06_Operations/health/YYYY-MM-DD.md`；只有 FAIL 才打印（cron 静默原则）。

**验收（当天 05:00 后跑一条）**：
```bash
test -s "/opt/data/workspace/06_Operations/health/$(date +%F).md" && ! grep -q 'FAIL' "/opt/data/workspace/06_Operations/health/$(date +%F).md" && echo PASS || echo FAIL
```
期望：`PASS`（文件存在、无 FAIL 行）。

**工作量**：1.5 h ｜ **风险**：低（新增只读任务）

---

## 排期与今晚建议

| 顺序 | 项 | 工时 | 是否需重启 | 阻塞点 |
|---|---|---|---|---|
| 1 | G1 夜间告警早报 | 1.5 h | 否 | 无 |
| 2 | G8 每日体检 | 1.5 h | 否 | 无 |
| 3 | G5 git 代理 | 15 min | 否 | 无 |
| 4 | G6 第二备份地 | 40 min | 否 | 宿主机空间 |
| 5 | G4 token 接线 | 15 min | 可能 | **L4 + 你可能要重发消息** |
| 6 | G3 Dashboard 密码 | 10 min | 否（只 dashboard） | **你给口令** |
| 7 | G2 fallback | 20 min | 否 | **L3 拍板** |
| 8 | G7 TTS | 20 min | 否 | 无 |

**总工时约 5 h。今晚现实可做前 4 项（约 4 h）**；G3/G2 等拍板，G4 等授权，G7 可延到明天。

**串行约束**：G5 必须在 G6 前（否则第二份副本可能推不出去）；G1 与 G8 都要写 `06_Operations/`，同一天做时先 G8 再 G1，避免体检把新目录判成异常。

---

## 本期明确不做（防止膨胀）

| 不做 | 理由 |
|---|---|
| 启 Webapp 9120 | 必须重启网关，收益是体验不是可用性，排在 12 周路线图后段 |
| 接 MCP | 当前没有“非它不可”的场景，先把手写 REST 用稳 |
| 图像生成 | 要新开付费 key，边际价值最低 |
| 放开 cron 危险命令 | 等于夜间无人审批执行 `rm -rf`，用“脚本落盘”规避即可 |
| 删 2 GB 冗余 | 不可逆，且不影响可用性，等磁盘告警再说 |
| 迁移到第二家 provider | 先有 fallback 同账号模型，再谈跨商 |

---

## 8 项之外仍然烂着的（留档，不假装解决）

- D2 的**手机公网入口**（G3 只解决登录，没解决 9119 怎么到手机）
- D4 `install out of sync`（要重建 docker 产物，L3+，收益低）
- D5 Skills Hub 未初始化（8 个本地技能够用）
- B1 压缩从未真实触发（没触发不等于坏，但不能写“已验证”）
- C2 MCP=0（同上，不是当前瓶颈）