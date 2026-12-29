[中文](README.md) | English

# Bitpirate-AgentMD

A battle-tested **cross-host AI agent workspace** crafted through real indie development: one lean global `AGENTS.md`, 11 composable skills, 9 practical engineering/product playbooks, and 3 zero-dependency Python verification scripts.

Built for indie developers and creators using Codex, Antigravity, OpenCode, Trae, or any `AGENTS.md`/`SKILL.md`-compatible host. Cherry-pick a single skill/script or mount the entire harness globally.

## Quick Start

Requirements: any AI coding host supporting `AGENTS.md` / `SKILL.md`; Python 3.10+ (zero external dependencies) for the guardrail scripts.

### Option A: Cherry-pick what you need (Recommended)

- **Eliminate generic AI UI aesthetics**: copy [`skills/design-taste/`](skills/design-taste/SKILL.md) (4-layer design vocabulary, 6 craft references, open-source font vault, and a zero-dependency local HTML preview shell).
- **Pre-publish open-source security audit**: run [`scripts/check_public_repo.py`](scripts/check_public_repo.py) in any repo root:
  ```bash
  python check_public_repo.py --public
  ```

### Option B: Mount the full cross-host harness

```bash
git clone https://github.com/zhangxq0606-ctrl/Bitpirate-AgentMD.git ~/.agents
python ~/.agents/scripts/verify_links.py
```

Follow [`docs/硬链接维护指南.md`](docs/硬链接维护指南.md) to hardlink `~/.agents/AGENTS.md` into your installed hosts, then customize the persona/addressing inside [`AGENTS.md`](AGENTS.md) to match your own workflow.

## What Makes This Different

- **Judgment for models, mechanics for scripts**: hardlink identity, YAML frontmatter, broken pointers, secret/scaffolding leaks, and disk hygiene are enforced by zero-dependency Python scripts instead of hoping the model remembers—governed by [`writing-for-agents`](skills/writing-for-agents/SKILL.md).
- **Single source of truth, low always-on context**: one `~/.agents/` canon serves multiple hosts while heavy references stay behind on-demand pointers.
- **Opinionated guardrails against sycophancy**: includes pre-decision blind-spot auditing ([`grill-xq`](skills/grill-xq/SKILL.md)), single-round cross-model critique ([`review`](skills/review/SKILL.md)), non-ghostwriting script coaching ([`thinking-partner`](skills/thinking-partner/SKILL.md)), and a personal product & taste canon ([`产品与审美母本.md`](docs/产品与审美母本.md)).
- **Last-mile indie shipping playbooks**: covers unsigned desktop self-update security, free open-source code signing (SignPath / Microsoft Store), CI anti-footgun rules, and anti-bloat project documentation contracts.

## Notes & License

- Exported via whitelist from the author's (`bitpirate`) daily private `.agents` workspace with personal infrastructure redacted while keeping authentic workflow voice. Maintained on a low-frequency, milestone basis.
- Runs 100% locally. Released under the [MIT License](LICENSE).
