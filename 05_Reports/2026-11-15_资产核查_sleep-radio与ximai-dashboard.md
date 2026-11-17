---
title: 资产核查 sleep-radio 与 ximai-dashboard
date: 2026-11-15
type: report
project: PROJ-2026-001
author: Hermes
tags:
- 核查
- 资产
- PWA
audience: 机器
permalink: vault/05-reports/2026-11-15-资产核查-sleep-radio-与-ximai-dashboard
---

# 资产核查：`sleep-radio` / `ximai-dashboard`（BACKLOG A-7）

> 对应 BACKLOG A-7：「已线上访问验证可用，**是否还更新未查**」。
> 核查时间 2026-11-15 23:26–23:45 CST。全部结论来自 GitHub API + 线上站点 + 48 条流逐条探活，不是读 README 推断。

---

## 一、结论先说

| 资产 | 线上 | 自动更新 | 数据新鲜度 | 判定 |
|---|---|---|---|---|
| `sleep-radio`（睡前收音机） | ✅ 200 | ✅ 每周一 09:00 探活（GitHub Actions） | 48 台里 **45 台活的，3 台已死** | **有真缺陷**（3 条 404） |
| `ximai-dashboard`（西麦看板） | ✅ 200 | ⚠️ **无定时**，只靠 push 触发 | 页面自述「数据周期 2026年10月1-27日 / 更新日期 2026-11-10」 | 设计如此，**不是 bug** |

两个站都还活着，都还"能用"。但"能用"不等于"内容是对的"——收音机里有 3 个台点开是 404。

---

## 二、sleep-radio

### 2.1 运行状态（API 实测）

```
pushed_at      2026-11-10T12:57:05Z
default_branch main           has_pages True
pages api      status=built   https://lacang.github.io/sleep-radio/
live           200, 1668 bytes（index.html）
Actions        pages-build-deployment 11 次，全部 success
```

### 2.2 自动更新机制：探活从没被定时触发过

`.github/workflows/streams.yml`：

```yaml
on:
  schedule:
    - cron: '0 1 * * 1'      # 每周一 09:00（北京时间）
  workflow_dispatch:
```

跑 HTTP Range 请求探 `stations.json` 里每条流，脚本是 `tools/check-streams.py`（61 行）。
**只探活、不回写**——它不会修 `stations.json`（脚本里没有 `json.dump`），死了的台会一直挂在列表里。

工作流运行记录：**共 1 次**，`2026-11-10T10:09:51Z completed/success`。
11-10 是周二，不是周一 01:00 UTC → 那次是手动 `workflow_dispatch`。
**结论：定时触发还一次都没发生过。** 首次应在 2026-11-16（周一）09:00 CST。

> 这属于**未验证**，不是失败。明天之后再看一眼就知道星期定时到底有没有生效。

### 2.3 内容核查：48 台逐条探活 → 3 条 404

用和仓库自己脚本相同的办法（`Range: bytes=0-3000` + 浏览器 UA，10s 超时，12 并发）探 `stations.json` 全部条目：

```
总电台数: 48
正常: 45 / 48
异常: 3
  [音乐]   海南音乐  -> 404  https://lhttp.qingting.fm/live/4878/64k.mp3
  [网络台] 动听音乐  -> 404  https://lhttp-hw.qtfm.cn/live/5022107/64k.mp3
  [网络台] 星空电台  -> 404  https://lhttp-hw.qtfm.cn/live/5022379/64k.mp3

按分组：新闻·财经 7/7、音乐 23/24、评书·故事 11/11、网络台 4/6
```

**误报排除**：这 3 条各用「带 Range」「不带 Range」两种请求复跑，都返回 `HTTP 404 text/html`（404 页是 HTML，不是音频）。
两台不同主机（`qingting.fm` / `qtfm.cn`），不是单点或网络问题。**是真 404。**

### 2.4 为什么我没直接修

改 `stations.json` 需要：① 找替代源（换成哪个台、还是干脆删掉，是内容取舍）② push 到**公开**仓库 → 触发 Pages 重新发布。

后者踩「对外发布」硬边界，前者需要你拍板。已记入 BACKLOG **D-6**。

---

## 三、ximai-dashboard

```
pushed_at      2026-11-10T13:04:01Z
pages api      status=built   https://lacang.github.io/ximai-dashboard/
live           200, 30832 bytes
Actions        重算看板 4 次 + pages 5 次，全部 success
```

`update.yml` 的触发条件只有 `push` 和 `workflow_dispatch`，**没有 `schedule`**。

页面里写死的自述（`index.html` 头部 meta 行）：

```html
<span>参与评级：4 人</span>
<span>数据周期：2026年10月1-27日</span>
<span>更新日期：2026-11-10</span>
```

即：**数据的截止日就是 10-27，看板如实标注了。** 它不自动更新是因为数据源（主播绩效明细 xlsx）需要人工导出上传——`data/` 下只有一份 `2026-10.xlsx`，最后提交 2026-11-10。

判定：**设计如此，不是缺陷。** 想让它自动跟新，卡在你那边有没有可定时拉取的原始数据源，不是脚本问题。

---

## 四、已有监控覆盖了什么、没覆盖什么

| 层 | 谁在管 | 覆盖 |
|---|---|---|
| 站点可达 | Hermes `49f3d449764a` 每日 08:00 PWA 冒烟 | ✅ 两个站都在列表里（只看首页 200 + 本地资源 200，**不执行 JS**） |
| 流是否活着 | GitHub Actions `台单探活` 每周一 09:00 | ⚠️ 只探活不修；且定时触发尚未验证过 |
| 数据是否过期 | 无 | ❌ 没有任何东西会喊"看板数据 2 个月没动了" |

---

## 五、顺手发现的两处文档漂移（已在本次提交修正）

1. `06_Operations/定时任务总览.md` 写「7 个任务」，`hermes cron list` 实际 **9 个**——漏了 `a89d4293ff49`（02:00 夜间自主推进）和 `6b2400ca5efe`（05:00 夜间自主推进）。
2. `PROJECT_INDEX.md` 的「自动化索引」表只列了 1 个任务（每日备份），其余 8 个都没登记——按索引自己的规则「查不到就等于不存在」。

两处都改成与 `hermes cron list` 输出一致。

---

## 六、下一步（要你拍板 / 我可以接着做）

| 事项 | 归属 |
|---|---|
| **D-6**：3 条死流（海南音乐/动听音乐/星空电台）删掉还是换源 | 待拍板 |
| 周一 09:00 后复核 `台单探活` 是否按星期定时触发 | 我可自查 |
| 要不要给"数据过期"加一条监控（N 天没更新就提醒） | 待你决定粒度，我可以做 |

---

*本次未改动任何产品代码，未改生产配置，未重启服务。只读 API + 只读探活。*