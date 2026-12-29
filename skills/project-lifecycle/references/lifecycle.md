# 项目生命周期与 Goal 契约

## 一、状态流转与暂停恢复

| 状态 | 含义 | 允许产物 | 退出条件 |
|---|---|---|---|
| `discussion` | 想法未定，尚未授权初始化 | 只读调研、走查与取舍建议 | 明确项目根、核心体验、首期目标并获准初始化 |
| `bootstrap` | 建立基线；获准后可按普通开发做首版切片 | 事实源文档；获准后的首条垂直切片与证据 | 基线确认后进 Goal 规划，或首版切片经船长验收直入正常开发 |
| `foundation-planning` | 已明确授权开启 Foundation Goal 规划 | `goals/PLAN.md`（未开始执行） | 船长确认规划 |
| `foundation-goal` | 构建可正常开发的最小可用底座 | 单一活跃 Goal 记录、代码与验证证据 | 通过全部 Foundation 退出门禁并获船长验收 |
| `normal-development` | 完成打底后的默认常态开发 | 直接功能开发、修复、审查与重构 | 仅明确批准的重大演进可临时切入 `evolution-goal` |
| `evolution-goal` | 跨多模块/核心契约的有限重大演进 | 有独立退出标准的单一演进 Goal | 完成或显式关闭，退回 `normal-development` |

- 动态状态只保存在项目唯一的进度事实源（默认 `PROGRESS.md`），严禁写入全局或项目 `AGENTS.md`。
- **暂停 / 恢复**：暂停不改变 `lifecycle`、`foundation` 与 `active_goal`；恢复时先重读项目 `AGENTS.md`、进度文档与活跃 Goal（如有），核实环境与文件状态未漂移后再将 `work_status` 改回 `active`。

---

## 二、新产品调研与路线取舍（`discussion` 期只读）

1. **先走查核心体验**：说清服务对象、长远目标、首期交付结果，以及「打开 → 操作 → 离开再回来」的完整走查和不可妥协体验；不凭技术栈名或界面截图反推产品形态。
2. **主动搜证与方案对比**：不依赖船长提供竞品名，从问题与品类检索现成产品、开源项目与可复用能力；区分**已验证事实 / 推断 / 未知**，对比「直接使用 / 二开扩展 / 自建」的体验匹配度、维护代价与可逆性，拒绝仅因模型熟悉或热度选型。
3. **收敛决策**：规模按错判代价控制（小工具快查，新形态深比），给 1 条推荐路线和 1 条最强备选并用人话说明得失；仅将影响产品形态、外部边界或长期路线的分歧交船长拍板。技术可行性样本不能代替产品体验成立。

---

## 三、基线一致性门禁（施工或建 Goal 前语义自检）

正式动工前将基线文档放在一起核对，发现口径冲突直接在对应权威文件修正：

- `PROJECT.md` 的用户走查、不可妥协体验、首期纳入与排除范围，与 `ARCHITECTURE.md` 声明的公共契约一致（延后能力不写成现行契约），且说明为何所选路线优于备选。
- 首条端到端垂直切片在 `PROJECT.md`、`ARCHITECTURE.md`（及 `goals/PLAN.md` 如有）中完全一致，并直接验证核心体验或最高路线风险。
- 项目 `AGENTS.md` 只放稳定导航与契约，每条验证命令只能标注「真实可跑命令 / `待建立` / `不适用（原因）`」。

---

## 四、Goal 模式与档案契约（仅显式授权 `/goal` 时适用）

Goal 模式不扩大任务授权，也不绕过全局安全与 Git 边界；普通开发与“出施工清单”均不构成 Goal 授权。

1. **边界控制**：Foundation 仅包含「可复现搭建、核心目录与契约、1 条验证核心体验/最高风险的端到端切片、构建测试验证、真实项目文档」；其余功能与打磨顺延至 `normal-development`。
2. **计划与记录规范**：
   - 一次只执行 1 个活跃 Goal，拆成可独立验证的检查点逐步完成。
   - Goal 记录统一放在 `goals/YYYYMMDD-HHMM-<slug>.md`（含目标、范围边界、前置、检查点、验收标准、交付物与结果）。
   - 记录的 `plan` 字段可为 `null` 或项目根相对路径：Foundation 用 `goals/PLAN.md`，新演进计划用 `goals/YYYYMMDD-HHMM-<slug>-plan.md`（不得覆写或重启已冻结计划，保留既有固定路径演进计划至其闭环）。
   - **状态集合**：Goal 状态为 `planned | active | machine-verified | awaiting-acceptance | blocked | complete | closed | superseded`（仅非终态可挂入 `active_goal`）；Plan 须声明 `type: foundation | evolution`，状态为 `planned | active | complete | closed | superseded`（标记 `closed`/`superseded` 时须补全非空 `closure_reason` 与 `closed_at` 日期）。
3. **Foundation 退出 8 项门禁**：
   - ① 按文档可复现安装搭建；② 所有适用搭建/构建/测试/运行检查全部通过（不适用项标明原因，环境不可用算未通过）；③ 首条垂直切片按真实契约跑通；④ 目录与契约与 `ARCHITECTURE.md` 一致；⑤ 无阻塞常态开发的遗留问题；⑥ 项目 `AGENTS.md` 路径与命令全部现行有效；⑦ `validate_project_scaffold.py` 校验通过；⑧ **船长明确验收放行**。
4. **退出与归档动作**：
   - 将 `PROGRESS.md` 更新为 `lifecycle: normal-development`、`foundation: complete`、`active_goal: null`、`work_status: active`，在正文留档案指针并明确告知船长已退出 Goal 模式。
   - 原地冻结计划与 Goal 记录（标注 `施工档案，非现行事实源`），不移动文件；未完成的 Evolution Goal 显式关闭时须记录关闭原因与遗留项，不得借演进关闭跳过未完成的 Foundation。
