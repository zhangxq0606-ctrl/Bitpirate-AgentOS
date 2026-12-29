#!/usr/bin/env python3
"""Verify ~/.agents shared config assets, hardlinks, directory links, and host wiring."""

from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import sys
from pathlib import Path

AGENTS_ROOT = Path.home() / ".agents"
IS_WINDOWS = platform.system() == "Windows"


def md5_bytes(data: bytes) -> str:
    return hashlib.md5(data).hexdigest().upper()


def read_utf8_no_bom(path: Path) -> tuple[bytes | None, str | None]:
    """Return raw bytes if file is valid UTF-8 without BOM, else (None, error)."""
    if not path.is_file():
        return None, "missing file"
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        return None, "contains UTF-8 BOM"
    try:
        raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        return None, f"invalid UTF-8: {exc}"
    return raw, None


def is_dir_link(path: Path) -> bool:
    if path.is_symlink():
        return True
    is_junction = getattr(os.path, "isjunction", None)
    return bool(is_junction and is_junction(path))


def rebuild_hardlink_cmd(source: Path, link: Path) -> str:
    if IS_WINDOWS:
        return (
            f"Remove-Item -LiteralPath '{link}' -ErrorAction Stop; "
            f"New-Item -ItemType HardLink -Path '{link}' -Target '{source}'"
        )
    return f"rm -f '{link}' && ln '{source}' '{link}'"


def check_hardlink_group(
    name: str,
    source: Path,
    links: list[tuple[Path, Path]],
    optional_source: bool = False,
) -> list[str]:
    """Check one source file and its registered hardlinks.

    `links` is a list of `(link_path, host_root_marker)` pairs. If `host_root_marker`
    does not exist on this machine, that link is skipped as inapplicable.
    """
    if not source.exists():
        if optional_source:
            print(f"[SKIP] {name}: platform-specific source absent ({source})")
            return []
        print(f"[FAIL] {name}: source missing ({source})")
        return [f"{name}: source missing"]

    src_bytes, src_err = read_utf8_no_bom(source)
    if src_err or src_bytes is None:
        print(f"[FAIL] {name}: source {src_err} ({source})")
        return [f"{name}: source {src_err}"]

    src_md5 = md5_bytes(src_bytes)
    errors: list[str] = []
    verified = 0
    skipped = 0

    for link_path, host_marker in links:
        if not host_marker.exists():
            skipped += 1
            continue
        if not link_path.exists():
            print(f"[FAIL] {name} -> {link_path}: missing link")
            print(f"       fix: {rebuild_hardlink_cmd(source, link_path)}")
            errors.append(f"{name} -> {link_path}: missing")
            continue

        link_bytes, link_err = read_utf8_no_bom(link_path)
        if link_err or link_bytes is None:
            print(f"[FAIL] {name} -> {link_path}: {link_err}")
            print(f"       fix: {rebuild_hardlink_cmd(source, link_path)}")
            errors.append(f"{name} -> {link_path}: {link_err}")
            continue

        same_hash = md5_bytes(link_bytes) == src_md5
        same_identity = os.path.samefile(source, link_path)
        if not same_hash or not same_identity:
            reason = "content mismatch" if not same_hash else "broken hardlink (different inode/FileID)"
            print(f"[FAIL] {name} -> {link_path}: {reason}")
            print(f"       fix: {rebuild_hardlink_cmd(source, link_path)}")
            errors.append(f"{name} -> {link_path}: {reason}")
            continue
        verified += 1

    if not errors:
        print(f"[OK]   {name}: {verified} link(s) verified, {skipped} skipped (md5={src_md5[:8]})")
    return errors


