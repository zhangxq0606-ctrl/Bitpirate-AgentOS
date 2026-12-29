from __future__ import annotations

import argparse
import re
from datetime import date
from pathlib import Path


ALLOWED_LIFECYCLES = {
    "bootstrap",
    "foundation-planning",
    "foundation-goal",
    "normal-development",
    "evolution-goal",
}
ALLOWED_WORK_STATUSES = {"active", "paused", "blocked"}
ALLOWED_FOUNDATIONS = {"pending", "complete"}
GOAL_STATUSES = {
    "planned", "active", "machine-verified", "awaiting-acceptance",
    "blocked", "complete", "closed", "superseded",
}
TERMINAL_STATUSES = {"complete", "closed", "superseded"}
PLAN_STATUSES = {"planned", "active", "complete", "closed", "superseded"}
NULL_VALUES = {None, "", "null"}


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 4)
    if end < 0:
        return {}
    values: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            values[key.strip()] = value.strip().strip('"\'')
    return values


def local_links(text: str) -> list[str]:
    links = re.findall(r"\[[^\]]+\]\(([^)]+)\)", text)
    return [
        link.split("#", 1)[0]
        for link in links
        if link and not re.match(r"^[a-z]+://|^#", link)
    ]


def valid_date(value: str | None) -> bool:
    if not value or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        return False
    try:
        date.fromisoformat(value)
    except ValueError:
        return False
    return True


def goal_file(root: Path, value: str, errors: list[str], field: str) -> Path | None:
    path = (root / value).resolve()
    if not path.is_relative_to((root / "goals").resolve()):
        errors.append(f"{field} must point inside the project's goals directory: {value}")
        return None
    if not path.is_file():
        errors.append(f"{field} target does not exist: {value}")
        return None
    return path


def validate_plan(path: Path, kind: str, errors: list[str]) -> dict[str, str]:
    state = frontmatter(read_text(path))
    # Legacy foundation plans may omit type; an evolution plan must identify itself.
    if state.get("type", "foundation") != kind:
        errors.append(f"plan type must be {kind}: {path.name}")
    status = state.get("status")
    if status not in PLAN_STATUSES:
        errors.append(f"invalid plan status: {path.name}: {status!r}")
    if kind == "foundation" and status in {"closed", "superseded"}:
        errors.append(f"foundation plan cannot close without completion: {path.name}")
    if status in {"closed", "superseded"} and state.get("closure_reason") in NULL_VALUES:
        errors.append(f"closed or superseded plan requires closure_reason: {path.name}")
    return state


