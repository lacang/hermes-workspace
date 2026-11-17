---
audience: 机器
permalink: vault/99-archive/2026-11-15-已废弃产物/readme
---

# 已废弃产物（2026-11-15）

> 这个目录里的东西**不能作为决策依据**。留着只是为了留痕，防止有人再拿它们去改生产。

## 1. `Hermes_0.23.1_上下文压缩与429重试机制专项报告.md`

**为什么废弃**：报告里推荐修改的 4 个配置键，在 Hermes 0.23.1 的生效配置中**全部不存在**。

| 废弃报告声称的键 | 在 `config.yaml` 生效行中出现次数 |
|---|---|
| `api_max_retries` | 0（报告中出现 10 次） |
| `retry_backoff_base` | 0（7 次） |
| `retry_backoff_exponent` | 0（7 次） |
| `max_tokens_cap` | 0（7 次） |

实测方法：

```bash
sed -E 's/#.*//' /opt/data/config.yaml | grep -vE '^\s*$' \
  | grep -cE 'retry_backoff_base|retry_backoff_exponent|max_tokens_cap|api_max_retries'
# → 0
```

**唯一仍然有效的结论**：429 确实由单次请求体量过大触发（`tokens=~76,200`），压上下文才是正解。这条已提炼进 `02_Knowledge/Technology/限流与模型路由判别.md`。

**其余部分（尤其是"稳定方案"的四个建议值）全部作废**，照做会改到不存在的字段或被忽略的字段。

## 2. `config.yaml.误写的无效文件`

**是什么**：早期把 `$HOME` 当成 `HERMES_HOME` 时误写的一个文件，内容是占位符：

```yaml
fallback_providers:
  - provider: openai
    model: gpt-3.5-turbo
    credentials:
      api_key: YOUR_O..._KEY
```

**为什么废弃**：
- 位置错了（`/opt/data/home/config.yaml`，真实配置是 `/opt/data/config.yaml`）
- 内容是占位符，不是一个可用的 fallback 配置
- **没有任何进程读它**（`HERMES_HOME=/opt/data`，不是 `$HOME`）

删了也没影响，但按"不删文件"的规矩，留在这里存档。

**这个坑本身值得记住**：容器里 `HOME` 可能不等于 `HERMES_HOME`。写配置前先 `echo $HERMES_HOME`。

---

## 原始文件位置

两份原件**仍保留在 `/opt/data/home/`**，未删除、未移动。这里是副本 + 说明。

想彻底清掉时（需用户批准）：

```bash
rm /opt/data/home/config.yaml
rm "/opt/data/home/Hermes_0.23.1_上下文压缩与429重试机制专项报告.md"
```