---
type: {{PLAN_TYPE}}
status: planned
closed_at: null
closure_reason: null
---

# {{PLAN_TITLE}}

## 基线

- 产品事实源：`{{PRODUCT_SOURCE}}`
- 技术事实源：`{{ARCHITECTURE_SOURCE}}`
- 终点：{{PLAN_EXIT_CONDITION}}

## 看板

| Goal | 目标 | 前置 | 状态 | 核心验收 | 人工闸门 | 施工记录 |
|---|---|---|---|---|---|---|
| {{GOAL_ID}} | {{OBJECTIVE}} | {{PREREQUISITE}} | planned | {{ACCEPTANCE}} | {{HUMAN_GATE_OR_NONE}} | {{GOAL_RECORD_PATH}} |

## 最终验收

{{PLAN_ACCEPTANCE_CHECKLIST}}

基础计划使用 `type: foundation`，按生命周期技能的 foundation 退出门槛填写验收项；演进计划使用 `type: evolution`，仅填写本次已确认范围的退出标准。基础计划位于 `goals/PLAN.md`；新演进计划使用带时间及任务标识的独立路径，不覆盖冻结计划。

## 最终结果

{{FINAL_RESULT_OR_PENDING}}

完成时标为 `complete`；演进计划经明确授权提前关闭或被替代时，分别标为 `closed` 或 `superseded`，填写 `closed_at`、`closure_reason` 与剩余工作，再冻结本文件。