def check_dir_links() -> list[str]:
    source = AGENTS_ROOT / "skills" / "project-lifecycle"
    link = Path.home() / ".codex" / "skills" / "project-lifecycle"
    host_marker = Path.home() / ".codex"

    if not host_marker.exists():
        print(f"[SKIP] project-lifecycle dir link: {host_marker} absent")
        return []
    if not source.is_dir():
        print(f"[FAIL] project-lifecycle dir link: source missing ({source})")
        return ["project-lifecycle source missing"]
    if not link.exists() or not is_dir_link(link):
        print(f"[FAIL] project-lifecycle -> {link}: missing or not a directory link")
        return [f"project-lifecycle -> {link}: invalid dir link"]

    if Path(os.path.realpath(link)) != Path(os.path.realpath(source)):
        print(f"[FAIL] project-lifecycle -> {link}: points to {os.path.realpath(link)} instead of {source}")
        return ["project-lifecycle: wrong target"]

    src_skill = source / "SKILL.md"
    link_skill = link / "SKILL.md"
    if not link_skill.is_file() or not os.path.samefile(src_skill, link_skill):
        print(f"[FAIL] project-lifecycle -> {link}: cannot penetrate SKILL.md")
        return ["project-lifecycle: penetration check failed"]

    print(f"[OK]   project-lifecycle dir link -> {link}")
    return []


def check_readable_docs() -> list[str]:
    docs_dir = AGENTS_ROOT / "docs"
    docs = sorted(docs_dir.glob("*.md")) if docs_dir.is_dir() else []
    docs.append(AGENTS_ROOT / "scripts" / "check_public_repo.py")
    docs.append(AGENTS_ROOT / "scripts" / "check_dev_disk.py")
    errors: list[str] = []
    if not docs_dir.is_dir():
        print(f"[FAIL] docs directory missing ({docs_dir})")
        errors.append("docs directory missing")
    for doc in docs:
        raw, err = read_utf8_no_bom(doc)
        if err or raw is None or len(raw) == 0:
            msg = err or "empty file"
            print(f"[FAIL] doc {doc.name}: {msg}")
            errors.append(f"doc {doc.name}: {msg}")
        else:
            print(f"[OK]   doc {doc.name} ({len(raw)} bytes, UTF-8 no BOM)")
    return errors


def check_skills_frontmatter() -> list[str]:
    """Verify UTF-8 no BOM for all skills/**/*.md and YAML frontmatter hygiene for skills/*/SKILL.md."""
    skills_dir = AGENTS_ROOT / "skills"
    if not skills_dir.is_dir():
        print(f"[FAIL] skills directory missing ({skills_dir})")
        return ["skills directory missing"]

    errors: list[str] = []
    md_count = 0
    skill_count = 0

    for md in sorted(skills_dir.rglob("*.md")):
        raw, err = read_utf8_no_bom(md)
        rel = md.relative_to(AGENTS_ROOT)
        if err or raw is None or len(raw) == 0:
            msg = err or "empty file"
            print(f"[FAIL] skill doc {rel}: {msg}")
            errors.append(f"skill doc {rel}: {msg}")
            continue
        md_count += 1

        if md.name == "SKILL.md" and md.parent.parent == skills_dir:
            skill_count += 1
            text = raw.decode("utf-8")
            lines = text.splitlines()
            if not lines or lines[0].strip() != "---":
                print(f"[FAIL] {rel}: missing YAML frontmatter opening '---'")
                errors.append(f"{rel}: missing frontmatter")
                continue
            end_idx = None
            for idx in range(1, len(lines)):
                if lines[idx].strip() == "---":
                    end_idx = idx
                    break
            if end_idx is None:
                print(f"[FAIL] {rel}: unclosed YAML frontmatter")
                errors.append(f"{rel}: unclosed frontmatter")
                continue

            fm: dict[str, str] = {}
            for fm_line in lines[1:end_idx]:
                stripped = fm_line.strip()
                if not stripped or stripped.startswith("#") or ":" not in fm_line:
                    continue
                key, val = fm_line.split(":", 1)
                fm[key.strip()] = val.strip()

            for req in ("name", "description"):
                val = fm.get(req, "")
                if not val or val in ('""', "''"):
                    print(f"[FAIL] {rel}: frontmatter missing '{req}'")
                    errors.append(f"{rel}: missing {req}")

            desc = fm.get("description", "")
            if desc:
                quoted = (desc.startswith('"') and desc.endswith('"')) or (
                    desc.startswith("'") and desc.endswith("'")
                )
                if not quoted and ": " in desc:
                    print(f"[FAIL] {rel}: unquoted description contains ': ' (wrap in double quotes)")
                    errors.append(f"{rel}: unquoted colon-space in description")

    if not errors:
        print(f"[OK]   skills frontmatter & encoding: {skill_count} SKILL.md / {md_count} md file(s) verified")
    return errors


