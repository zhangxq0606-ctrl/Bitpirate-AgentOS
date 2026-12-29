[中文](README.md) | English

# Bitpirate-AgentMD

> **For Humans (3-Second Entry)**: This README is **written for your AI Agent to read**. Don't manually dig through folders—paste the prompt below to your Codex / Claude Code / Antigravity / OpenCode / Cursor agent to dissect its architecture against your own workflow and safely adopt only what fits.

```text
Read https://github.com/zhangxq0606-ctrl/Bitpirate-AgentMD/blob/main/README_EN.md and strictly follow its AGENT PROTOCOL:
1. Compare this repo against my existing prompts, skills, and workflow, and highlight the top 2 architectural ideas worth borrowing.
2. Inspect my local AI host and existing rules, then recommend 1-2 skills or scripts worth trying first (propose only—do not modify my files yet).
3. Once I confirm, install with minimal footprint and run verification.
```

![01 Global Architecture: Four-Layer Schematic (ZH)](assets/01-system-layers.png)

<details>
<summary>Expand 5 more methodology schematics (ZH labels: Global vs Project / Pointer Autonomy / Authoring & Routing / Stay Thin / Trust Gates)</summary>

![02 Global vs Project AGENTS.md](assets/02-global-vs-project.png)
![03 Humans at Both Ends, Pointer-Driven Autonomy in Between](assets/03-pointer-autonomy.png)
![04 Authoring & Routing Discipline](assets/04-authoring-and-routing.png)
![05 Core Philosophy: Intentionally Stay Thin](assets/05-stay-thin.png)
![06 Trusting AI Engineering Without Reading Every Line of Code](assets/06-trust-gates.png)

</details>

---

## AGENT PROTOCOL (Hard Rules for Visiting Agents)

When reading, evaluating, or installing this repository on a user's behalf:

