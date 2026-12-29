---
goal: {{GOAL_ID}}
status: planned
plan: null
closure_reason: null
---

# {{GOAL_TITLE}}

## 目标与结果

{{OBJECTIVE_AND_OBSERVABLE_RESULT}}

## 范围

- 包含：{{IN_SCOPE}}
- 不做：{{OUT_OF_SCOPE}}
- 前置：{{PREREQUISITES}}

## 检查点

- [ ] {{CHECKPOINT}}

## 验证与验收

- 验证方式：{{VALIDATION}}
- 验收标准：{{ACCEPTANCE}}
- 人工闸门：{{HUMAN_GATE_OR_NONE}}

## 交付与最终证据

{{DELIVERABLES_AND_EVIDENCE}}

计划存在时，`plan` 填写相对项目根目录的实际路径；无独立计划时保持 `null`。基础 Goal 使用 `goals/PLAN.md`，演进 Goal 使用已确认的独立计划。

提前关闭或被替代时记录实际原因、剩余工作及替代记录（如有），不将未完成项标为完成；同步相关计划与进度事实源，再冻结本记录。