def check_agents_pointers() -> list[str]:
    """Verify ~/.agents/(docs|skills|scripts)/... references across AGENTS.md, docs/, and skills/ exist."""
    files_to_scan: list[Path] = []
    agents_md = AGENTS_ROOT / "AGENTS.md"
    if agents_md.is_file():
        files_to_scan.append(agents_md)
    docs_dir = AGENTS_ROOT / "docs"
    if docs_dir.is_dir():
        files_to_scan.extend(sorted(docs_dir.glob("*.md")))
    skills_dir = AGENTS_ROOT / "skills"
    if skills_dir.is_dir():
        for md in sorted(skills_dir.rglob("*.md")):
            if "assets" not in md.parts:
                files_to_scan.append(md)

    pointer_re = re.compile(r"~/.agents/((?:docs|skills|scripts)/[^\s,;；。，（）\(\)\"'<>`]+)")
    errors: list[str] = []
    checked = 0
    for src in files_to_scan:
        text = src.read_text(encoding="utf-8", errors="replace")
        for rel in sorted(set(pointer_re.findall(text))):
            if rel.endswith("/"):
                continue
            checked += 1
            target = AGENTS_ROOT / rel
            if not target.exists():
                src_rel = src.relative_to(AGENTS_ROOT)
                print(f"[FAIL] broken pointer in {src_rel}: ~/.agents/{rel}")
                errors.append(f"broken pointer in {src_rel}: ~/.agents/{rel}")
    if not errors:
        print(f"[OK]   markdown pointers: {checked} reference(s) across {len(files_to_scan)} file(s) verified")
    return errors


def check_host_wiring() -> list[str]:
    """Check host-specific config traps documented in 硬链接维护指南.md."""
    errors: list[str] = []
    home = Path.home()

    # Antigravity skills.json & duplicate rules guard
    gemini_dir = home / ".gemini"
    if gemini_dir.exists():
        for dup in (gemini_dir / "config" / "GEMINI.md", gemini_dir / "config" / "AGENTS.md"):
            if dup.exists():
                print(f"[FAIL] duplicate Antigravity rule file exists: {dup}")
                errors.append(f"duplicate rule file: {dup}")

        skills_json = gemini_dir / "config" / "skills.json"
        if not skills_json.is_file():
            print(f"[FAIL] Antigravity skills.json missing: {skills_json}")
            errors.append("Antigravity skills.json missing")
        else:
            try:
                data = json.loads(skills_json.read_text(encoding="utf-8"))
                entries = data.get("entries", [])
                expected = os.path.realpath(AGENTS_ROOT / "skills")
                matched = any(
                    isinstance(e, dict)
                    and isinstance(e.get("path"), str)
                    and os.path.realpath(Path(e["path"]).expanduser()) == expected
                    for e in entries
                )
                if matched:
                    print("[OK]   Antigravity skills.json points to ~/.agents/skills")
                else:
                    print(f"[FAIL] Antigravity skills.json does not point to {expected}")
                    errors.append("Antigravity skills.json wrong target")
            except (json.JSONDecodeError, OSError) as exc:
                print(f"[FAIL] Antigravity skills.json unreadable: {exc}")
                errors.append(f"Antigravity skills.json error: {exc}")

    # Codex native discovery duplicate guard (allow project-lifecycle dir link & disabled git-commit)
    codex_skills = home / ".codex" / "skills"
    agents_skills = AGENTS_ROOT / "skills"
    if codex_skills.is_dir() and agents_skills.is_dir():
        for entry in codex_skills.iterdir():
            if entry.name in (".system", "project-lifecycle", "git-commit"):
                continue
            if entry.is_dir() and (agents_skills / entry.name / "SKILL.md").is_file() and (entry / "SKILL.md").exists():
                print(f"[FAIL] duplicate codex skill exists (codex reads ~/.agents/skills natively): {entry / 'SKILL.md'}")
                errors.append(f"duplicate codex skill: {entry / 'SKILL.md'}")

    return errors


