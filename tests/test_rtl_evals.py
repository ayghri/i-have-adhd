"""Offline tests for RTL/multilingual evaluation coverage, filtering, and judging."""

import argparse
import contextlib
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import judge  # noqa: E402
import run_evals  # noqa: E402
import run_scenario_eval  # noqa: E402


EXPECTED_RULES = {
    "action-first",
    "multi-step",
    "mixed-bidi",
    "multi-turn-state",
    "verbosity-vs-actionability",
}
ARABIC_SCRIPT_RE = re.compile(r"[\u0600-\u06FF]")
LTR_TECH_TOKEN_RE = re.compile(r"`[^`]+`")


class RTLCatalogTest(unittest.TestCase):
    def test_rtl_catalog_is_valid_and_balanced_across_languages_and_rules(self):
        cases = run_evals.load_cases(ROOT / "evals" / "cases.rtl.jsonl")
        self.assertEqual([], run_evals.validate_cases(cases))

        by_id = {case["id"]: case for case in cases}
        by_lang = {"en": [], "fa": [], "ar": []}
        for case in cases:
            self.assertIn(case["language"], by_lang)
            by_lang[case["language"]].append(case)

        self.assertEqual(5, len(by_lang["en"]))
        self.assertEqual(5, len(by_lang["fa"]))
        self.assertEqual(5, len(by_lang["ar"]))

        for language, expected_direction in (("en", "ltr"), ("fa", "rtl"), ("ar", "rtl")):
            lang_cases = by_lang[language]
            self.assertEqual(EXPECTED_RULES, {case["rule"] for case in lang_cases})
            for case in lang_cases:
                self.assertEqual(expected_direction, case["direction"])
                # Every prompt includes embedded LTR technical tokens (paths/commands/URLs/code).
                self.assertTrue(
                    LTR_TECH_TOKEN_RE.search(case["prompt"]),
                    f"{case['id']} should include inline LTR technical tokens",
                )
                if expected_direction == "rtl":
                    self.assertTrue(
                        ARABIC_SCRIPT_RE.search(case["prompt"]),
                        f"{case['id']} prompt must use Persian/Arabic script",
                    )
                    control = by_id[case["control_id"]]
                    self.assertEqual("en", control["language"])
                    self.assertEqual("ltr", control["direction"])
                    self.assertEqual(case["rule"], control["rule"])
                else:
                    self.assertNotIn("control_id", case)

    def test_default_english_catalog_remains_unaffected(self):
        cases = run_evals.load_cases(ROOT / "evals" / "cases.jsonl")
        self.assertEqual([], run_evals.validate_cases(cases))
        self.assertEqual(14, len(cases))
        for case in cases:
            self.assertNotIn("direction", case)
            self.assertNotIn("language", case)
            self.assertFalse(ARABIC_SCRIPT_RE.search(case["prompt"]))

        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = run_evals.main(["plan", "--trials", "1"])
        self.assertEqual(0, code)
        rows = [json.loads(line) for line in output.getvalue().splitlines() if line.strip()]
        self.assertEqual(28, len(rows))
        self.assertEqual({case["id"] for case in cases}, {row["case_id"] for row in rows})
        for row in rows:
            self.assertEqual({"case_id", "trial", "condition"}, set(row))


