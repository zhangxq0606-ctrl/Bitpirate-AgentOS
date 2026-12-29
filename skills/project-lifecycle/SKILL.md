---
name: project-lifecycle
description: "新项目立项讨论、初始化建仓或进入/恢复 Goal 模式时必读；已初始化项目的普通开发勿用。Trigger: 立项, 初始化, bootstrap, Goal."
---

# 项目生命周期管理

把想法落成可验证、可正常开发维护的项目，不让船长在窗口间传话。通用协作、授权、安全、Git、终端与工程纪律已由全局 `AGENTS.md` 提供，本文件不重复。

## 按状态分流

1. **先查项目根**：若项目存在 `AGENTS.md`，先只读加载并沿用其已登记的事实源路径（不另建同名重复文件）。
2. **想法讨论期（`discussion`，未授权初始化）**：保持只读。读 [references/lifecycle.md](references/lifecycle.md) 做需求走查、主动调研现成方案并对比取舍（涉及外部横向摸底时按 `deep-research` 执行），仅将改变产品方向或长期路线的决策交船长拍板。
3. **初始化与首版打底（`bootstrap`）**：读 [references/lifecycle.md](references/lifecycle.md) 与 [references/document-contract.md](references/document-contract.md)，以 `assets/project-scaffold/` 为结构模板建齐四件套（若为公开仓库，按 `~/.agents/docs/公开仓库发布规范.md` 将本地协作脚手架排入 `.git/info/exclude`）。基线经确认且获准动工后，默认直接用普通开发搭出首条可跑通的端到端切片并验收转入正常开发，不自动开启 Goal 模式。
4. **显式 Goal 模式（`foundation-planning` / `foundation-goal` / `evolution-goal`）**：仅在船长明确授权开启或恢复 Goal 时启用，按 [references/lifecycle.md](references/lifecycle.md) 执行规划、检查点交付、归档与退出门禁；`evolution-goal` 直接基于当前项目推进，不重启 `bootstrap`。
5. **正常开发（`normal-development`）**：读项目根 `AGENTS.md` 与 `PROGRESS.md` 后**立即退出本技能**，按普通开发执行；不加载 Goal 机制，也不为日常功能、修复或局部重构新建 Goal。

## 状态、模板与人工闸门

- **暂停与阻塞**：`work_status` 设为 `paused` 或 `blocked` 时保留原 `lifecycle`、`foundation` 与 `active_goal`，在 `PROGRESS.md` 记清原因、恢复条件与下一步；恢复时先核验记录与环境一致再切回 `active`。
- **模板用法**：`assets/project-scaffold/` 仅作角色结构参照，优先复用项目已有权威文档并回写路径进项目 `AGENTS.md`。
- **人工闸门**：Foundation 进入 Goal 执行前须经船长确认计划；Foundation 退出前须先过全部机器验证，再经船长明确验收后切入 `normal-development`。

## 结构验收

新建基线或变更生命周期状态后，运行：

```bash
python <skill-root>/scripts/validate_project_scaffold.py <project-root>
```

- `<skill-root>` 为本技能所在目录，**不复制到目标项目中**；非默认文件名时按项目 `AGENTS.md` 传入 `--product`、`--architecture`、`--progress`（项目根相对路径）。
- 该脚本只校验结构字段、链接与活跃 Goal 路径，不代替构建运行、业务实测或船长验收；初始校验通过后按真实日期记入 `PROGRESS.md`。
