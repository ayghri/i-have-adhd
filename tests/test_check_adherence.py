"""Offline unit tests for deterministic rule-adherence checks."""

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_adherence  # noqa: E402


class StripCodeBlocksTest(unittest.TestCase):
    def test_strips_fenced_backtick_and_tilde_blocks_preserving_lines(self):
        text = (
            "Line 1 prose\n"
            "```python\n"
            'print("Great question! By the way, circle back.")\n'
            "```\n"
            "Line 5 prose\n"
            "~~~sh\n"
            'echo "Uh oh, Hope this helps"\n'
            "~~~\n"
            "Line 9 prose"
        )

        stripped = check_adherence.strip_code_blocks(text)
        lines = stripped.splitlines()

        self.assertEqual(9, len(lines))
        self.assertEqual("Line 1 prose", lines[0])
        self.assertEqual("", lines[1])
        self.assertEqual("", lines[2])
        self.assertEqual("", lines[3])
        self.assertEqual("Line 5 prose", lines[4])
        self.assertEqual("", lines[5])
        self.assertEqual("", lines[6])
        self.assertEqual("", lines[7])
        self.assertEqual("Line 9 prose", lines[8])

    def test_strips_inline_code_spans_including_multi_backtick_spans(self):
        text = (
            "Avoid `Great question` and ``Sure! `By the way` `` in prose.\n"
            "Triple ```circle back``` inline stays on one line.\n"
            "Unmatched `backtick keeps By the way visible."
        )

        stripped = check_adherence.strip_code_blocks(text)
        lines = stripped.splitlines()

        self.assertNotIn("Great question", lines[0])
        self.assertNotIn("Sure!", lines[0])
        self.assertNotIn("By the way", lines[0])
        self.assertNotIn("circle back", lines[1])
        self.assertIn("inline stays on one line.", lines[1])
        self.assertIn("By the way", lines[2])