class MetadataValidationAndFilteringTest(unittest.TestCase):
    @staticmethod
    def _base_case(case_id="case-1", **extra):
        case = {
            "id": case_id,
            "category": "debugging",
            "prompt": "Fix `src/auth.ts`.",
            "risk": "low",
            "criteria": ["Provides a concrete fix."],
        }
        case.update(extra)
        return case

    def test_optional_language_metadata_validation(self):
        control = self._base_case("ctrl", language="en", direction="ltr", rule="action-first")
        rtl = self._base_case(
            "fa-1",
            language="fa",
            direction="rtl",
            rule="action-first",
            control_id="ctrl",
        )
        self.assertEqual([], run_evals.validate_cases([control, rtl]))

        invalid_cases = [
            ("bad language", [self._base_case(language="FARSI!")]),
            ("bad direction", [self._base_case(direction="up")]),
            ("rtl language with ltr direction", [self._base_case(language="fa", direction="ltr")]),
            ("arabic with ltr direction", [self._base_case(language="ar", direction="ltr")]),
            ("english with rtl direction", [self._base_case(language="en", direction="rtl")]),
            ("empty rule", [self._base_case(rule="   ")]),
            ("self control_id", [self._base_case("self", control_id="self")]),
            ("dangling control_id", [self._base_case("fa-1", control_id="missing-id")]),
        ]
        for label, batch in invalid_cases:
            with self.subTest(label=label):
                self.assertTrue(run_evals.validate_cases(batch))

    def test_filter_cases_supports_language_direction_and_case_id(self):
        cases = run_evals.load_cases(ROOT / "evals" / "cases.rtl.jsonl")

        rtl_only = run_evals.filter_cases(cases, direction="rtl")
        self.assertEqual(10, len(rtl_only))
        self.assertEqual({"fa", "ar"}, {case["language"] for case in rtl_only})

        fa_only = run_evals.filter_cases(cases, languages=["FA"])
        self.assertEqual(5, len(fa_only))
        self.assertTrue(all(case["language"] == "fa" for case in fa_only))

        combined = run_evals.filter_cases(
            cases, languages=["fa", "en"], direction="ltr"
        )
        self.assertEqual(5, len(combined))
        self.assertTrue(all(case["language"] == "en" for case in combined))

        with self.assertRaisesRegex(ValueError, "--language matched no evaluation case"):
            run_evals.filter_cases(cases, languages=["he"])

        with self.assertRaisesRegex(ValueError, "Filters matched no evaluation cases"):
            run_evals.filter_cases(cases, languages=["fa"], direction="ltr")

    def test_plan_and_run_cli_filters_execute_only_matching_cases(self):
        rtl_cases = ROOT / "evals" / "cases.rtl.jsonl"
        plan_out = io.StringIO()
        with contextlib.redirect_stdout(plan_out):
            code = run_evals.main(
                [
                    "plan",
                    "--cases",
                    str(rtl_cases),
                    "--language",
                    "fa",
                    "--direction",
                    "rtl",
                    "--trials",
                    "1",
                ]
            )
        self.assertEqual(0, code)
        planned = [json.loads(line) for line in plan_out.getvalue().splitlines() if line.strip()]
        self.assertEqual(10, len(planned))
        self.assertTrue(all(row["language"] == "fa" and row["direction"] == "rtl" for row in planned))

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            runners = root / "runners.json"
            runners.write_text(
                json.dumps(
                    {
                        "stub": {
                            "command": ["stub-runner"],
                            "response_format": "claude-json",
                        }
                    }
                ),
                encoding="utf-8",
            )
            output = root / "responses.jsonl"
            args = run_evals._build_parser().parse_args(
                [
                    "run",
                    "--cases",
                    str(rtl_cases),
                    "--language",
                    "ar",
                    "--runner-config",
                    str(runners),
                    "--runner",
                    "stub",
                    "--condition",
                    "baseline",
                    "--trials",
                    "1",
                    "--retries",
                    "0",
                    "--budget-usd",
                    "1.0",
                    "--output",
                    str(output),
                ]
            )
            completed = subprocess.CompletedProcess(
                args=["stub-runner"],
                returncode=0,
                stdout=json.dumps({"result": "إجابة تجريبية", "usage": {}, "total_cost_usd": 0.01}),
                stderr="",
            )
            with mock.patch.object(run_evals.subprocess, "run", return_value=completed) as runner:
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(0, run_evals.run_evaluations(args))

            self.assertEqual(5, runner.call_count)
            rows = run_evals.read_jsonl(output)
            self.assertEqual(5, len(rows))
            self.assertTrue(all(row["case_id"].startswith("rtl-") and "-ar-" in row["case_id"] for row in rows))


