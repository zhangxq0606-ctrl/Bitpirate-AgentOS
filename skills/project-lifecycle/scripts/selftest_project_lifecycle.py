from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from validate_project_scaffold import validate


DOCUMENTS = {
    "project-agent": "AGENTS.md",
    "product": "PROJECT.md",
    "architecture": "ARCHITECTURE.md",
    "progress": "PROGRESS.md",
}


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def metadata(values: dict[str, str], body: str = "") -> str:
    return "---\n" + "".join(f"{key}: {value}\n" for key, value in values.items()) + "---\n" + body


class LifecycleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="project-lifecycle-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.documents = DOCUMENTS.copy()

    def base(self, lifecycle: str = "normal-development", **overrides: str) -> None:
        for role in ("project-agent", "product", "architecture"):
            write(self.root / self.documents[role], f"# {role}\n")
        self.state = {
            "lifecycle": lifecycle,
            "foundation": "pending" if lifecycle in {"bootstrap", "foundation-planning", "foundation-goal"} else "complete",
            "active_goal": "null",
            "work_status": "active",
            "last_verified": "2026-10-24",
        }
        self.state.update(overrides)
        self.save_state()

    def save_state(self) -> None:
        write(self.root / self.documents["progress"], metadata(self.state, "# Progress\n"))

    def plan(self, name: str = "PLAN.md", kind: str = "foundation", status: str = "active", **fields: str) -> str:
        relative = f"goals/{name}"
        write(self.root / relative, metadata({"type": kind, "status": status, **fields}))
        return relative

    def goal(self, name: str = "20261024-1000-test.md", status: str = "active", **fields: str) -> str:
        relative = f"goals/{name}"
        write(self.root / relative, metadata({"goal": name.removesuffix(".md"), "status": status, **fields}))
        return relative

    def errors(self) -> list[str]:
        return validate(self.root, self.documents)

    def assert_valid(self) -> None:
        self.assertEqual(self.errors(), [])

    def assert_error(self, fragment: str) -> None:
        self.assertTrue(any(fragment in error for error in self.errors()), self.errors())

    def test_no_goal_bootstrap_handoff(self) -> None:
        self.base("bootstrap")
        self.assert_valid()
        self.state.update(lifecycle="normal-development", foundation="complete")
        self.save_state()
        self.assert_valid()
        self.assertFalse((self.root / "goals").exists())

    def test_required_fields(self) -> None:
        for field in ("lifecycle", "foundation", "active_goal", "work_status", "last_verified"):
            with self.subTest(field=field):
                self.base()
                self.state.pop(field)
                self.save_state()
                self.assert_error(f"missing {field}")

    def test_dates(self) -> None:
        for value in ("not-a-date", "null", "2026-02-30", "2026-1-01", "2026-10-24T00:00:00"):
            with self.subTest(value=value):
                self.base(last_verified=value)
                self.assert_error("invalid last_verified")
        self.base(last_verified="2024-02-29")
        self.assert_valid()

    def test_state_values(self) -> None:
        for field, value in (("lifecycle", "paused"), ("foundation", "garbage"), ("work_status", "garbage")):
            with self.subTest(field=field):
                self.base(**{field: value})
                self.assert_error(f"invalid {field}")

    def test_foundation_combinations(self) -> None:
        for lifecycle in ("bootstrap", "foundation-planning", "foundation-goal", "normal-development", "evolution-goal"):
            with self.subTest(lifecycle=lifecycle):
                wrong = "pending" if lifecycle in {"normal-development", "evolution-goal"} else "complete"
                self.base(lifecycle, foundation=wrong)
                self.assert_error(f"{lifecycle} requires foundation:")

    def test_goal_pointer_rules(self) -> None:
        record = self.goal()
        for lifecycle in ("bootstrap", "foundation-planning", "normal-development"):
            with self.subTest(lifecycle=lifecycle):
                self.base(lifecycle, active_goal=record)
                self.assert_error("requires active_goal: null")
        for lifecycle in ("foundation-goal", "evolution-goal"):
            with self.subTest(lifecycle=lifecycle):
                self.base(lifecycle)
                self.assert_error("requires an active_goal")

    def test_foundation_goal_and_planning(self) -> None:
        self.base("foundation-planning")
        self.assert_error("requires goals/PLAN.md")
        self.plan(status="planned")
        self.assert_valid()
        self.base("foundation-goal", active_goal=self.goal())
        self.assert_valid()  # Existing records need not add the optional plan field.
        self.plan(status="complete")
        self.assert_error("requires an open foundation plan")

    def test_evolution_without_plan(self) -> None:
        self.base("evolution-goal", active_goal=self.goal(plan="null"))
        self.assert_valid()
        self.assertFalse((self.root / "goals" / "PLAN.md").exists())

    def test_active_goal_must_exist_and_be_live(self) -> None:
        self.base("evolution-goal", active_goal="goals/missing.md")
        self.assert_error("active_goal target does not exist")
        for status in ("complete", "closed", "superseded", "unknown"):
            with self.subTest(status=status):
                self.base("evolution-goal", active_goal=self.goal(status=status))
                self.assert_error("non-terminal Goal status")

    def test_pause_preserves_lifecycle_and_goal(self) -> None:
        record = self.goal()
        for work_status in ("paused", "blocked"):
            with self.subTest(work_status=work_status):
                self.base("evolution-goal", active_goal=record, work_status=work_status)
                self.assert_valid()

    def test_linked_plan(self) -> None:
        plan = self.plan("20261024-1000-test-plan.md", kind="evolution")
        self.base("evolution-goal", active_goal=self.goal(plan=plan))
        self.assert_valid()
        self.plan("20261024-1000-test-plan.md", kind="evolution", status="complete")
        self.assert_error("requires an open plan")
        self.base("evolution-goal", active_goal=self.goal(plan="goals/missing-plan.md"))
        self.assert_error("plan target does not exist")

    def test_plan_type_and_foundation_location(self) -> None:
        plan = self.plan("20261024-1000-test-plan.md")
        self.base("evolution-goal", active_goal=self.goal(plan=plan))
        self.assert_error("plan type must be evolution")
        self.plan()
        self.base("foundation-goal", active_goal=self.goal(plan=plan))
        self.assert_error("foundation Goal plan must be goals/PLAN.md")

    def test_legacy_plans(self) -> None:
        self.base()
        write(self.root / "goals" / "PLAN.md", metadata({"status": "complete"}))
        self.assert_valid()
        self.plan(kind="evolution")
        self.base("evolution-goal", active_goal=self.goal())
        self.assert_valid()  # Preserve an old active fixed-path evolution plan.
        self.base()
        self.assert_error("requires a closed goals/PLAN.md")

    def test_closed_evolution_plan(self) -> None:
        self.base()
        for status in ("closed", "superseded"):
            with self.subTest(status=status):
                self.plan(kind="evolution", status=status)
                self.assert_error("requires closure_reason")
                self.plan(kind="evolution", status=status, closure_reason="User stopped this scope")
                self.assert_valid()
        self.plan(status="closed", closure_reason="Stopped")
        self.assert_error("foundation plan cannot close without completion")

    def test_repeated_evolution_preserves_archives(self) -> None:
        self.plan(status="complete")
        frozen = self.root / "goals" / "PLAN.md"
        foundation_bytes = frozen.read_bytes()
        first_plan = self.plan("20261024-1000-first-plan.md", kind="evolution")
        first_goal = self.goal("20261024-1000-first.md", plan=first_plan)
        self.base("evolution-goal", active_goal=first_goal)
        self.assert_valid()
        self.plan("20261024-1000-first-plan.md", kind="evolution", status="closed", closure_reason="Scope withdrawn")
        self.goal("20261024-1000-first.md", status="closed", plan=first_plan, closure_reason="Scope withdrawn")
        self.base()
        self.assert_valid()
        archive_bytes = (self.root / first_plan).read_bytes()
        second_plan = self.plan("20261024-1100-second-plan.md", kind="evolution")
        second_goal = self.goal("20261024-1100-second.md", plan=second_plan)
        self.base("evolution-goal", active_goal=second_goal)
        self.assert_valid()
        self.plan("20261024-1100-second-plan.md", kind="evolution", status="complete")
        self.goal("20261024-1100-second.md", status="complete", plan=second_plan)
        self.base()
        self.assert_valid()
        self.assertEqual(frozen.read_bytes(), foundation_bytes)
        self.assertEqual((self.root / first_plan).read_bytes(), archive_bytes)

    def test_goal_paths_stay_inside_goals(self) -> None:
        self.base("evolution-goal", active_goal="PROJECT.md")
        self.assert_error("must point inside")
        self.base("evolution-goal", active_goal=self.goal(plan="../outside.md"))
        self.assert_error("must point inside")

    def test_related_placeholders_and_links(self) -> None:
        record = self.goal()
        self.base("evolution-goal", active_goal=record)
        write(self.root / record, metadata({"status": "active"}, "{{MISSING}}\n[missing](missing.md)\n"))
        self.assert_error("unresolved template placeholder")
        self.assert_error("broken local link")
        self.base()
        write(self.root / "AGENTS.md", "# Rules\n[missing](docs/missing.md)\n")
        self.assert_error("broken local link")

    def test_custom_fact_sources_and_cli(self) -> None:
        self.documents.update(product="docs/product-facts.md", architecture="docs/design.md", progress="status.md")
        self.base()
        self.assert_valid()
        for filename in ("PROJECT.md", "ARCHITECTURE.md", "PROGRESS.md"):
            self.assertFalse((self.root / filename).exists())
        result = subprocess.run(
            [sys.executable, "-B", str(Path(__file__).with_name("validate_project_scaffold.py")), str(self.root),
             "--product", self.documents["product"], "--architecture", self.documents["architecture"], "--progress", self.documents["progress"]],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("project scaffold: PASS", result.stdout)

    def test_real_templates_match_validator(self) -> None:
        templates = Path(__file__).resolve().parents[1] / "assets" / "project-scaffold"
        values = {
            "PROJECT_NAME": "Fixture", "PROJECT_ROOT": str(self.root),
            "PRODUCT_SOURCE": "PROJECT.md", "ARCHITECTURE_SOURCE": "ARCHITECTURE.md",
            "PROGRESS_SOURCE": "PROGRESS.md", "YYYY-MM-DD": "2026-10-24",
            "RECENT_OUTCOME_AND_VERIFICATION_LIMITS": "Document structure checked; runtime pending.",
        }

        def render(template: str, target: str, **extra: str) -> None:
            text = (templates / template).read_text(encoding="utf-8")
            replacements = {**values, **extra}
            # Other prose is immaterial to this structural integration fixture.
            text = re.sub(r"\{\{([^}]+)\}\}", lambda match: replacements.get(match.group(1), "Fixture fact"), text)
            write(self.root / target, text)

        for name in ("AGENTS", "PROJECT", "ARCHITECTURE", "PROGRESS"):
            render(f"{name}.template.md", f"{name}.md")
        self.assert_valid()
        render("GOALS_PLAN.template.md", "goals/PLAN.md", PLAN_TYPE="foundation")
        record = "goals/20261024-1000-template.md"
        render("GOAL_RECORD.template.md", record)
        self.state = {
            "lifecycle": "foundation-goal", "foundation": "pending", "active_goal": record,
            "work_status": "active", "last_verified": "2026-10-24",
        }
        self.save_state()
        self.assert_valid()
        # A later evolution uses the same template with its own type and path.
        foundation = self.root / "goals" / "PLAN.md"
        write(foundation, foundation.read_text(encoding="utf-8").replace("status: planned", "status: complete", 1))
        plan = "goals/20261024-1100-evolution-plan.md"
        render("GOALS_PLAN.template.md", plan, PLAN_TYPE="evolution")
        record = "goals/20261024-1100-evolution.md"
        render("GOAL_RECORD.template.md", record)
        goal = self.root / record
        write(goal, goal.read_text(encoding="utf-8").replace("plan: null", f"plan: {plan}", 1))
        self.state.update(lifecycle="evolution-goal", foundation="complete", active_goal=record)
        self.save_state()
        self.assert_valid()


if __name__ == "__main__":
    unittest.main(verbosity=2)
