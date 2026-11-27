---
permalink: vault/09-projects/hmmeo/09-决策记录/d003-t2-deferred
title: D003_T2_DEFERRED
type: note
---

# D003 T2 全局委派模型切换：DEFERRED

日期：2026-11-28
决策：DEFERRED / NOT REQUIRED FOR CURRENT ARCHITECTURE。
内容：不修改 delegation.model / delegation.provider，不重启容器，不安装 advanced-delegation，不把子代理统一切到某个模型。
技术备注：delegate_task 的模型路由属独立能力，未来如确有需求再专项验证。当前架构下所有岗位任务走 Kanban 派发，无需全局 pin。