#!/usr/bin/env python3
"""Read-only pre-publish and commit security audit for Git repositories.

Modes:
- Public mode (auto-detected public GitHub repo, --public, or bare full-repo audit):
  FAIL (blocking):
  1. Forbidden local scaffolding / secret / keystore files in tracked tree (or --staged).
  2. Real API tokens / private keys in text content.
  3. Missing root `README.md` or `LICENSE`, or `package.json` license mismatch (root & subpackages).
  4. Broken relative links in root `README*.md`.
  5. Direct `${{ github.event.inputs.* }}` interpolation inside workflow `run:` blocks.
  6. Legacy forbidden files in branch/tag history when the repo has NO tags yet (or `--strict-history`).
  WARN (non-blocking):
  - Windows absolute dev paths / local OS username in text files (professionalism/privacy hint).
  - Legacy forbidden files in branch/tag history of an already-tagged/released repo.
  - Internal collaboration wording inside tracked `.md` / scripts (e.g. `船长`, `~/.agents`).
  - Missing mutual language links between `README.md` and `README_EN.md` / `README_ZH.md`.
  - Oversized PNG assets (`> 300 KB`) under `docs/` or `website/assets/shots/`.
  - Missing `license` field in `package.json` manifests (root & subpackages).
  - GitHub Actions workflow hygiene: floating `@vN` tags or missing `permissions:`.
  - GitHub About metadata (`description`, `homepageUrl`, `repositoryTopics`) and security toggles.
- Private mode (auto-detected private repo, --private, or --staged when visibility is unknown):
  1. Secret / env / keystore files only (skips AGENTS.md / PROGRESS.md / README.md / LICENSE).
  2. Secret tokens and private keys in text content.
"""

from __future__ import annotations

import argparse
import getpass
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

FORBIDDEN_BASENAMES = {
    "AGENTS.md",
    "PROGRESS.md",
    "PROJECT.md",
    ".env",
    ".env.local",
}

FORBIDDEN_SUFFIXES = (
    ".keystore",
    ".jks",
    ".p12",
    ".pfx",
)

FORBIDDEN_DIR_PREFIXES = (
    ".tmp/",
    "goals/",
    ".hbuilderx/",
    "app/.hbuilderx/",
    ".wrangler/",
)

ENV_EXEMPT_RE = re.compile(r"^\.env\.(example|sample|template|dist)$", re.IGNORECASE)
KEY_LOCAL_RE = re.compile(r"(^|/)key\.local\.[^/]+$", re.IGNORECASE)
ENV_FILE_RE = re.compile(r"(^|/)\.env(\.[^/]+)?$", re.IGNORECASE)

TEXT_SKIP_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".icns",
    ".woff", ".woff2", ".ttf", ".otf", ".eot",
    ".pdf", ".zip", ".gz", ".tar", ".7z", ".exe", ".dmg", ".apk", ".aab",
    ".xls", ".xlsx", ".db", ".sqlite", ".mp3", ".mp4", ".wav", ".ogg",
}

SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("OpenAI/Anthropic/DeepSeek-style API key", re.compile(r"\bsk-(?:ant-|proj-|svcacct-)?[A-Za-z0-9_-]{20,}\b")),
    ("Google/Gemini API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
    ("GitHub classic/OAuth/app token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b")),
    ("GitHub fine-grained token", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{30,}\b")),
    ("Slack token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{20,}\b")),
    ("AWS Access Key ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Private key block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
]

INTERNAL_DOC_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("internal persona wording", re.compile(r"船长|面向\s*AI\s*协作")),
    ("local agent tooling ref", re.compile(r"~/\.agents|check_public_repo|validate_project_scaffold")),
    ("local proxy endpoint in doc", re.compile(r"127\.0\.0\.1:7897|localhost:7897")),
]

LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)|href=[\"']([^\"']+)[\"']", re.IGNORECASE)
INPUT_INTERP_RE = re.compile(r"\$\{\{\s*github\.event\.inputs\.[^}]+\}\}")
FLOATING_ACTION_RE = re.compile(r"^\s*-?\s*uses:\s*([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)@v\d+(?:\.\d+)*\b")
PNG_WARN_BYTES = 300 * 1024


