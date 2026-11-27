---
permalink: vault/09-projects/hmmeo/09-决策记录/d005-p1-试运行-conditional
title: D005_P1试运行CONDITIONAL
type: note
---

# D005 P1 真实任务链试运行：CONDITIONAL

日期：2026-11-28
任务：C152 一期「纯文字回复 + 侧键 PTT」研究→设计→研发→QA
判定：**CONDITIONAL**

## 已验证（E2）
- 五岗全部真实执行，四张卡 t_3447ee18 / t_8650f8f5 / t_87bbac9a / t_20e61965 全部 done
- 三个模型两个 Provider 真实切换，卡面与实际 100% 一致：hy4-flash@tokenhub → deepseek-v4-pro@deepseek ×2 → glm-5.3@tokenhub
- 交接真实发生：设计师复核并升级研究员的两条未验证项；QA 抽 16 条结论回源码核对全部成立，并复跑两个脚本输出逐字一致
- 研发未越界：git 指纹前后无差异
- 187 次调用，165 万 token，$0.5767 + UNKNOWN，总耗时 69.5 分钟

## 三个缺口（不达标项）
1. ~~**模型身份显示错误**~~ → **已于 2026-11-28 修正为：故障转移静默降级**（见 D006）。真实情况是 QA 跑到 16 分钟时 TokenHub 返回 401008 额度耗尽，自动切到 ark/deepseek-v4-flash-ga，45 次调用（占 69%）落在 DeepSeek 家族，QA 与研发的家族独立性中途丢失。system prompt 显示是对的，`sessions` 表才是残缺的。
2. **权限隔离有名无实**：QA 与研发同 uid，可写研发交付与 config.yaml。操作设备不行（无串口）。只有流程约束。
3. **串行链路慢且成本失衡**：单链 69.5 分钟，QA 占 53% token；根因是每岗重读上游全文。

## 由此产生的决策
- `actual_*` 只能取自 state.db —— 本次实证了必要性，不是因为谨慎，是因为自述真的会错。
- P2（reviewer profile + QA 三测试）**推迟到缺口 1-3 修完再建**，否则新 QA 会继承同样问题。

## 未做
- 固件编译、刷机、真机行为：全程未碰设备，表也未接在 Mac 上。
- 权限隔离改造：按要求未动系统权限。