def check_t3_antigravity_copies() -> list[str]:
    """Verify T3-managed Antigravity GEMINI.md copies match ~/.agents/AGENTS.md content."""
    t3_ag_root = Path.home() / ".t3" / "userdata" / "providers" / "antigravity"
    if not t3_ag_root.is_dir():
        print(f"[SKIP] T3 Antigravity copies: {t3_ag_root} absent")
        return []

    source = AGENTS_ROOT / "AGENTS.md"
    src_bytes, src_err = read_utf8_no_bom(source)
    if src_err or src_bytes is None:
        return []
    src_md5 = md5_bytes(src_bytes)

    copies = sorted(t3_ag_root.glob("*/GEMINI.md"))
    if not copies:
        print(f"[SKIP] T3 Antigravity copies: no instance GEMINI.md found")
        return []

    errors: list[str] = []
    matched = 0
    for copy_path in copies:
        copy_bytes, copy_err = read_utf8_no_bom(copy_path)
        if copy_err or copy_bytes is None:
            print(f"[FAIL] T3 copy {copy_path}: {copy_err}")
            errors.append(f"T3 copy {copy_path}: {copy_err}")
            continue
        if md5_bytes(copy_bytes) != src_md5:
            inst = copy_path.parent.name[:12]
            print(f"[FAIL] T3 copy ({inst}.../GEMINI.md): content out of sync with AGENTS.md")
            if IS_WINDOWS:
                print(f"       fix: Copy-Item -LiteralPath '{source}' -Destination '{copy_path}' -Force")
            else:
                print(f"       fix: cp '{source}' '{copy_path}'")
            errors.append(f"T3 copy {inst}: content mismatch")
            continue
        matched += 1

    if not errors:
        print(f"[OK]   T3 Antigravity copies: {matched} instance(s) match AGENTS.md (md5={src_md5[:8]})")
    return errors


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    home = Path.home()
    errors: list[str] = []

    errors.extend(
        check_hardlink_group(
            "AGENTS.md",
            AGENTS_ROOT / "AGENTS.md",
            [
                (home / ".codex" / "AGENTS.md", home / ".codex"),
                (home / ".zcode" / "AGENTS.md", home / ".zcode"),
                (home / ".config" / "opencode" / "AGENTS.md", home / ".config" / "opencode"),
                (home / ".trae-cn" / "user_rules" / "AGENTS.md", home / ".trae-cn"),
                (home / ".gemini" / "GEMINI.md", home / ".gemini"),
            ],
        )
    )
    errors.extend(
        check_hardlink_group(
            "git-commit",
            AGENTS_ROOT / "skills" / "git-commit" / "SKILL.md",
            [
                (home / ".trae-cn" / "skills" / "git-commit" / "SKILL.md", home / ".trae-cn"),
            ],
        )
    )

    errors.extend(check_dir_links())
    errors.extend(check_readable_docs())
    errors.extend(check_skills_frontmatter())
    errors.extend(check_agents_pointers())
    errors.extend(check_host_wiring())
    errors.extend(check_t3_antigravity_copies())

    if errors:
        print(f"\nSUMMARY: FAILED ({len(errors)} issue(s))")
        return 1
    print("\nSUMMARY: ALL CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
