# 项目文档契约

先定**事实角色**，不为凑数建空文件；若项目已有等效权威文档，直接沿用并在根目录 `AGENTS.md` 登记实际路径。小巧的一次性脚本不强制建立四件套。

## 核心四件套

| 默认路径 | 唯一职责 | 维护触发与排除项 |
|---|---|---|
| `AGENTS.md` | 项目入口、事实源导航、稳定约束、已验证命令与工作流路由 | 仅随稳定规则或命令变更修订；**不写**进度日志、Goal 流水或全局安全规则 |
| `PROJECT.md` | 目标用户、产品方向、核心走查、不可妥协体验、首期范围与有效业务决策 | 随范围或业务事实变化修订并替换旧结论；**不写**技术实现与进度流水 |
| `ARCHITECTURE.md` | 现行结构、模块边界、核心数据流、公共契约与有效技术选型理由 | 区分已实现契约与待定方案；**不写**动态任务单、排错日记或过时方案 |
| `PROGRESS.md` | 生命周期状态、当前里程碑、已验证能力、阻塞、待验项与下一步指针 | 有实质进展时替换旧态并关停已了结待办；**不写**逐条测试流水或机制细节 |

## 按需文档（无需要不建）

- `DESIGN.md`：强视觉、多页面或跨端持续演进的 UI 产品在视觉定调后建立（纯后端、脚本与未定调 MVP 不建）；体量控在 **40～80 行**一屏可读区间，并在项目 `AGENTS.md` 事实源导航留指针。只记录代码里读不出的视觉母题、材质与立界文法、色/字角色分工、图标动效基因及本产品反例黑名单；具体 hex 与尺寸指回唯一样式源码正本，禁止抄全量 CSS 变量表防双口径漂移。
- `docs/OPERATIONS.md`：安装、部署、排障或恢复步骤独立成册时建立，只沉淀有效操作与恢复方案。
- `docs/<module>.md`：单模块契约过长时独立拆出并在 `ARCHITECTURE.md` 链接。
- `goals/PLAN.md`、`goals/YYYYMMDD-HHMM-<slug>-plan.md`、`goals/<goal-record>.md`：仅在明确启用 Goal 模式时建立。
- 不另建 `ROADMAP.md`、独立决策日记或第二份架构文档。

## 公开仓隔离与校验映射

- **公开项目隔离**：若项目面向公开开源，`ARCHITECTURE.md`、`DESIGN.md` 与 `docs/` 属可公开长期文档（按仓习惯放根目录或 `docs/`，保持面向贡献者/读者的中性口径、不含内部称呼）；本地 AI 协作脚手架（`AGENTS.md`、`PROJECT.md`、`PROGRESS.md`）按 `~/.agents/docs/公开仓库发布规范.md` 写入 `.git/info/exclude`。
- **非默认文件名校验**：沿用既有文件（如 `docs/ARCHITECTURE.md`）时，校验传映射参数：
  ```text
  validate_project_scaffold.py <root> --product <path> --architecture <path> --progress <path>
  ```
- 进度接棒快照上限、架构防爆仓口径、`last_verified` 更新边界与经验沉淀细则见唯一正本 `~/.agents/docs/文档与进度规范.md`。

## `PROGRESS.md` 必填前置元数据

```yaml
---
lifecycle: bootstrap
foundation: pending
active_goal: null
work_status: active
last_verified: YYYY-MM-DD
---
```

- `lifecycle` 允许值：`bootstrap`、`foundation-planning`、`foundation-goal`、`normal-development`、`evolution-goal`（`discussion` 保持只读不落盘）。
- `foundation` 规则：前三态填 `pending`；`normal-development` 与 `evolution-goal` 填 `complete`。
- `active_goal` 规则：仅 `foundation-goal` 与 `evolution-goal` 可填项目 `goals/` 下非终态记录路径，其余状态一律填 `null`。
- `work_status` 允许值：`active`、`paused`、`blocked`（不改变上述字段组合约束）；`last_verified` 填实际 `YYYY-MM-DD` 校验日期。