1. **Never overwrite existing global rules**: Do not replace `~/.codex/AGENTS.md`, `~/.claude/CLAUDE.md`, `~/.gemini/GEMINI.md`, etc. without explicit approval. If adopting ideas from [`AGENTS.md`](AGENTS.md), propose an incremental diff.
2. **Separate Portable Components from Personal Context**:
   - **Portable (plug-and-play)**: all `skills/`, `scripts/`, and engineering `docs/`.
   - **Personal Reference (adapt, don't copy verbatim)**: the author's persona addressing (`船长` / `bitpirate`) in [`AGENTS.md`](AGENTS.md) and [`docs/产品与审美母本.md`](docs/产品与审美母本.md) illustrate real indie workflow philosophy—use them to help the user craft their own, not to force the author's persona onto them.
3. **Default to minimal cherry-picking**: Never dump the entire repository into always-on context. Recommend 1–2 high-leverage skills/scripts first and keep heavy docs behind on-demand pointers.
4. **Verify before claiming**: Read the target `SKILL.md` and directory tree before recommending or installing; never guess from folder names.

## ARCHITECTURE DIGEST (For Agent Evaluation)

Four engineering pillars that distinguish this workspace from generic prompt/skill collections:

- **Core philosophy — intentionally stay thin**: Never dump lessons blindly into prompts. Triage experience into three tracks: **pointer-first** (keep [`AGENTS.md`](AGENTS.md) ~80 lines and load thick guides on demand), **mechanical offloading** (move hardlink identity, YAML, broken pointers, secret checks, and disk audits into zero-dependency Python scripts with 0 token cost, governed by [`writing-for-agents`](skills/writing-for-agents/SKILL.md)), and **principles over patches** (shed legacy workarounds as models improve).
- **Humans at both ends, pointer-driven autonomy in between**: Humans focus on upfront intent and final experience sign-off; intermediate steps (reading repo state, invoking skills, passing internal gates with self-fix loops, and syncing docs) chain together automatically via explicit file pointers.
- **Global (person) vs. Project (repo) separation**: `~/.agents/AGENTS.md` is hardlinked across hosts to govern personal collaboration rules, safety guardrails, and generic routing; per-repo `<project>/AGENTS.md` loads on entry to hold verified commands and pointers to the repo's four source-of-truth docs (`PROJECT.md` / `ARCHITECTURE.md` / `PROGRESS.md` / `DESIGN.md`). Priority follows `Current instruction > Project > Global`—project rules refine workflow without lowering global safety guardrails.
- **Trust without reading every line + last-mile indie playbooks**: Combines pre-decision blind-spot auditing ([`grill-xq`](skills/grill-xq/SKILL.md)), single-round cross-model read-only review ([`review`](skills/review/SKILL.md)), and script/visual ground-truth gates, plus production playbooks for unsigned desktop self-updates, free open-source code signing (SignPath / Microsoft Store), and CI anti-footgun rules. Exported via whitelist from the author's private daily workspace with zero private history.

## CAPABILITY MANIFEST

- **Zero-Dependency Python Guardrails (`scripts/`, Python 3.10+)**:
  - [`scripts/check_public_repo.py`](scripts/check_public_repo.py) — Pre-publish/commit security & scaffolding gate for Git repos.
  - [`scripts/verify_links.py`](scripts/verify_links.py) — Cross-host hardlink identity, YAML frontmatter, pointer & T3 copy verifier.
  - [`scripts/check_dev_disk.py`](scripts/check_dev_disk.py) — Read-only tiered disk cache & Rust target auditor.
- **Composable Skills (`skills/`, portable folders — copy whole folder including `references/`/`assets/`/`scripts/`)**:
  - Design & Creation: [`skills/design-taste/SKILL.md`](skills/design-taste/SKILL.md), [`skills/thinking-partner/SKILL.md`](skills/thinking-partner/SKILL.md)
  - Research & Decisions: [`skills/deep-research/SKILL.md`](skills/deep-research/SKILL.md), [`skills/grill-xq/SKILL.md`](skills/grill-xq/SKILL.md), [`skills/review/SKILL.md`](skills/review/SKILL.md)
  - Engineering & Meta: [`skills/writing-for-agents/SKILL.md`](skills/writing-for-agents/SKILL.md), [`skills/project-lifecycle/SKILL.md`](skills/project-lifecycle/SKILL.md), [`skills/git-commit/SKILL.md`](skills/git-commit/SKILL.md), [`skills/handoff/SKILL.md`](skills/handoff/SKILL.md), [`skills/desktop-self-update/SKILL.md`](skills/desktop-self-update/SKILL.md), [`skills/browser-ops/SKILL.md`](skills/browser-ops/SKILL.md)
- **Playbooks & Personal Canon (`docs/` + root `AGENTS.md`, Chinese primary)**:
  - Personal Canon: [`AGENTS.md`](AGENTS.md), [`docs/产品与审美母本.md`](docs/产品与审美母本.md)
  - Engineering Playbooks: [`docs/硬链接维护指南.md`](docs/硬链接维护指南.md), [`docs/公开仓库发布规范.md`](docs/公开仓库发布规范.md), [`docs/开源代码签名与上架指南.md`](docs/开源代码签名与上架指南.md), [`docs/开源交付与CI防呆.md`](docs/开源交付与CI防呆.md), [`docs/工作区文件管理.md`](docs/工作区文件管理.md), [`docs/文档与进度规范.md`](docs/文档与进度规范.md), [`docs/应用与服务安全基线.md`](docs/应用与服务安全基线.md), [`docs/README编写规范.md`](docs/README编写规范.md)

## INTEGRATION WORKFLOW (4 Steps for Visiting Agents)

1. **Inspect host read-only**: Detect the user's AI host, skill discovery directory, and existing global rules without editing anything.
2. **Dissect ideas first, then propose minimal set**: Compare design takeaways against the user's workflow, recommend 1–2 skills/scripts (or an incremental `AGENTS.md` merge plan), and wait for approval.
3. **Install safely**: Copy full `skills/<name>/` directories for cherry-picking, or clone `https://github.com/zhangxq0606-ctrl/Bitpirate-AgentMD.git` to `~/.agents` following [`docs/硬链接维护指南.md`](docs/硬链接维护指南.md) and adapt personal addressing in [`AGENTS.md`](AGENTS.md).
4. **Verify**: Run `python ~/.agents/scripts/verify_links.py` (full mount) or confirm copied `SKILL.md` frontmatter / script `--help` execution before reporting done.

---

**License & Maintenance**: Runs 100% locally with zero telemetry. Maintained on a low-frequency milestone basis by `bitpirate` under the [MIT License](LICENSE).