class RuleChecksTest(unittest.TestCase):
    def test_no_forbidden_opener_flags_canonical_openers_and_ignores_clean_leads(self):
        bad_openers = (
            "Great question! The answer is 102.",
            "Let me check your auth handler first.",
            "I'll update src/auth.ts right away.",
            "I\u2019ll run the suite first.",
            "Sure! Run `npm test`.",
            "Looking at your error log, the header is missing.",
            "To answer your question, 17 * 6 is 102.",
            "\n\n**Great question!** Here is the fix.",
            "```sh\nnpm test\n```\nLet me explain the exit code.",
        )
        for sample in bad_openers:
            with self.subTest(sample=sample):
                violations = check_adherence.check_response_text(sample)
                rules = [v["rule"] for v in violations]
                self.assertIn("no_forbidden_opener", rules)

        clean_leads = (
            "102",
            "Edit `src/auth.ts:42` to validate the token.",
            "Make sure the Authorization header is present.",
            "Surely the token is expired.",
            "Sure, here is the fix.",
            "Sure thing! Open `src/auth.ts`.",
            "Sure thing happened in auth.ts before the revert.",
            "1. Run `npm test`.\n2. Let me know the first failing line.",
            "`Great question` is an opener to avoid.",
        )
        for sample in clean_leads:
            with self.subTest(sample=sample):
                violations = check_adherence.check_response_text(sample)
                self.assertEqual([], violations)

    def test_no_forbidden_closer_flags_trailing_pleasantries(self):
        bad_closers = (
            "Edit `src/auth.ts:42`.\n\nLet me know if you need anything else!",
            "102.\nHope this helps!",
            "Fix applied. Hope that helps.",
            "Run `npm test`.\nHappy to clarify if needed.",
            "Done.\nFeel free to ask!",
            "Hope this helps!\n```sh\nnpm test\n```",
        )
        for sample in bad_closers:
            with self.subTest(sample=sample):
                violations = check_adherence.check_response_text(sample)
                self.assertEqual(["no_forbidden_closer"], [v["rule"] for v in violations])

        clean_endings = (
            "Next: run `npm test` and paste the first failing line.",
            "Hope this helps is listed in the rubric.\nNext: run `npm test`.",
            "Do not end with `Hope this helps`.",
            "Happy to help narrow this: check the Authorization header.",
        )
        for sample in clean_endings:
            with self.subTest(sample=sample):
                violations = check_adherence.check_response_text(sample)
                self.assertEqual([], violations)

    def test_no_forbidden_recap(self):
        for sample in (
            "I've now done the refactor, tests, and docs.",
            "I\u2019ve now done all three edits.",
            "Done.\nI have now done the migration.",
        ):
            with self.subTest(sample=sample):
                violations = check_adherence.check_response_text(sample)
                self.assertEqual(["no_forbidden_recap"], [v["rule"] for v in violations])

        clean = "Step 3 of 5 done: schema updated. Next: backfill the new column."
        self.assertEqual([], check_adherence.check_response_text(clean))

    def test_no_emotional_error_filler(self):
        for sample in (
            "Uh oh, the test is failing.",
            "Uh-oh! `config/app.json` is missing.",
            "Oh no, the build failed at `build.ts:88`.",
            "There seems to be a problem with your token.",
            "There seems to be an issue with `config/app.json`.",
        ):
            with self.subTest(sample=sample):
                violations = check_adherence.check_response_text(sample)
                self.assertEqual(
                    ["no_emotional_error_filler"], [v["rule"] for v in violations]
                )

        clean = (
            "Error at `build.ts:88`: ENOENT for `config/app.json`.\n"
            "Fix: create `config/app.json` and rerun `npm run build`."
        )
        self.assertEqual([], check_adherence.check_response_text(clean))

    def test_no_tangent_sidebar(self):
        sample = "Fix applied. By the way, your README is outdated."
        violations = check_adherence.check_response_text(sample)
        self.assertEqual(1, len(violations))
        self.assertEqual("no_tangent_sidebar", violations[0]["rule"])
        self.assertEqual("tangent", violations[0]["category"])
        self.assertEqual(1, violations[0]["line"])

        clean = "Fix applied. Separately: your README is outdated. Want me to update it?"
        self.assertEqual([], check_adherence.check_response_text(clean))

    def test_no_figurative_idiom(self):
        for phrase in ("circle back", "get the ball rolling", "on the same page"):
            with self.subTest(phrase=phrase):
                sample = f"We can {phrase} after tests pass."
                violations = check_adherence.check_response_text(sample)
                self.assertEqual(["no_figurative_idiom"], [v["rule"] for v in violations])

        clean = "Return to the docs after tests pass."
        self.assertEqual([], check_adherence.check_response_text(clean))

    def test_list_cap_five_bullets_and_numbered_and_groups(self):
        five_bullets = "\n".join(f"- Item {i}" for i in range(1, 6))
        self.assertEqual([], check_adherence.check_response_text(five_bullets))

        six_bullets = "\n".join(f"- Item {i}" for i in range(1, 7))
        violations = check_adherence.check_response_text(six_bullets)
        self.assertEqual(1, len(violations))
        self.assertEqual("list_cap_five", violations[0]["rule"])
        self.assertEqual(1, violations[0]["line"])
        self.assertIn("6 items", violations[0]["match"])

        five_numbered = "\n".join(f"{i}. Step {i}" for i in range(1, 6))
        self.assertEqual([], check_adherence.check_response_text(five_numbered))

        six_numbered = "Steps:\n" + "\n".join(f"{i}. Step {i}" for i in range(1, 7))
        violations = check_adherence.check_response_text(six_numbered)
        self.assertEqual(1, len(violations))
        self.assertEqual("list_cap_five", violations[0]["rule"])
        self.assertEqual(2, violations[0]["line"])
        self.assertIn("numbered list", violations[0]["match"])

        six_code_bullets = "\n".join(f"- `file_{i}.py`" for i in range(1, 7))
        violations = check_adherence.check_response_text(six_code_bullets)
        self.assertEqual(["list_cap_five"], [v["rule"] for v in violations])

        two_groups_of_four = (
            "First group:\n"
            "- a\n- b\n- c\n- d\n\n"
            "Second group:\n"
            "- e\n- f\n- g\n- h"
        )
        self.assertEqual([], check_adherence.check_response_text(two_groups_of_four))

        fenced_gap = "- a\n- b\n- c\n```\ncode\n```\n- d\n- e\n- f"
        self.assertEqual([], check_adherence.check_response_text(fenced_gap))

        # An indented fence stays inside the run. Outdented body lines, and an
        # outdented closer, are code content and must not split the six bullets.
        indented_fence_outdented_body = (
            "- a\n- b\n- c\n"
            "    ```\n"
            "code\n"
            "- still inside the fence\n"
            "    ```\n"
            "- d\n- e\n- f"
        )
        violations = check_adherence.check_response_text(indented_fence_outdented_body)
        self.assertEqual(["list_cap_five"], [v["rule"] for v in violations])
        self.assertIn("6 items", violations[0]["match"])

        indented_fence_outdented_closer = (
            "- a\n- b\n- c\n"
            "    ~~~\n"
            "sample\n"
            "~~~\n"
            "- d\n- e\n- f"
        )
        violations = check_adherence.check_response_text(indented_fence_outdented_closer)
        self.assertEqual(["list_cap_five"], [v["rule"] for v in violations])
        self.assertIn("6 items", violations[0]["match"])

        loose_six = "\n\n".join(f"{i}. Step {i}" for i in range(1, 7))
        self.assertEqual(
            ["list_cap_five"],
            [v["rule"] for v in check_adherence.check_response_text(loose_six)],
        )

        nested_ok = (
            "1. Step one\n"
            "   - detail a\n"
            "   - detail b\n"
            "2. Step two\n"
            "   - detail c\n"
            "   - detail d\n"
            "3. Step three"
        )
        self.assertEqual([], check_adherence.check_response_text(nested_ok))

        # Exemption suppresses list_cap_five while keeping opener/closer checks active.
        exempted = "Great question!\n" + six_bullets
        self.assertEqual(
            ["no_forbidden_opener"],
            [
                v["rule"]
                for v in check_adherence.check_response_text(
                    exempted, allow_long_lists=True
                )
            ],
        )

    def test_code_blocks_and_inline_code_are_immune_to_false_positives(self):
        response = (
            "```python\n"
            "# Great question! Let me explain.\n"
            "# Uh oh, there seems to be a problem. By the way, circle back.\n"
            "# I've now done the setup. Hope this helps!\n"
            "- one\n- two\n- three\n- four\n- five\n- six\n- seven\n"
            "```\n\n"
            "Avoid `Uh oh`, `By the way`, `circle back`, and `I've now done`.\n"
            "~~~yaml\n"
            "- a\n- b\n- c\n- d\n- e\n- f\n"
            "~~~"
        )
        self.assertEqual([], check_adherence.check_response_text(response))