def validate(root: Path, documents: dict[str, str]) -> list[str]:
    errors: list[str] = []
    root = root.resolve()
    paths = {role: root / relative for role, relative in documents.items()}

    for role, path in paths.items():
        if not path.is_file():
            errors.append(f"missing {role} fact source: {path.relative_to(root)}")

    if errors:
        return errors

    progress_path = paths["progress"]
    state = frontmatter(read_text(progress_path))
    lifecycle = state.get("lifecycle")
    foundation = state.get("foundation")
    active_goal = state.get("active_goal")
    work_status = state.get("work_status")
    last_verified = state.get("last_verified")

    for field in ("lifecycle", "foundation", "active_goal", "work_status", "last_verified"):
        if field not in state:
            errors.append(f"missing {field}")
    if lifecycle not in ALLOWED_LIFECYCLES:
        errors.append(f"invalid lifecycle: {lifecycle!r}")
    if work_status not in ALLOWED_WORK_STATUSES:
        errors.append(f"invalid work_status: {work_status!r}")
    if foundation not in ALLOWED_FOUNDATIONS:
        errors.append(f"invalid foundation: {foundation!r}")
    elif lifecycle in {"bootstrap", "foundation-planning", "foundation-goal"} and foundation != "pending":
        errors.append(f"{lifecycle} requires foundation: pending")
    elif lifecycle in {"normal-development", "evolution-goal"} and foundation != "complete":
        errors.append(f"{lifecycle} requires foundation: complete")
    if "last_verified" in state and not valid_date(last_verified):
        errors.append(f"invalid last_verified date: {last_verified!r}")

    plan_path = root / "goals" / "PLAN.md"
    if lifecycle in {"foundation-planning", "foundation-goal"} and not plan_path.is_file():
        errors.append("foundation state requires goals/PLAN.md")

    related_paths = set(paths.values())
    plan_state = frontmatter(read_text(plan_path)) if plan_path.is_file() else {}
    if plan_path.is_file():
        kind = plan_state.get("type", "foundation")
        if kind not in {"foundation", "evolution"}:
            errors.append(f"invalid plan type: {kind!r}")
        else:
            plan_state = validate_plan(plan_path, kind, errors)
        related_paths.add(plan_path)
        if lifecycle in {"foundation-planning", "foundation-goal"}:
            if kind != "foundation" or plan_state.get("status") not in {"planned", "active"}:
                errors.append("foundation state requires an open foundation plan")
        elif lifecycle == "normal-development" and plan_state.get("status") not in TERMINAL_STATUSES:
            errors.append("normal-development requires a closed goals/PLAN.md when it exists")
        elif lifecycle == "bootstrap":
            errors.append("bootstrap must not contain a goals/PLAN.md; resolve existing Goal state first")

    executing_goal = lifecycle in {"foundation-goal", "evolution-goal"}
    if executing_goal and active_goal in NULL_VALUES:
        errors.append(f"{lifecycle} requires an active_goal")
    elif lifecycle in {"bootstrap", "foundation-planning", "normal-development"} and active_goal not in NULL_VALUES:
        errors.append(f"{lifecycle} requires active_goal: null")

    goal_path = None
    goal_state: dict[str, str] = {}
    if active_goal not in NULL_VALUES:
        goal_path = goal_file(root, active_goal, errors, "active_goal")
        if goal_path:
            related_paths.add(goal_path)
            goal_state = frontmatter(read_text(goal_path))
            status = goal_state.get("status")
            if status not in GOAL_STATUSES or status in TERMINAL_STATUSES:
                errors.append(f"active_goal requires a non-terminal Goal status: {status!r}")

    active_plan = None
    plan_value = goal_state.get("plan")
    if plan_value not in NULL_VALUES:
        active_plan = goal_file(root, plan_value, errors, "plan")
        if active_plan:
            kind = "foundation" if lifecycle == "foundation-goal" else "evolution"
            linked_state = validate_plan(active_plan, kind, errors)
            related_paths.add(active_plan)
            if linked_state.get("status") not in {"planned", "active"}:
                errors.append("active Goal requires an open plan when linked")
            if lifecycle == "foundation-goal" and active_plan != plan_path.resolve():
                errors.append("foundation Goal plan must be goals/PLAN.md")
    elif lifecycle == "evolution-goal" and plan_state.get("type") == "evolution" and plan_state.get("status") not in TERMINAL_STATUSES:
        # Existing projects used the fixed path before Goal records had a plan field.
        if "plan" not in goal_state and goal_path:
            active_plan = plan_path.resolve()
        else:
            errors.append("open legacy evolution plan must be linked from active_goal")

    if lifecycle == "evolution-goal" and plan_state and plan_state.get("type", "foundation") == "foundation" and plan_state.get("status") != "complete":
        errors.append("evolution-goal requires the existing foundation plan to be complete")
    if lifecycle == "evolution-goal" and active_plan and active_plan != plan_path.resolve() and plan_state.get("type") == "evolution" and plan_state.get("status") not in TERMINAL_STATUSES:
        errors.append("a second open evolution plan exists at goals/PLAN.md")

    for path in sorted(related_paths):
        text = read_text(path)
        if re.search(r"\{\{[^}]+\}\}", text):
            errors.append(f"unresolved template placeholder: {path.relative_to(root)}")
        for link in local_links(text):
            candidate = (path.parent / link).resolve()
            if not candidate.exists():
                errors.append(f"broken local link in {path.relative_to(root)}: {link}")

    return errors


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate project lifecycle facts")
    parser.add_argument("project_root", type=Path)
    parser.add_argument("--product", default="PROJECT.md")
    parser.add_argument("--architecture", default="ARCHITECTURE.md")
    parser.add_argument("--progress", default="PROGRESS.md")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = args.project_root.resolve()
    if not root.is_dir():
        print(f"project root does not exist: {root}")
        return 2

    documents = {
        "project-agent": "AGENTS.md",
        "product": args.product,
        "architecture": args.architecture,
        "progress": args.progress,
    }
    errors = validate(root, documents)
    if errors:
        print("project scaffold: FAIL")
        for error in errors:
            print(f"- {error}")
        return 1
    print("project scaffold: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
