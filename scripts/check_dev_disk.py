#!/usr/bin/env python3
"""Read-only disk usage scanner for development caches, Rust targets, and large .tmp dirs.

Never deletes, moves, or modifies any file or directory.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path

CACHE_DIR_NAMES = {
    "node_modules",
    "dist",
    "dist-website",
    ".next",
    ".nuxt",
    ".turbo",
    ".wrangler",
    ".vite",
    ".parcel-cache",
    "__pycache__",
    ".pytest_cache",
    ".ruff_cache",
    ".mypy_cache",
    ".cache",
}

SANDBOX_HINT_NAMES = {
    "node_modules",
    "npm",
    ".cache",
    ".local",
    "AppData",
    "Microsoft",
    ".venv",
    "venv",
}

SKIP_WALK_NAMES = {
    ".git",
    ".hg",
    ".svn",
}

DATA_WARN_NAMES = {"data"}


@dataclass
class Finding:
    tier: str
    kind: str
    path: str
    project: str
    size_bytes: int
    size_gb: float
    idle_days: int
    action: str = ""
    note: str = ""


def dir_stats(path: Path) -> tuple[int, float]:
    """Return (total_bytes, latest_mtime) without following symlinks/junctions."""
    total = 0
    latest_mtime = 0.0
    try:
        st = os.lstat(path)
        latest_mtime = st.st_mtime
    except OSError:
        return 0, 0.0

    if not os.path.isdir(path) or os.path.islink(path):
        return st.st_size if os.path.isfile(path) else 0, latest_mtime

    stack = [str(path)]
    while stack:
        current = stack.pop()
        try:
            with os.scandir(current) as it:
                for entry in it:
                    try:
                        if entry.is_symlink():
                            continue
                        is_junction = getattr(entry, "is_junction", None)
                        if is_junction and is_junction():
                            continue
                        if entry.is_dir(follow_symlinks=False):
                            stack.append(entry.path)
                        elif entry.is_file(follow_symlinks=False):
                            est = entry.stat(follow_symlinks=False)
                            total += est.st_size
                            if est.st_mtime > latest_mtime:
                                latest_mtime = est.st_mtime
                    except OSError:
                        continue
        except OSError:
            continue
    return total, latest_mtime


def is_link_or_junction(path: Path) -> bool:
    if path.is_symlink():
        return True
    is_junction = getattr(os.path, "isjunction", None)
    return bool(is_junction and is_junction(path))


def format_idle_days(mtime: float, now: float) -> int:
    if mtime <= 0:
        return -1
    return max(0, int((now - mtime) // 86400))


def inspect_rust_target(target_path: Path) -> tuple[str, int]:
    parts: list[str] = []
    max_inc_bytes = 0
    for prof in ("debug", "release", "preview"):
        prof_dir = target_path / prof
        if prof_dir.is_dir() and not is_link_or_junction(prof_dir):
            sz, _ = dir_stats(prof_dir)
            if sz >= 50 * 1024 * 1024:
                extra = []
                inc = prof_dir / "incremental"
                if inc.is_dir():
                    inc_sz, _ = dir_stats(inc)
                    if inc_sz > max_inc_bytes:
                        max_inc_bytes = inc_sz
                    if inc_sz >= 100 * 1024 * 1024:
                        extra.append(f"incremental {inc_sz / 1024**3:.2f}GB")
                detail = f" ({', '.join(extra)})" if extra else ""
                parts.append(f"{prof} {sz / 1024**3:.2f}GB{detail}")
    return "; ".join(parts), max_inc_bytes


def rust_target_action(idle_days: int, max_inc_bytes: int) -> str:
    if idle_days >= 30:
        return "冷置可整清"
    if max_inc_bytes >= 300 * 1024 * 1024:
        return "保热留依赖，可先剪 incremental"
    return "活跃热缓存，建议保留"


def has_cargo_sibling(dir_path: Path) -> bool:
    return (dir_path.parent / "Cargo.toml").is_file()


def detect_sandbox_hint(subdir: Path) -> str:
    try:
        names = {e.name for e in os.scandir(subdir)}
    except OSError:
        return ""
    hits = sorted(names & SANDBOX_HINT_NAMES)
    if hits:
        return f"含疑似环境/依赖副本: {', '.join(hits[:4])}"
    # Check one level deeper for nested test sandboxes like .tmp/r4/<sandbox>/npm
    deep_hits: list[str] = []
    try:
        for entry in os.scandir(subdir):
            if entry.is_dir(follow_symlinks=False) and not is_link_or_junction(Path(entry.path)):
                try:
                    sub_names = {c.name for c in os.scandir(entry.path)}
                    if sub_names & SANDBOX_HINT_NAMES:
                        deep_hits.append(entry.name)
                except OSError:
                    continue
    except OSError:
        pass
    if deep_hits:
        shown = ", ".join(deep_hits[:3])
        more = f" 等{len(deep_hits)}处" if len(deep_hits) > 3 else ""
        return f"子目录含重型沙盒: {shown}{more}"
    return ""


def scan_project(project_dir: Path, min_bytes: int, now: float) -> tuple[list[Finding], list[str]]:
    findings: list[Finding] = []
    hints: list[str] = []
    rust_targets: list[Path] = []
    max_depth = 3

    stack: list[tuple[Path, int]] = [(project_dir, 0)]
    while stack:
        current, depth = stack.pop()
        if depth > max_depth:
            continue
        try:
            entries = list(os.scandir(current))
        except OSError:
            continue

        for entry in entries:
            name = entry.name
            epath = Path(entry.path)
            if name in SKIP_WALK_NAMES or is_link_or_junction(epath):
                continue
            try:
                if not entry.is_dir(follow_symlinks=False):
                    continue
            except OSError:
                continue

            # Rust target/
            if name == "target" and has_cargo_sibling(epath):
                rust_targets.append(epath)
                sz, mtime = dir_stats(epath)
                if sz >= min_bytes:
                    note, max_inc = inspect_rust_target(epath)
                    idle = format_idle_days(mtime, now)
                    findings.append(
                        Finding(
                            tier="B",
                            kind="rust-target",
                            path=str(epath),
                            project=project_dir.name,
                            size_bytes=sz,
                            size_gb=round(sz / 1024**3, 3),
                            idle_days=idle,
                            action=rust_target_action(idle, max_inc),
                            note=note,
                        )
                    )
                continue

            # .tmp/ inspect per immediate child (keep container itself protected)
            if name == ".tmp" and depth == 0:
                try:
                    tmp_children = list(os.scandir(epath))
                except OSError:
                    continue
                for child in tmp_children:
                    cpath = Path(child.path)
                    if is_link_or_junction(cpath):
                        continue
                    sz, mtime = dir_stats(cpath)
                    if sz >= min_bytes:
                        hint = detect_sandbox_hint(cpath) if child.is_dir(follow_symlinks=False) else ""
                        findings.append(
                            Finding(
                                tier="B",
                                kind="tmp-heavy",
                                path=str(cpath),
                                project=project_dir.name,
                                size_bytes=sz,
                                size_gb=round(sz / 1024**3, 3),
                                idle_days=format_idle_days(mtime, now),
                                action="保顶层轻证据，只清重子目录",
                                note=hint or "大体积临时目录（保留轻证据后可列入待清）",
                            )
                        )
                continue

            # Other heavy caches
            if name in CACHE_DIR_NAMES or (name.startswith("dist-") and depth == 0):
                sz, mtime = dir_stats(epath)
                if sz >= min_bytes:
                    idle = format_idle_days(mtime, now)
                    findings.append(
                        Finding(
                            tier="B",
                            kind="build-cache",
                            path=str(epath),
                            project=project_dir.name,
                            size_bytes=sz,
                            size_gb=round(sz / 1024**3, 3),
                            idle_days=idle,
                            action="冷置可清" if idle >= 30 else "活跃建议保留",
                            note="可再生构建/依赖缓存",
                        )
                    )
                continue

            # Warn about large runtime data/ (Tier D) so it is never confused with cache
            if name in DATA_WARN_NAMES and depth == 0:
                sz, mtime = dir_stats(epath)
                if sz >= min_bytes:
                    findings.append(
                        Finding(
                            tier="D",
                            kind="runtime-data",
                            path=str(epath),
                            project=project_dir.name,
                            size_bytes=sz,
                            size_gb=round(sz / 1024**3, 3),
                            idle_days=format_idle_days(mtime, now),
                            action="永不自动删",
                            note="本地运行数据/数据库，永不自动删",
                        )
                    )
                continue

            # Skip descending into .archive / goals (Tier D historical)
            if name in {".archive", "goals"} and depth == 0:
                continue

            if depth + 1 <= max_depth:
                stack.append((epath, depth + 1))

    if len(rust_targets) >= 2:
        joined = ", ".join(str(p.relative_to(project_dir)) for p in sorted(rust_targets))
        dup_paths = {str(p) for p in rust_targets}
        for f in findings:
            if f.path in dup_paths and f.idle_days < 30:
                f.action = f"同仓重复({f.action})"
        hints.append(
            f"[{project_dir.name}] 同仓存在 {len(rust_targets)} 个独立 Rust target ({joined})，可保留主力、评估合并根 Cargo workspace 或共享 CARGO_TARGET_DIR。"
        )
    return findings, hints


def scan_global_caches(min_bytes: int, now: float) -> list[Finding]:
    home = Path.home()
    candidates: list[tuple[str, Path, str]] = [
        ("cargo-home", home / ".cargo", "Rust 全局依赖与工具缓存"),
        ("rustup-home", home / ".rustup", "Rust 工具链"),
        ("dot-cache", home / ".cache", "通用工具缓存"),
    ]
    local_app = os.environ.get("LOCALAPPDATA")
    if local_app:
        la = Path(local_app)
        candidates.extend(
            [
                ("npm-cache", la / "npm-cache", "npm 全局缓存"),
                ("pnpm", la / "pnpm", "pnpm 存储/缓存"),
                ("pip-cache", la / "pip" / "Cache", "pip 下载缓存"),
                ("uv-cache", la / "uv" / "cache", "uv 下载缓存"),
            ]
        )
    global_actions = {
        "uv-cache": "无进程占用时跑 uv cache prune",
        "cargo-home": "建议保留（全局底座）",
        "rustup-home": "建议保留（工具链）",
    }
    findings: list[Finding] = []
    for kind, path, note in candidates:
        if path.is_dir() and not is_link_or_junction(path):
            sz, mtime = dir_stats(path)
            if sz >= min_bytes:
                findings.append(
                    Finding(
                        tier="C",
                        kind=kind,
                        path=str(path),
                        project="(global)",
                        size_bytes=sz,
                        size_gb=round(sz / 1024**3, 3),
                        idle_days=format_idle_days(mtime, now),
                        action=global_actions.get(kind, "盘紧时再按需清理"),
                        note=note,
                    )
                )
    return findings


def drive_summary(paths: list[Path]) -> list[dict[str, object]]:
    seen: set[str] = set()
    rows: list[dict[str, object]] = []
    for p in paths:
        anchor = p.resolve().anchor or str(p)
        key = anchor.upper()
        if key in seen:
            continue
        seen.add(key)
        try:
            usage = shutil.disk_usage(anchor)
        except OSError:
            continue
        free_gb = usage.free / 1024**3
        total_gb = usage.total / 1024**3
        free_pct = (usage.free / usage.total * 100.0) if usage.total else 0.0
        rows.append(
            {
                "drive": anchor,
                "free_gb": round(free_gb, 1),
                "total_gb": round(total_gb, 1),
                "free_pct": round(free_pct, 1),
                "low": free_gb < 30.0 or free_pct < 20.0,
            }
        )
    return rows


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(
        description="只读扫描开发目录中的重缓存、Rust target、大 .tmp 沙盒与全局基座缓存（绝不删除任何文件）。"
    )
    parser.add_argument(
        "paths",
        nargs="*",
        default=["."],
        help="要扫描的项目目录或父目录（默认当前目录）",
    )
    parser.add_argument(
        "--scan-children",
        action="store_true",
        help="将传入路径视为多项目父目录，逐个扫描其一级子目录",
    )
    parser.add_argument(
        "--include-global",
        action="store_true",
        help="同时体检常见全局缓存（C 类）",
    )
    parser.add_argument(
        "--min-mb",
        type=float,
        default=100.0,
        help="最小展示阈值 MB（默认 100）",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=30,
        help="最多展示条目数（默认 30）",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="输出 JSON 格式结果",
    )
    args = parser.parse_args()

    now = time.time()
    min_bytes = int(max(0.0, args.min_mb) * 1024 * 1024)

    raw_paths = [Path(p).expanduser() for p in args.paths]
    project_dirs: list[Path] = []
    for p in raw_paths:
        if not p.is_dir():
            print(f"[SKIP] 路径不存在或非目录: {p}", file=sys.stderr)
            continue
        if args.scan_children:
            try:
                for entry in sorted(os.scandir(p), key=lambda e: e.name.lower()):
                    ep = Path(entry.path)
                    if entry.name in SKIP_WALK_NAMES or entry.name == ".tmp":
                        continue
                    if entry.is_dir(follow_symlinks=False) and not is_link_or_junction(ep):
                        project_dirs.append(ep)
            except OSError:
                continue
        else:
            project_dirs.append(p)

    findings: list[Finding] = []
    hints: list[str] = []
    for pd in project_dirs:
        pf, ph = scan_project(pd, min_bytes, now)
        findings.extend(pf)
        hints.extend(ph)

    global_findings: list[Finding] = []
    if args.include_global:
        global_findings = scan_global_caches(min_bytes, now)
        findings.extend(global_findings)

    findings.sort(key=lambda f: f.size_bytes, reverse=True)
    drive_paths = list(project_dirs or raw_paths) + [Path(f.path) for f in global_findings]
    drives = drive_summary(drive_paths)
    tier_b_bytes = sum(f.size_bytes for f in findings if f.tier == "B")
    tier_c_bytes = sum(f.size_bytes for f in findings if f.tier == "C")
    tier_d_bytes = sum(f.size_bytes for f in findings if f.tier == "D")

    shown = findings[: max(1, args.top)]
    if args.json:
        print(
            json.dumps(
                {
                    "read_only": True,
                    "drives": drives,
                    "summary_gb": {
                        "tier_b_reclaimable": round(tier_b_bytes / 1024**3, 3),
                        "tier_c_global": round(tier_c_bytes / 1024**3, 3),
                        "tier_d_protected": round(tier_d_bytes / 1024**3, 3),
                    },
                    "hints": hints,
                    "findings": [asdict(f) for f in shown],
                    "total_findings": len(findings),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    print("=== 磁盘余量 ===")
    for d in drives:
        flag = " [偏紧]" if d["low"] else ""
        print(f"  {d['drive']}  可用 {d['free_gb']:.1f} GB / 总计 {d['total_gb']:.1f} GB ({d['free_pct']:.1f}%){flag}")

    print(
        f"\n=== 体检汇总（只读，未删除任何文件；阈值 >= {args.min_mb:g} MB）===\n"
        f"  B 类（可再生重缓存/大沙盒）: {tier_b_bytes / 1024**3:.2f} GB\n"
        f"  C 类（全局基座，按需）     : {tier_c_bytes / 1024**3:.2f} GB\n"
        f"  D 类（运行数据，禁自动删） : {tier_d_bytes / 1024**3:.2f} GB"
    )

    if shown:
        print(f"\n=== 命中项（前 {len(shown)} / {len(findings)}）===")
        for f in shown:
            idle = f"闲置 {f.idle_days}d" if f.idle_days >= 0 else "时间未知"
            act = f" | 建议: {f.action}" if f.action else ""
            note = f" | {f.note}" if f.note else ""
            print(f"  [{f.tier}] {f.size_gb:6.2f} GB | {idle:7s} | {f.kind:12s} | {f.path}{act}{note}")
    else:
        print("\n未发现超过阈值的命中项。")

    if hints:
        print("\n=== 源头减重提醒 ===")
        for h in hints:
            print(f"  - {h}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