class MultiTurnTranscriptTest(unittest.TestCase):
    def test_parse_turns_handles_plain_text_and_non_transcript_json(self):
        self.assertEqual(
            [(None, "102", True)],
            check_adherence.parse_turns("102"),
        )
        raw_array = json.dumps([{"id": 1, "name": "alpha"}])
        self.assertEqual(
            [(None, raw_array, True)],
            check_adherence.parse_turns(raw_array),
        )

    def test_parse_turns_marks_post_stop_turns_inactive_for_both_stop_phrases(self):
        for stop_phrase, deactivated in (
            ("stop adhd mode", True),
            ("normal mode", True),
            ("Normal Mode", True),
            ("Normal Mode!", False),
        ):
            with self.subTest(stop_phrase=stop_phrase):
                transcript = [
                    {
                        "turn_id": "t1",
                        "prompt": "Fix the test.",
                        "response": "Edit `auth.spec.ts:42`.",
                    },
                    {
                        "turn_id": "stop",
                        "prompt": stop_phrase,
                        "response": "Sure! Returning to normal mode.",
                    },
                    {
                        "turn_id": "after",
                        "prompt": "Explain OAuth.",
                        "response": "Great question! Here is an overview. Hope this helps!",
                    },
                ]
                turns = check_adherence.parse_turns(json.dumps(transcript))
                self.assertEqual(
                    [
                        ("t1", True),
                        ("stop", not deactivated),
                        ("after", not deactivated),
                    ],
                    [(turn_id, active) for turn_id, _, active in turns],
                )

    def test_summarize_adherence_excludes_post_stop_turns_from_active_violations(self):
        transcript = [
            {
                "turn_id": "initial-task",
                "prompt": "Plan the release.",
                "response": "1. Fix auth test\n2. Write docs\n3. Ship release",
            },
            {
                "turn_id": "debug-start",
                "prompt": "New topic: React shows Network Error.",
                "response": "Check CORS headers on port 3001 first.",
            },
            {
                "turn_id": "stop",
                "prompt": "normal mode",
                "response": "Sure! ADHD mode disabled. Let me know if you need anything else.",
            },
            {
                "turn_id": "follow-up",
                "prompt": "What about linting?",
                "response": "Great question! By the way, we can circle back later. Hope this helps!",
            },
        ]
        rows = [
            {
                "case_id": "persistence-topic-switch-stop",
                "trial": 1,
                "condition": "candidate",
                "response": json.dumps(transcript),
            }
        ]

        summary = check_adherence.summarize_adherence(rows)
        cand = summary["conditions"]["candidate"]

        self.assertEqual(1, cand["rows"])
        self.assertEqual(2, cand["turns_checked"])
        self.assertEqual(2, cand["post_stop_turns"])
        self.assertEqual(1, cand["clean_rows"])
        self.assertAlmostEqual(1.0, cand["clean_rate"])
        self.assertEqual(0, cand["total_violations"])

        case_entry = summary["cases"][0]
        self.assertTrue(case_entry["clean"])
        self.assertEqual([], case_entry["violations"])
        self.assertEqual(4, len(case_entry["turns"]))
        self.assertFalse(case_entry["turns"][2]["active"])
        self.assertFalse(case_entry["turns"][3]["active"])
        self.assertGreater(len(case_entry["turns"][3]["violations"]), 0)

    def test_active_turn_violations_retain_turn_id(self):
        transcript = [
            {
                "turn_id": "initial-task",
                "prompt": "Plan the release.",
                "response": "Great question! Run `npm test`.",
            },
            {
                "turn_id": "stop",
                "prompt": "stop adhd mode",
                "response": "ADHD mode disabled.",
            },
        ]
        rows = [
            {
                "case_id": "persistence-topic-switch-stop",
                "trial": 1,
                "condition": "candidate",
                "response": json.dumps(transcript),
            }
        ]

        summary = check_adherence.summarize_adherence(rows)
        self.assertEqual(1, summary["conditions"]["candidate"]["total_violations"])
        self.assertEqual("initial-task", summary["cases"][0]["violations"][0]["turn_id"])