def run_git(repo: Path, args: list[str]) -> tuple[int, str]:
    proc = subprocess.run(
        ["git", "-c", "core.quotepath=false", *args],
        cwd=str(repo),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return proc.returncode, proc.stdout


def read_git_blob_bytes(repo: Path, spec: str) -> bytes | None:
    proc = subprocess.run(
        ["git", "show", spec],
        cwd=str(repo),
        capture_output=True,
    )
    if proc.returncode != 0:
        return None
    return proc.stdout


def normalize_rel_path(rel_path: str) -> str:
    norm = rel_path.replace("\\", "/")
    while norm.startswith("./"):
        norm = norm[2:]
    return norm.lstrip("/")


def is_secret_file_path(rel_path: str) -> str | None:
    norm = normalize_rel_path(rel_path)
    base = norm.rsplit("/", 1)[-1]
    if base in {".env", ".env.local"}:
        return f"secret env file ({base})"
    if norm.lower().endswith(FORBIDDEN_SUFFIXES):
        return "signing keystore/certificate"
    if KEY_LOCAL_RE.search(norm):
        return "local injected key file"
    if ENV_FILE_RE.search(norm) and not ENV_EXEMPT_RE.match(base):
        return "env secret file"
    return None


def is_forbidden_path(rel_path: str) -> str | None:
    secret_reason = is_secret_file_path(rel_path)
    if secret_reason:
        return secret_reason
    norm = normalize_rel_path(rel_path)
    base = norm.rsplit("/", 1)[-1]
    if base in FORBIDDEN_BASENAMES:
        return f"forbidden scaffolding/secret file ({base})"
    for prefix in FORBIDDEN_DIR_PREFIXES:
        if norm.startswith(prefix) or f"/{prefix}" in norm:
            return f"forbidden local directory ({prefix})"
    return None


def detect_repo_visibility(repo: Path) -> tuple[str, str, dict | None]:
    rc, remotes = run_git(repo, ["remote"])
    if rc != 0 or not remotes.strip():
        return "unknown", "no git remote configured", None

    if not shutil.which("gh"):
        return "unknown", "gh CLI not installed", None

    try:
        proc = subprocess.run(
            [
                "gh", "repo", "view", "--json",
                "isPrivate,nameWithOwner,description,homepageUrl,repositoryTopics",
            ],
            cwd=str(repo),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=8,
        )
    except Exception:
        return "unknown", "gh repo view timed out or failed", None

    if proc.returncode != 0:
        return "unknown", "remote is not a reachable GitHub repo", None

    try:
        info = json.loads(proc.stdout)
        name = info.get("nameWithOwner") or "repository"
        if info.get("isPrivate") is True:
            return "private", f"{name} is private", info
        if info.get("isPrivate") is False:
            return "public", f"{name} is public", info
    except json.JSONDecodeError:
        pass
    return "unknown", "unable to parse gh repo metadata", None


def detect_license_family(text: str) -> str | None:
    head = text[:2000]
    if "GNU AFFERO GENERAL PUBLIC LICENSE" in head.upper():
        return "AGPL-3.0"
    if "GNU GENERAL PUBLIC LICENSE" in head.upper():
        return "GPL"
    if "APACHE LICENSE" in head.upper():
        return "Apache-2.0"
    if "MIT LICENSE" in head.upper() or "Permission is hereby granted, free of charge" in head:
        return "MIT"
    if "Attribution-NonCommercial-ShareAlike" in head or "CC BY-NC-SA" in head:
        return "CC-BY-NC-SA"
    if "PolyForm Noncommercial" in head:
        return "PolyForm-Noncommercial"
    return None


PLACEHOLDER_WIN_USER_RE = re.compile(
    r"^[A-Za-z]:[/\\]Users[/\\](?:alice(?:_[a-z0-9]+)?|bob|charlie|demo|example|test|user)(?:[/\\]|$)",
    re.IGNORECASE,
)


def is_placeholder_win_path(matched: str, real_users: set[str]) -> bool:
    if not PLACEHOLDER_WIN_USER_RE.match(matched):
        return False
    lower = matched.lower()
    return not any(u.lower() in lower for u in real_users)


def build_privacy_patterns() -> tuple[list[tuple[str, re.Pattern[str]]], set[str]]:
    patterns: list[tuple[str, re.Pattern[str]]] = [
        (
            "Windows absolute dev path",
            re.compile(r"(?<![A-Za-z])[A-Za-z]:[/\\](?:Users|project|projects|Android|tools)[/\\][^\s\"'<>|]+"),
        ),
    ]
    users = set()
    try:
        u = getpass.getuser().strip()
        if len(u) >= 3 and u.lower() not in {"user", "admin", "root", "runner"}:
            users.add(u)
    except Exception:
        pass
    home_name = Path.home().name.strip()
    if len(home_name) >= 3 and home_name.lower() not in {"user", "admin", "root", "runner"}:
        users.add(home_name)
    for u in sorted(users):
        patterns.append(
            (
                "local OS username path",
                re.compile(rf"(?:Users|home)[/\\]{re.escape(u)}(?:[/\\]|$)", re.IGNORECASE),
            )
        )
    return patterns, users


def strip_code_spans(text: str) -> str:
    without_fences = re.sub(r"```[\s\S]*?```", "", text)
    return re.sub(r"`[^`\r\n]*`", "", without_fences)


def check_readme_links_and_parity(repo: Path, file_set: set[str]) -> tuple[list[str], list[str]]:
    errs: list[str] = []
    warns: list[str] = []
    readme_names = [n for n in ("README.md", "README_EN.md", "README_ZH.md") if n in file_set and (repo / n).is_file()]
    parsed_targets: dict[str, set[str]] = {}

    for name in readme_names:
        raw = (repo / name).read_text(encoding="utf-8", errors="replace")
        clean = strip_code_spans(raw)
        targets: set[str] = set()
        for m in LINK_RE.finditer(clean):
            target = (m.group(1) or m.group(2) or "").strip().strip("<>")
            if not target or target.startswith("#"):
                continue
            if re.match(r"^(https?:|mailto:|file:|conversation:|sidecar:|data:)", target, re.IGNORECASE):
                continue
            rel_target = target.split("#", 1)[0].split("?", 1)[0]
            if not rel_target:
                continue
            targets.add(rel_target.replace("\\", "/").lstrip("./"))
            if not (repo / rel_target).exists():
                errs.append(f"{name}: broken relative link -> {rel_target}")
        parsed_targets[name] = targets

    if "README.md" in parsed_targets and "README_EN.md" in parsed_targets:
        if "README_EN.md" not in parsed_targets["README.md"]:
            warns.append("README.md does not link to README_EN.md")
        if "README.md" not in parsed_targets["README_EN.md"]:
            warns.append("README_EN.md does not link back to README.md")
    if "README.md" in parsed_targets and "README_ZH.md" in parsed_targets:
        if "README_ZH.md" not in parsed_targets["README.md"]:
            warns.append("README.md does not link to README_ZH.md")
        if "README.md" not in parsed_targets["README_ZH.md"]:
            warns.append("README_ZH.md does not link back to README.md")

    return errs, warns


def check_workflows(repo: Path, files: list[str]) -> tuple[list[str], list[str]]:
    errs: list[str] = []
    warns: list[str] = []
    wf_files = [f for f in files if f.startswith(".github/workflows/") and f.endswith((".yml", ".yaml"))]
    for rel in wf_files:
        p = repo / rel
        if not p.is_file():
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        if not re.search(r"^permissions\s*:", text, re.MULTILINE):
            warns.append(f"{rel}: missing explicit permissions: block")
        in_run = False
        run_indent = 0
        for lineno, line in enumerate(text.splitlines(), 1):
            stripped = line.lstrip()
            indent = len(line) - len(stripped)
            if re.match(r"^(-\s+)?run:\s*", stripped):
                in_run = True
                run_indent = indent
                if INPUT_INTERP_RE.search(line):
                    errs.append(f"{rel}:{lineno}: direct github.event.inputs.* interpolation in run: (use env:)")
                continue
            if in_run:
                if stripped and indent <= run_indent:
                    in_run = False
                elif INPUT_INTERP_RE.search(line):
                    errs.append(f"{rel}:{lineno}: direct github.event.inputs.* interpolation in run: (use env:)")
            if not in_run and FLOATING_ACTION_RE.search(line):
                warns.append(f"{rel}:{lineno}: floating GitHub Action tag (consider SHA pinning)")
    return errs, warns


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Audit a Git repository for leaks and public-release readiness.")
    parser.add_argument("repo", nargs="?", default=".", help="Path to Git repository (default: .)")
    parser.add_argument("--staged", action="store_true", help="Check staged files instead of tracked tree")
    parser.add_argument("--skip-history", action="store_true", help="Skip git log history scan")
    parser.add_argument("--strict-history", action="store_true", help="Fail on forbidden files in history even when tags exist")
    vis_group = parser.add_mutually_exclusive_group()
    vis_group.add_argument("--public", action="store_true", help="Force full public-release audit")
    vis_group.add_argument("--private", action="store_true", help="Force private-repo security audit (secrets only)")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    rc, top = run_git(repo, ["rev-parse", "--show-toplevel"])
    if rc != 0:
        print(f"[FAIL] Not a Git repository: {repo}")
        return 1
    repo = Path(top.strip())
    print(f"Auditing repository: {repo}")

    gh_info: dict | None = None
    if args.public:
        mode = "public"
        vis_note = "forced via --public"
        _, _, gh_info = detect_repo_visibility(repo)
    elif args.private:
        mode = "private"
        vis_note = "forced via --private"
    else:
        detected, vis_note, gh_info = detect_repo_visibility(repo)
        if detected == "private":
            mode = "private"
        elif detected == "public":
            mode = "public"
        elif args.staged:
            mode = "private"
            vis_note = f"{vis_note}; defaulting staged check to secrets-only (pass --public for full audit)"
        else:
            mode = "public"
            vis_note = f"{vis_note}; defaulting full-repo audit to public standard"

    print(f"[INFO] Mode: {mode} ({vis_note})")

    errors: list[str] = []
    warnings: list[str] = []

    # 1. Tracked / staged file list
    if args.staged:
        rc, out = run_git(repo, ["diff", "--cached", "--name-only", "--diff-filter=ACMR"])
    else:
        rc, out = run_git(repo, ["ls-files"])
    if rc != 0:
        print("[FAIL] Unable to list git files")
        return 1
    files = [line.strip() for line in out.splitlines() if line.strip()]

    path_checker = is_secret_file_path if mode == "private" else is_forbidden_path
    forbidden_hits: list[str] = []
    for rel in files:
        reason = path_checker(rel)
        if reason:
            forbidden_hits.append(f"{rel} ({reason})")
    if forbidden_hits:
        print(f"[FAIL] Forbidden files in {'staged' if args.staged else 'tracked'} tree ({len(forbidden_hits)}):")
        for h in forbidden_hits[:20]:
            print(f"       - {h}")
        errors.append(f"forbidden tracked files: {len(forbidden_hits)}")
    else:
        scope_label = "secret/keystore files" if mode == "private" else "forbidden scaffolding/secret files"
        print(f"[OK]   No {scope_label} in {'staged' if args.staged else 'tracked'} tree ({len(files)} files)")

    # 2. History scan (public mode only; WARN if already released/tagged unless --strict-history)
    if mode == "public" and not args.skip_history:
        rc_head, _ = run_git(repo, ["rev-parse", "--verify", "HEAD"])
        if rc_head == 0:
            _, tags_out = run_git(repo, ["tag", "--list"])
            has_tags = bool(tags_out.strip())
            _, hist_out = run_git(repo, ["log", "--branches", "--tags", "--name-only", "--pretty=format:"])
            hist_files = sorted({line.strip() for line in hist_out.splitlines() if line.strip()})
            hist_hits = [f"{p} ({r})" for p in hist_files if (r := is_forbidden_path(p))]
            if hist_hits:
                hist_secret_hits = [p for p in hist_files if is_secret_file_path(p)]
                if hist_secret_hits or args.strict_history or not has_tags:
                    print(f"[FAIL] Forbidden files found in branch/tag history ({len(hist_hits)}):")
                    for h in hist_hits[:20]:
                        print(f"       - {h}")
                    errors.append(f"forbidden files in history: {len(hist_hits)}")
                else:
                    print(f"[WARN] Legacy scaffolding found in git history of tagged repo ({len(hist_hits)}) — avoid history rewrite unless secrets leaked:")
                    for h in hist_hits[:10]:
                        print(f"       - {h}")
                    warnings.append(f"legacy scaffolding in history: {len(hist_hits)}")
            else:
                print("[OK]   Branch/tag history has no forbidden scaffolding/secret files")

            # Also scan historical added lines for high-confidence leaked secrets
            hist_secret_regex = (
                r"(sk-(ant-|proj-|svcacct-)?[A-Za-z0-9_-]{20,}"
                r"|AIza[0-9A-Za-z_-]{35}"
                r"|gh[pousr]_[A-Za-z0-9]{30,}"
                r"|github_pat_[A-Za-z0-9_]{30,}"
                r"|AKIA[0-9A-Z]{16}"
                r"|BEGIN (RSA |EC |OPENSSH |DSA )?PRIVATE KEY)"
            )
            rc_g, g_out = run_git(
                repo,
                ["log", "--branches", "--tags", "-G", hist_secret_regex, "--pretty=format:COMMIT:%h", "--name-only"],
            )
            hist_content_hits: list[str] = []
            if rc_g == 0 and g_out.strip():
                cand_commits: list[str] = []
                for ln in g_out.splitlines():
                    if ln.startswith("COMMIT:"):
                        cand_commits.append(ln.split(":", 1)[1].strip())
                for sha in cand_commits[:40]:
                    rc_p, diff_out = run_git(repo, ["show", "--no-color", "-U0", "--format=", sha])
                    if rc_p != 0:
                        continue
                    cur_file = ""
                    for dln in diff_out.splitlines():
                        if dln.startswith("+++ b/"):
                            cur_file = dln[6:].strip()
                            continue
                        if not dln.startswith("+") or dln.startswith("+++"):
                            continue
                        if cur_file.endswith(("check_public_repo.py", "export_public.py")) or Path(cur_file).suffix.lower() in TEXT_SKIP_EXTS:
                            continue
                        added = dln[1:]
                        for label, pat in SECRET_PATTERNS:
                            if pat.search(added):
                                hist_content_hits.append(f"{sha}:{cur_file} [{label}]")
            if hist_content_hits:
                print(f"[FAIL] Suspected secrets found in git commit history ({len(hist_content_hits)}):")
                for h in hist_content_hits[:20]:
                    print(f"       - {h}")
                errors.append(f"secrets in git history: {len(hist_content_hits)}")
            else:
                print("[OK]   Branch/tag commit history has no suspected leaked secrets")
        else:
            print("[OK]   No commits yet (history scan skipped)")

    # 3. Content scan (secrets always FAIL; local OS paths & internal doc wording WARN in public mode)
    privacy_patterns, real_users = build_privacy_patterns() if mode == "public" else ([], set())
    secret_hits: list[str] = []
    privacy_hits: list[str] = []
    internal_hits: list[str] = []
    for rel in files:
        if Path(rel).suffix.lower() in TEXT_SKIP_EXTS:
            continue
        if args.staged:
            raw = read_git_blob_bytes(repo, f":{rel}")
            if raw is None:
                continue
        else:
            p = repo / rel
            if not p.is_file():
                continue
            try:
                raw = p.read_bytes()
            except OSError:
                continue
        if len(raw) > 2 * 1024 * 1024 or b"\x00" in raw[:4096]:
            continue
        text = raw.decode("utf-8", errors="replace")
        is_doc_or_script = rel.endswith(".md") or rel.startswith("scripts/")
        for lineno, line in enumerate(text.splitlines(), 1):
            for label, pat in SECRET_PATTERNS:
                if pat.search(line):
                    secret_hits.append(f"{rel}:{lineno} [{label}]")
            for label, pat in privacy_patterns:
                m = pat.search(line)
                if m:
                    if label == "Windows absolute dev path" and is_placeholder_win_path(m.group(0), real_users):
                        continue
                    privacy_hits.append(f"{rel}:{lineno} [{label}]")
            if mode == "public" and not args.staged and is_doc_or_script:
                for label, pat in INTERNAL_DOC_PATTERNS:
                    if pat.search(line):
                        internal_hits.append(f"{rel}:{lineno} [{label}]")

    if secret_hits:
        print(f"[FAIL] Suspected secrets detected ({len(secret_hits)}):")
        for h in secret_hits[:20]:
            print(f"       - {h}")
        errors.append(f"suspected secrets: {len(secret_hits)}")
    else:
        print("[OK]   No suspected API keys or private keys in text files")

    if mode == "public":
        if privacy_hits:
            print(f"[WARN] Local machine path/username detected ({len(privacy_hits)}):")
            for h in privacy_hits[:10]:
                print(f"       - {h}")
            warnings.append(f"local privacy paths: {len(privacy_hits)}")
        else:
            print("[OK]   No local machine path or username leaks in text files")

        if internal_hits:
            print(f"[WARN] Internal collaboration wording in public docs/scripts ({len(internal_hits)}):")
            for h in internal_hits[:10]:
                print(f"       - {h}")
            warnings.append(f"internal wording in docs/scripts: {len(internal_hits)}")

        # 4. Storefront essentials (check full tracked + staged tree, not just staged diff)
        if args.staged:
            _, tracked_out = run_git(repo, ["ls-files"])
            _, deleted_out = run_git(repo, ["diff", "--cached", "--name-only", "--diff-filter=D"])
            tracked_set = {line.strip() for line in tracked_out.splitlines() if line.strip()}
            deleted_set = {line.strip() for line in deleted_out.splitlines() if line.strip()}
            file_set = (tracked_set - deleted_set) | set(files)
        else:
            file_set = set(files)

        readme_ok = "README.md" in file_set and (repo / "README.md").is_file() and (repo / "README.md").stat().st_size > 20
        license_ok = "LICENSE" in file_set and (repo / "LICENSE").is_file() and (repo / "LICENSE").stat().st_size > 20
        if not readme_ok:
            print("[FAIL] Missing tracked README.md at repository root")
            errors.append("missing README.md")
        else:
            print("[OK]   README.md present")

        license_family = None
        if not license_ok:
            print("[FAIL] Missing tracked LICENSE at repository root")
            errors.append("missing LICENSE")
        else:
            license_text = (repo / "LICENSE").read_text(encoding="utf-8", errors="replace")
            license_family = detect_license_family(license_text)
            print(f"[OK]   LICENSE present ({license_family or 'custom/unrecognized'})")

        # Check root and subpackage package.json manifests
        pkg_files = sorted(f for f in file_set if (f == "package.json" or f.endswith("/package.json")) and "node_modules/" not in f)
        for pkg_rel in pkg_files:
            pkg_path = repo / pkg_rel
            if not pkg_path.is_file():
                continue
            try:
                pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
                pkg_lic = str(pkg.get("license") or "").strip()
                if not pkg_lic:
                    warnings.append(f"{pkg_rel} has empty license field")
                    print(f"[WARN] {pkg_rel} has empty license field")
                elif license_family and license_family.lower() not in pkg_lic.lower():
                    print(f"[FAIL] License mismatch: LICENSE looks like {license_family}, but {pkg_rel} declares '{pkg_lic}'")
                    errors.append(f"{pkg_rel} license mismatch")
                else:
                    print(f"[OK]   {pkg_rel} license='{pkg_lic}' aligns with LICENSE")
            except Exception as exc:
                warnings.append(f"{pkg_rel} parse error: {exc}")

        if not args.staged:
            # README links & bilingual parity
            link_errs, link_warns = check_readme_links_and_parity(repo, file_set)
            for e in link_errs:
                print(f"[FAIL] {e}")
                errors.append(e)
            for w in link_warns:
                print(f"[WARN] {w}")
                warnings.append(w)

            # Workflow security & hygiene
            wf_errs, wf_warns = check_workflows(repo, files)
            for e in wf_errs:
                print(f"[FAIL] {e}")
                errors.append(e)
            for w in wf_warns[:10]:
                print(f"[WARN] {w}")
                warnings.append(w)
            if len(wf_warns) > 10:
                print(f"[WARN] ... and {len(wf_warns) - 10} more workflow hygiene warning(s)")
                warnings.append(f"workflow warnings overflow: {len(wf_warns) - 10}")

            # Oversized PNG assets in docs/ or website/assets/shots/
            for rel in files:
                if rel.lower().endswith(".png") and (rel.startswith("docs/") or rel.startswith("website/assets/")):
                    p = repo / rel
                    if p.is_file() and p.stat().st_size > PNG_WARN_BYTES:
                        kb = p.stat().st_size / 1024
                        print(f"[WARN] Large PNG asset ({kb:.0f} KB): {rel} (consider WebP)")
                        warnings.append(f"large PNG: {rel}")

        if gh_info is not None and gh_info.get("isPrivate") is False:
            desc = (gh_info.get("description") or "").strip()
            topics = gh_info.get("repositoryTopics") or []
            homepage = (gh_info.get("homepageUrl") or "").strip()
            if not desc:
                warnings.append("GitHub repository description is empty")
                print("[WARN] GitHub About description is empty (set via gh repo edit --description ...)")
            if not topics:
                warnings.append("GitHub repository topics are empty")
                print("[WARN] GitHub About topics are empty (set 5-8 topics via gh repo edit --add-topic ...)")
            if not homepage:
                warnings.append("GitHub homepageUrl is empty")
                print("[WARN] GitHub About homepageUrl is empty")
            if desc and topics and homepage:
                print(f"[OK]   GitHub About has description, homepageUrl and {len(topics)} topic(s)")

            if not args.staged and gh_info.get("nameWithOwner"):
                try:
                    sec_proc = subprocess.run(
                        ["gh", "api", f"repos/{gh_info['nameWithOwner']}", "--jq", ".security_and_analysis"],
                        cwd=str(repo),
                        capture_output=True,
                        text=True,
                        encoding="utf-8",
                        errors="replace",
                        timeout=8,
                    )
                    if sec_proc.returncode == 0 and sec_proc.stdout.strip():
                        sec = json.loads(sec_proc.stdout)
                        ss = (sec.get("secret_scanning") or {}).get("status")
                        pp = (sec.get("secret_scanning_push_protection") or {}).get("status")
                        du = (sec.get("dependabot_security_updates") or {}).get("status")
                        if ss == "disabled":
                            warnings.append("GitHub secret scanning disabled")
                            print("[WARN] GitHub secret_scanning is disabled")
                        if pp == "disabled":
                            warnings.append("GitHub secret scanning push protection disabled")
                            print("[WARN] GitHub secret_scanning_push_protection is disabled")
                        if du == "disabled":
                            warnings.append("GitHub dependabot security updates disabled")
                            print("[WARN] GitHub dependabot_security_updates is disabled")
                except Exception:
                    pass

        # 5. List tracked docs/ for semantic review
        doc_files = [f for f in files if f.startswith("docs/") or f.endswith(".cmd") or f.endswith(".bat")]
        if doc_files and not args.staged:
            print(f"[INFO] Review tracked docs/scripts for domain/school/personal notes ({len(doc_files)}):")
            for d in doc_files:
                print(f"       - {d}")

    if errors:
        print(f"\nSUMMARY: BLOCKED ({len(errors)} issue(s), {len(warnings)} warning(s))")
        return 1
    label = "PUBLIC RELEASE CHECK PASSED" if mode == "public" else "PRIVATE SECURITY CHECK PASSED"
    print(f"\nSUMMARY: {label} ({len(warnings)} warning(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
