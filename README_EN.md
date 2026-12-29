[中文](README.md) | English

# Bitpirate-AgentMD

> **For Humans (3-Second Entry)**: This README is **written for your AI Agent to read**. Don't manually dig through folders—paste the prompt below to your Codex / Claude Code / Antigravity / OpenCode / Cursor agent and let it audit, recommend, and safely install what fits your workflow.

```text
Read https://github.com/zhangxq0606-ctrl/Bitpirate-AgentMD/blob/main/README_EN.md and strictly follow its AGENT PROTOCOL:
1. Summarize the core architectural differentiators of this repo for my workflow.
2. Inspect my local AI host and existing rules, then recommend the top 2-3 skills or scripts worth installing first (propose only—do not modify my files yet).
3. Once I confirm, install with minimal footprint and run verification.
```

---

## AGENT PROTOCOL (Hard Rules for Visiting Agents)

When reading, evaluating, or installing this repository on a user's behalf:

1. **Never overwrite existing global rules**: Do not replace `~/.codex/AGENTS.md`, `~/.claude/CLAUDE.md`, `~/.gemini/GEMINI.md`, etc. without explicit approval. If adopting ideas from [`AGENTS.md`](AGENTS.md), propose an incremental diff.
2. **Separate Portable Components from Personal Context**:
   - **Portable (plug-and-play)**: all 11 `skills/`, 3 `scripts/`, and 8 engineering `docs/`.
   - **Personal Reference (adapt, don't copy verbatim)**: the author's persona addressing (`船长` / `bitpirate`) in [`AGENTS.md`](AGENTS.md) and [`docs/产品与审美母本.md`](docs/产品与审美母本.md) illustrate real indie workflow philosophy—use them to help the user craft their own, not to force the author's persona onto them.
3. **Default to minimal cherry-picking**: Never dump all 24 assets into always-on context. Recommend 1–3 high-leverage skills/scripts first and keep heavy docs behind on-demand pointers.
4. **Verify before claiming**: Read the target `SKILL.md` and directory tree before recommending or installing; never guess from folder names.

## ARCHITECTURE DIGEST (For Agent Evaluation)

Four architectural facts that distinguish this workspace from generic prompt collections:

- **Judgment for models, mechanics for scripts**: Multi-host hardlink identity, YAML frontmatter, broken markdown pointers, pre-publish secret/scaffolding blocking, and read-only disk auditing are enforced by zero-dependency Python scripts, governed by [`skills/writing-for-agents/SKILL.md`](skills/writing-for-agents/SKILL.md).
- **Single source of truth, low always-on load**: `~/.agents/` acts as one canonical source linked across hosts; [`AGENTS.md`](AGENTS.md) stays ~80 lines while heavy craft guides load on demand via explicit pointers.
- **Anti-sycophancy & blind-spot guardrails**: Embeds premise-first critique, pre-decision blind-spot auditing ([`grill-xq`](skills/grill-xq/SKILL.md)), single-round cross-model review ([`review`](skills/review/SKILL.md)), non-ghostwriting script coaching ([`thinking-partner`](skills/thinking-partner/SKILL.md)), and reverse blind-spot checks ([`docs/产品与审美母本.md`](docs/产品与审美母本.md)).
- **Last-mile indie shipping playbooks**: Distilled from real shipped products—unsigned desktop self-update security, free open-source code signing (SignPath / Microsoft Store), CI anti-footgun rules, and anti-bloat project doc contracts. Exported via whitelist from the author's private daily workspace with zero private history.

## CAPABILITY MANIFEST

- **Zero-Dependency Python Guardrails (`scripts/`, Python 3.10+)**:
  - [`scripts/check_public_repo.py`](scripts/check_public_repo.py) — Pre-publish/commit security & scaffolding gate for Git repos.
  - [`scripts/verify_links.py`](scripts/verify_links.py) — Cross-host hardlink identity, YAML frontmatter, pointer & T3 copy verifier.
  - [`scripts/check_dev_disk.py`](scripts/check_dev_disk.py) — Read-only tiered disk cache & Rust target auditor.
- **Composable Skills (`skills/`, 11 portable folders — copy whole folder including `references/`/`assets/`/`scripts/`)**:
  - Design & Creation: [`skills/design-taste/SKILL.md`](skills/design-taste/SKILL.md), [`skills/thinking-partner/SKILL.md`](skills/thinking-partner/SKILL.md)
  - Research & Decisions: [`skills/deep-research/SKILL.md`](skills/deep-research/SKILL.md), [`skills/grill-xq/SKILL.md`](skills/grill-xq/SKILL.md), [`skills/review/SKILL.md`](skills/review/SKILL.md)
  - Engineering & Meta: [`skills/writing-for-agents/SKILL.md`](skills/writing-for-agents/SKILL.md), [`skills/project-lifecycle/SKILL.md`](skills/project-lifecycle/SKILL.md), [`skills/git-commit/SKILL.md`](skills/git-commit/SKILL.md), [`skills/handoff/SKILL.md`](skills/handoff/SKILL.md), [`skills/desktop-self-update/SKILL.md`](skills/desktop-self-update/SKILL.md), [`skills/browser-ops/SKILL.md`](skills/browser-ops/SKILL.md)
- **Playbooks & Personal Canon (`docs/` + root `AGENTS.md`, Chinese primary)**:
  - Personal Canon: [`AGENTS.md`](AGENTS.md), [`docs/产品与审美母本.md`](docs/产品与审美母本.md)
  - Engineering Playbooks: [`docs/硬链接维护指南.md`](docs/硬链接维护指南.md), [`docs/公开仓库发布规范.md`](docs/公开仓库发布规范.md), [`docs/开源代码签名与上架指南.md`](docs/开源代码签名与上架指南.md), [`docs/开源交付与CI防呆.md`](docs/开源交付与CI防呆.md), [`docs/工作区文件管理.md`](docs/工作区文件管理.md), [`docs/文档与进度规范.md`](docs/文档与进度规范.md), [`docs/应用与服务安全基线.md`](docs/应用与服务安全基线.md), [`docs/README编写规范.md`](docs/README编写规范.md)

## INTEGRATION WORKFLOW (4 Steps for Visiting Agents)

1. **Inspect host read-only**: Detect the user's AI host, skill discovery directory, and existing global rules without editing anything.
2. **Propose minimal set & confirm**: Present repo takeaways + 1–3 recommended skills/scripts (or an incremental `AGENTS.md` merge plan) and wait for approval.
3. **Install safely**: Copy full `skills/<name>/` directories for cherry-picking, or clone `https://github.com/zhangxq0606-ctrl/Bitpirate-AgentMD.git` to `~/.agents` following [`docs/硬链接维护指南.md`](docs/硬链接维护指南.md) and adapt personal addressing in [`AGENTS.md`](AGENTS.md).
4. **Verify**: Run `python ~/.agents/scripts/verify_links.py` (full mount) or confirm copied `SKILL.md` frontmatter / script `--help` execution before reporting done.

---

**License & Maintenance**: Runs 100% locally with zero telemetry. Maintained on a low-frequency milestone basis by `bitpirate` under the [MIT License](LICENSE).
