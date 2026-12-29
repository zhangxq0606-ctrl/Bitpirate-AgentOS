---
name: git-commit
description: "提交代码时必用：核查暂存、跑轻验证并生成 Conventional Commit。Trigger: 提交, commit, stage, 暂存, /commit."
---

# Git 提交规范

## 执行步骤

1. **只读摸底**：运行 `git status --short`、`git diff --stat` 与 `git log --oneline -n 5`（不输出全仓完整 diff）；先读未核查过的改动文件，确认无密钥、Token 或临时调试文件。
2. **显式暂存**：逐一列出目标路径执行 `git add <files...>`，**禁用 `git add -A` 或 `git add .`**；不碰无关改动或用户已有暂存（无法干净隔离时停止并报告）。
   - **提交粒度**：默认一轮完整任务打 1 笔提交；仅当混入「可能单独反悔的实验改动」或「无关顺手修复」时按职责拆成多笔，跨独立仓库各提交各的。
3. **提交前门禁**：
   - 确认项目默认**轻验证**（如 `npm run check` / `lint` / `test`）已通过。
   - 运行 `python ~/.agents/scripts/check_public_repo.py --staged --skip-history`：脚本自动识别 GitHub 公开/私有状态——私有仓只查密钥、私钥与 `.env`/证书文件；公开仓（或准备公开前显式加 `--public`）按 `~/.agents/docs/公开仓库发布规范.md` 校验零脚手架与零泄露。
4. **生成并提交**：按 Conventional Commits（`<type>[scope]: <description>`，常用 `feat`/`fix`/`refactor`/`docs`/`test`/`chore`/`ci`，首行祈使句 ≤72 字符）提交；含中文或多段正文时用多个 `-m` 或 UTF-8 无 BOM 文件传 `-F`。已获准 `commit` 时直接完成提交，仅在发现混入无关改动、敏感风险或未解冲突时暂停确认。
5. **复核收尾**：运行 `git log -1 --stat` 与 `git status --short` 确认落库范围；未获准 `push` 时**只提交不 `push`**，在回复中给出 commit hash、改动摘要与待 `push` 状态。

## 硬边界

- 不修改 Git 配置或 hooks、不使用 `--no-verify`，不执行 `reset --hard`、`clean`、`amend` 或 `rebase`（除非明确授权）；hooks 失败时只修复与本轮改动直接相关的问题。
- 提交体量说明只在原因、风险或迁移边界不明显时补正文；日常独立小改用单行标题即可。