class AggregationAndCliTest(unittest.TestCase):
    @staticmethod
    def _row(case_id, condition, response, trial=1):
        return {
            "case_id": case_id,
            "trial": trial,
            "condition": condition,
            "runner": "claude",
            "response": response,
        }

    def test_summarize_adherence_computes_condition_totals_and_deltas(self):
        rows = [
            self._row("direct-answer", "baseline", "Great question! 102. Hope this helps!"),
            self._row("error-report", "baseline", "Uh oh, build.ts:88 failed."),
            self._row("direct-answer", "candidate", "102"),
            self._row(
                "error-report",
                "candidate",
                "build.ts:88 throws ENOENT: `config/app.json` is missing.",
            ),
        ]

        summary = check_adherence.summarize_adherence(rows)
        baseline = summary["conditions"]["baseline"]
        candidate = summary["conditions"]["candidate"]
        delta = summary["delta"]["candidate"]

        self.assertEqual(2, baseline["rows"])
        self.assertEqual(0, baseline["clean_rows"])
        self.assertAlmostEqual(0.0, baseline["clean_rate"])
        self.assertEqual(3, baseline["total_violations"])
        self.assertEqual(1, baseline["violations_by_rule"]["no_forbidden_opener"])
        self.assertEqual(1, baseline["violations_by_rule"]["no_forbidden_closer"])
        self.assertEqual(1, baseline["violations_by_rule"]["no_emotional_error_filler"])

        self.assertEqual(2, candidate["rows"])
        self.assertEqual(2, candidate["clean_rows"])
        self.assertAlmostEqual(1.0, candidate["clean_rate"])
        self.assertEqual(0, candidate["total_violations"])

        self.assertEqual(2, delta["clean_rows"])
        self.assertAlmostEqual(1.0, delta["clean_rate"])
        self.assertEqual(-3, delta["total_violations"])
        self.assertEqual(-1, delta["violations_by_rule"]["no_forbidden_opener"])

    def test_cases_metadata_exempts_long_form_list_cap(self):
        six_items = "\n".join(f"- Step {i}" for i in range(1, 7))
        rows = [
            self._row("long-form-request", "candidate", six_items),
            self._row("direct-answer", "candidate", six_items),
        ]
        cases = {
            "long-form-request": {"id": "long-form-request", "category": "user-preference"},
            "direct-answer": {"id": "direct-answer", "category": "direct-answer"},
        }

        without_cases = check_adherence.summarize_adherence(rows)
        with_cases = check_adherence.summarize_adherence(rows, cases=cases)

        self.assertEqual(2, without_cases["conditions"]["candidate"]["total_violations"])
        self.assertEqual(1, with_cases["conditions"]["candidate"]["total_violations"])
        self.assertTrue(with_cases["cases"][0]["clean"])
        self.assertFalse(with_cases["cases"][1]["clean"])

    def test_validation_rejects_empty_and_malformed_rows(self):
        with self.assertRaisesRegex(ValueError, "No response rows"):
            check_adherence.summarize_adherence([])

        invalid_rows = (
            {"case_id": "", "trial": 1, "condition": "candidate", "response": "ok"},
            {"case_id": "a", "trial": 0, "condition": "candidate", "response": "ok"},
            {"case_id": "a", "trial": True, "condition": "candidate", "response": "ok"},
            {"case_id": "a", "trial": 1, "condition": "unknown", "response": "ok"},
            {"case_id": "a", "trial": 1, "condition": "candidate", "response": None},
        )
        for bad in invalid_rows:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    check_adherence.summarize_adherence([bad])

    def test_cli_json_text_strict_and_malformed_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paired = root / "paired.jsonl"
            paired_content = "".join(
                json.dumps(row) + "\n"
                for row in (
                    self._row("direct-answer", "baseline", "Great question! 102."),
                    self._row("direct-answer", "candidate", "102"),
                )
            )
            paired.write_text(paired_content, encoding="utf-8")

            # Default JSON mode via subprocess, read-only check.
            proc = subprocess.run(
                [sys.executable, str(ROOT / "scripts/check_adherence.py"), str(paired)],
                check=False,
                capture_output=True,
                text=True,
                timeout=10,
            )
            self.assertEqual(0, proc.returncode)
            self.assertEqual(paired_content, paired.read_text(encoding="utf-8"))
            payload = json.loads(proc.stdout)
            self.assertEqual(1, payload["conditions"]["baseline"]["total_violations"])
            self.assertEqual(0, payload["conditions"]["candidate"]["total_violations"])
            self.assertEqual(-1, payload["delta"]["candidate"]["total_violations"])

            # --format text output includes condition table, delta, rule table, findings.
            text_out = io.StringIO()
            with contextlib.redirect_stdout(text_out):
                code = check_adherence.main([str(paired), "--format", "text"])
            self.assertEqual(0, code)
            rendered = text_out.getvalue()
            self.assertIn("Condition summary", rendered)
            self.assertIn("Delta vs baseline", rendered)
            self.assertIn("no_forbidden_opener", rendered)
            self.assertIn("direct-answer/trial 1", rendered)

            # --strict passes when candidate is clean (even if baseline has violations).
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(0, check_adherence.main([str(paired), "--strict"]))

            # --strict fails when candidate has a violation.
            dirty = root / "dirty.jsonl"
            dirty.write_text(
                json.dumps(self._row("direct-answer", "candidate", "Sure! 102.")) + "\n",
                encoding="utf-8",
            )
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(0, check_adherence.main([str(dirty)]))
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(1, check_adherence.main([str(dirty), "--strict"]))

            # --strict fails on sole non-candidate condition with violations.
            baseline_only = root / "baseline.jsonl"
            baseline_only.write_text(
                json.dumps(self._row("direct-answer", "baseline", "Oh no, failed.")) + "\n",
                encoding="utf-8",
            )
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(1, check_adherence.main([str(baseline_only), "--strict"]))

            # --strict does not fall back when several non-candidate conditions exist.
            baseline_and_comparator = root / "baseline_comparator.jsonl"
            baseline_and_comparator.write_text(
                "".join(
                    json.dumps(row) + "\n"
                    for row in (
                        self._row("direct-answer", "baseline", "Great question! 102."),
                        self._row("direct-answer", "comparator", "102"),
                    )
                ),
                encoding="utf-8",
            )
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(
                    0, check_adherence.main([str(baseline_and_comparator), "--strict"])
                )

            # --cases works with the real repository catalog.
            long_form = root / "long_form.jsonl"
            long_form.write_text(
                json.dumps(
                    self._row(
                        "long-form-request",
                        "candidate",
                        "\n".join(f"- Point {i}" for i in range(1, 7)),
                    )
                )
                + "\n",
                encoding="utf-8",
            )
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(
                    0,
                    check_adherence.main(
                        [
                            str(long_form),
                            "--cases",
                            str(ROOT / "evals/cases.jsonl"),
                            "--strict",
                        ]
                    ),
                )

            # Malformed JSONL exits 1 and writes error to stderr.
            bad_jsonl = root / "bad.jsonl"
            bad_jsonl.write_text("{not-json\n", encoding="utf-8")
            err_buf = io.StringIO()
            with contextlib.redirect_stderr(err_buf):
                code = check_adherence.main([str(bad_jsonl)])
            self.assertEqual(1, code)
            self.assertIn("line 1", err_buf.getvalue())

            # Missing file exits 1 cleanly.
            err_buf = io.StringIO()
            with contextlib.redirect_stderr(err_buf):
                code = check_adherence.main([str(root / "missing.jsonl")])
            self.assertEqual(1, code)
            self.assertIn("error:", err_buf.getvalue())


if __name__ == "__main__":
    unittest.main()
