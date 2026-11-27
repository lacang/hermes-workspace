---
permalink: vault/09-projects/hmmeo/05-实施记录/hmmeo-p0-002-真实模型路由消费路径
title: HMMEO_P0_002_真实模型路由消费路径
type: note
---

# HMMEO_P0_002 真实模型路由消费路径

阶段：P0 补充追踪（总控授权 15 分钟只读）
日期：2026-11-28
方式：只读。未改源码、未改配置、未重启、未装插件。

---

## 一、结论

**完整路径已定位，无缺失环节。**

P0_001 报告判定「断链」是错的，原因是我只查了 dispatcher 与 worker 命令行，漏了 gateway 侧。真实机制是：**worker 不接收模型参数，它只上报 task_id；gateway 收到上报后自己回数据库读任务行，把 `model_override` / `provider_override` 塞进本次会话的 policy。**

这条路径完全绕开命令行，所以在 `ps` 里永远看不到模型参数 —— 参数不是那么传的。

---

## 二、完整消费路径（逐行有据）

### 第 1 段：worker 上报，不带模型
`hermes_cli/kanban_worker_client.py:175-187`
```python
def _submit():
    params = {'board': os.environ['HERMES_KANBAN_BOARD'], 'task_id': os.environ['HERMES_KANBAN_TASK'],
              'run_id': int(os.environ['HERMES_KANBAN_RUN_ID']), 'claim_lock': os.environ['HERMES_KANBAN_CLAIM_LOCK']}
    ...
```
上报参数只有四个：board、task_id、run_id、claim_lock。**没有 model，没有 provider。** E1

### 第 2 段：gateway 校验并回库读任务行
`gateway/session_kanban.py:30-33`
```python
with closing(sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)) as conn:
    conn.row_factory = sqlite3.Row
    task = kb.get_task(conn, params['task_id'])
```
只读连接（`?mode=ro`），按 task_id 取出整行，`model_override` / `provider_override` 就在这一行上。E1

### 第 3 段：**真正的消费点**
`gateway/session_kanban.py:52-55`
```python
params_policy = {'source': 'cli', 'cwd': cwd}
for name, value in (('model', task.model_override), ('provider', task.provider_override), ('reasoning', task.reasoning_effort)):
    if value:
        params_policy[name] = value
```
三个覆盖字段：model、provider、reasoning_effort。值为空则跳过，走 profile 默认。**这一行就是 P0_001 里找不到的那个消费点。** E1

### 第 4 段：生成会话策略，空则回落
`gateway/session_kanban.py:57-60`
```python
policy = build_policy(params_policy, config, private_secrets=private)
if policy.model is None:
    from gateway.run import _resolve_gateway_model
    policy = replace(policy, model=_resolve_gateway_model(policy.config()))
```
有覆盖用覆盖，没有才算网关默认。E1

### 第 5 段：绑定 profile 与请求体
`gateway/session_kanban.py:61-70`
- `profile=task.assignee` → 决定跑在哪个 profile
- `request = json.loads(policy.request_json)` → 模型与 provider 进入请求体
- 最终 `replace(policy, source='kanban', platform='cli', ...)` 交给会话创建

### 第 6 段：落进 state.db
`state.db.sessions` 的 `model`、`billing_provider`、`billing_base_url` 三列即此 policy 的结果。T1 实测：B 卡这三列为 `hy4-flash` / `tokenhub` / `https://tokenhub.tencentmaas.com/v1`。E2

---

## 三、为什么 `ps` 看不到参数（对 P0_001 的更正）

P0_001 依据两处证据判定断链，两处都只对了一半：

1. `_worker_argv()`（`kanban_db_dispatch.py:2697`）返回的 argv 确实不含 `-m`/`--provider` —— **事实正确**，因为参数本来就不走命令行。
2. `kanban_db.py:827` 注释说「dispatcher passes `-m <model>` to the worker」 —— **这条注释是错的**，与实现不符。

**不是功能坏了，是注释在描述一套不存在的旧机制。** 后续任何人照注释去改 dispatcher 启动参数，都会改在一个根本不生效的地方。

---

## 四、这条路径的边界（写清楚，防止再误判）

- 生效前提：任务必须由 **kanban dispatcher 派发**。手工 `hermes chat` 起会话不走这条路径。
- 生效范围：只对 kanban worker 会话。父会话、`delegate_task` 子代理都不走这条。
- 覆盖优先级：卡上 `model_override` > profile 默认 > gateway 默认。
- `reasoning_effort` 同样支持卡级覆盖（`session_kanban.py:53`），本轮未测。

---

## 五、遗留

无缺失环节。唯一待办：把 `kanban_db.py:827` 那段错误注释在文档层记一笔，避免后人再踩（本轮不改源码）。