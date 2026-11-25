---
audience: 机器
project: Hermes Evolution
task: D
status: 完成（不提交配置补丁）
updated: 2026-11-25 16:45 CST
permalink: vault/09-projects/hermes-evolution/reports/d-prompt-caching-调查
---

# 任务 D · Prompt Caching 调查

结论先行：**缓存真实命中，但不是 Hermes 配置打开的。** 命中来自上游返回的 `cached_tokens`，Hermes 对当前 custom 路由不注入 cache 标记；`cache_ttl: "1h"` 在这条链路上不起作用。绝不把配置段存在当缓存已生效。

## 1. Provider 是否支持

- 上游响应带 `prompt_tokens_details.cached_tokens`，Hermes 的 `canonical_usage.cache_read_tokens` 解析它。〔源码：`turn_usage.py:292-296`，注释明确"Report cache stats for any provider that returns cached_tokens, not only when we inject cache_control markers"〕
- 判定：当前 custom / TokenHub 链路**支持上游自动前缀缓存**。〔日志+源码〕

## 2. Hermes 是否启用

- `anthropic_prompt_cache_policy()` 对 provider=custom、api_mode=chat_completions、model=hy4-flash/deepseek-flash 返回 `(False, False)`，即不注入 cache 标记。〔实测：隔离用例 D1；源码：`agent_runtime_helpers.py:1741-1860`〕
- 对照组：provider=anthropic、api_mode=anthropic_messages、model=claude-opus-4-1 返回 `(True, True)`。〔实测：用例 D2〕
- `cache_ttl: "1h"` 会被读取，但只对走显式标记的路径有效；custom 路由 `effective_cache_ttl("1h") → "1h"`，qwen 被钳到 `5m`。〔实测：用例 D3；源码：`prompt_caching.py:164`〕
- 判定：**Hermes 层面未对当前链路启用显式 prompt caching**；配置段存在不是生效证据。

## 3. 请求是否实际命中

- 采样日志：`cache=37888/41301 (92%)`、`cache=35001/37876 (92%)`、`cache=40127/41301 (97%)`、`cache=40615/41301 (99%)`、`cache=21841/41301 (53%)`、`cache=35614/41301 (86%)`、`cache=34378/41301 (83%)`、`cache=11132/41301 (27%)`。〔日志：`/opt/data/logs/agent.log`，16:28:28–16:29:37〕
- 当日这类 `cache=X/Y` 行 923 条；命中率跨度 27%–99%。〔日志：grep 计数〕
- 判定：命中**真实发生**，且是上游计费字段驱动。

## 4. 缓存生命周期

- Hermes 的 1h 只对Anthropic/OpenRouter/特定 provider 的显式标记生效；本机 custom 链路走上游自动缓存，TTL 由上游决定。〔源码+推断〕
- 上游 TTL 具体值：`未验证`。无文档、无响应头留存、无账单明细。
- 风险：缓存一失效，输入 token 全量重发，成本与限流同时上升——这与记忆中的 14.69 亿 token 总账方向一致。〔推断〕

## 5. 命中与账单关系

- `cache=` 是 `cache_read_tokens / prompt_tokens`，来自上游响应，不是 Hermes 自己算的命中。〔源码〕
- 当日全库 `write=` 出现次数为 0：没看到显式 cache write 计费。〔日志：`grep -c "API call.*write="` = 0〕
- 账单侧：deepseek-flash 计费库里 cache_read 1.609B、cache_write 0、成本 22.25 美元；hy4-flash cost_status=unknown。〔日志+实测〕
- 上游对 cache read 的折扣单价：`未验证`。因此不能声称"命中 92% 省了 X 美元"。

## 6. 是否提交配置补丁

**不提交。** 理由：
1. 缓存已经在生效，改 TTL 无收益。
2. 强行给 custom provider 声明 `prompt_caching: true` 会让 Hermes 注入 Anthropic 风格标记，而 TokenHub 是 chat_completions 链路，有 400 风险且收益未知。
3. 配置存在不等于生效的教训已经写进 DEC-03，不能自相矛盾。

## 7. 缺口

- TokenHub 缓存 TTL 与缓存读取计费口径：未验证。
- 显式缓存与自动缓存的成本差异：未验证。