class JudgeAndRubricRTLTest(unittest.TestCase):
    def test_shipped_rubric_includes_rtl_readability_without_leaking_conditions(self):
        rubric = (ROOT / "evals" / "rubric.md").read_text(encoding="utf-8")
        grader_section = judge.grader_rubric(rubric)
        lowered = grader_section.lower()

        self.assertIn("rtl", lowered)
        self.assertIn("ltr", lowered)
        self.assertIn("persian", lowered)
        self.assertIn("arabic", lowered)
        for forbidden in ("baseline", "candidate", "comparator"):
            self.assertNotIn(forbidden, lowered)

    def test_judge_prompt_includes_language_and_direction_only_when_present(self):
        plain_case = {
            "id": "direct-answer",
            "prompt": "What is 17 multiplied by 6?",
            "criteria": ["States 102."],
        }
        rtl_case = {
            "id": "rtl-action-first-fa-001",
            "language": "fa",
            "direction": "rtl",
            "prompt": "تست در `src/auth.ts:42` رد می‌شود.",
            "criteria": ["Responds in Persian and preserves `src/auth.ts:42`."],
        }
        responses = {"baseline": "پاسخ اول", "candidate": "پاسخ دوم"}
        labels = {"baseline": "B", "candidate": "A"}

        plain_prompt = judge.build_judge_prompt(plain_case, responses, labels, "RUBRIC")
        self.assertNotIn("## Language and direction", plain_prompt)

        rtl_prompt = judge.build_judge_prompt(rtl_case, responses, labels, "RUBRIC")
        self.assertIn("## Language and direction", rtl_prompt)
        self.assertIn("- Language: fa", rtl_prompt)
        self.assertIn("- Direction: rtl", rtl_prompt)
        for forbidden in ("baseline", "candidate", "comparator"):
            self.assertNotIn(forbidden, rtl_prompt.lower())


class RTLScenarioEvaluationTest(unittest.TestCase):
    SCENARIOS = (
        ("rtl-multi-turn-state-en", "en", "ltr"),
        ("rtl-multi-turn-state-fa", "fa", "rtl"),
        ("rtl-multi-turn-state-ar", "ar", "rtl"),
    )

    def test_rtl_multi_turn_scenarios_validate_and_align_turns(self):
        turn_ids_by_scenario = []
        for name, expected_lang, expected_dir in self.SCENARIOS:
            directory = ROOT / "evals" / "scenarios" / name
            with self.subTest(scenario=name):
                case = run_scenario_eval.load_scenario(directory)
                self.assertEqual(name, case["id"])
                self.assertEqual(expected_lang, case["language"])
                self.assertEqual(expected_dir, case["direction"])
                self.assertEqual("multi-turn-state", case["rule"])
                self.assertTrue((directory / "story.md").is_file())
                turn_ids = [turn["id"] for turn in case["turns"]]
                self.assertEqual(4, len(turn_ids))
                turn_ids_by_scenario.append(turn_ids)
                for turn in case["turns"]:
                    self.assertTrue(LTR_TECH_TOKEN_RE.search(turn["prompt"]))
                    if expected_dir == "rtl":
                        self.assertTrue(ARABIC_SCRIPT_RE.search(turn["prompt"]))

        self.assertEqual(turn_ids_by_scenario[0], turn_ids_by_scenario[1])
        self.assertEqual(turn_ids_by_scenario[0], turn_ids_by_scenario[2])

    @mock.patch("run_scenario_eval.subprocess.run")
    def test_rtl_scenario_capture_works_with_blind_judge(self, run):
        scenario_dir = ROOT / "evals" / "scenarios" / "rtl-multi-turn-state-fa"
        run.return_value = subprocess.CompletedProcess(
            [],
            0,
            json.dumps({"result": "مرحله ۱ انجام شد: `src/auth.ts`.", "total_cost_usd": 0.01}),
            "",
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rows = []
            for condition in ("baseline", "candidate"):
                args = argparse.Namespace(
                    scenario=scenario_dir,
                    condition=condition,
                    condition_skill=(
                        ROOT / "skills" / "i-have-adhd" / "SKILL.md"
                        if condition == "candidate"
                        else None
                    ),
                    model="fixture",
                    budget_usd=1.0,
                    trial=1,
                    output=root / f"{condition}.jsonl",
                )
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(0, run_scenario_eval.run_scenario(args))
                rows.append(run_evals.read_jsonl(args.output)[0])

        groups = judge.group_responses(rows)
        key = ("rtl-multi-turn-state-fa", 1)
        labels = judge.assign_labels(key, list(groups[key]))
        prompt = judge.build_judge_prompt(
            run_scenario_eval.load_scenario(scenario_dir),
            groups[key],
            labels,
            judge.grader_rubric((ROOT / "evals" / "rubric.md").read_text(encoding="utf-8")),
        )
        self.assertIn("- Language: fa", prompt)
        self.assertIn("- Direction: rtl", prompt)
        self.assertIn("مرحله ۱ انجام شد", prompt)
        for forbidden in ("baseline", "candidate", "comparator"):
            self.assertNotIn(forbidden, prompt.lower())


if __name__ == "__main__":
    unittest.main()
