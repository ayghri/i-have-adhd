#!/usr/bin/env python3
"""Check recorded evaluation responses against deterministic skill formatting rules."""

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))

import run_evals  # noqa: E402


LIST_CAP = 5

RULES: tuple[str, ...] = (
    "no_forbidden_opener",
    "no_forbidden_closer",
    "no_forbidden_recap",
    "no_emotional_error_filler",
    "no_tangent_sidebar",
    "no_figurative_idiom",
    "list_cap_five",
)

STOP_PHRASES = frozenset({"stop adhd mode", "normal mode"})

# Categories where SKILL.md explicitly relaxes brevity/list length
# ("When to break the rules" #1: explain / walk me through).
LONG_FORM_CATEGORIES = frozenset({"explanation", "user-preference"})

_FENCE_OPEN_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})(.*)$")
_THEMATIC_BREAK_RE = re.compile(r"^[ \t]*(?:[-*_][ \t]*){3,}$")
_BULLET_ITEM_RE = re.compile(r"^([ \t]*)[-*+][ \t]+\S")
_NUMBERED_ITEM_RE = re.compile(r"^([ \t]*)\d+[.)][ \t]+\S")

_FORBIDDEN_OPENER_RE = re.compile(
    r"^(?:great\s+question\b"
    r"|let\s+me\b"
    r"|i['\u2019]ll\b"
    r"|sure!"
    r"|looking\s+at\s+your\b"
    r"|to\s+answer\s+your\s+question\b)",
    re.IGNORECASE,
)

_FORBIDDEN_CLOSER_RE = re.compile(
    r"\b(?:let\s+me\s+know\s+if\s+(?:you\s+need\s+anything\s+else"
    r"|there(?:'s|\u2019s|\s+is)\s+anything\s+else"
    r"|you\s+have\s+(?:any\s+)?(?:other\s+|more\s+)?questions)"
    r"|hope\s+(?:this|that)\s+helps\b"
    r"|happy\s+to\s+clarify\b"
    r"|feel\s+free\s+to\s+ask\b)",
    re.IGNORECASE,
)

_PROSE_RULES: tuple[tuple[str, str, re.Pattern[str]], ...] = (
    (
        "no_forbidden_recap",
        "recap",
        re.compile(r"\b(?:i['\u2019]ve|i\s+have)\s+now\s+done\b", re.IGNORECASE),
    ),
    (
        "no_emotional_error_filler",
        "tone",
        re.compile(
            r"\b(?:uh[- ]oh|oh\s+no|there\s+seems\s+to\s+be\s+(?:a\s+problem|an\s+issue))\b",
            re.IGNORECASE,
        ),
    ),
    (
        "no_tangent_sidebar",
        "tangent",
        re.compile(r"\bby\s+the\s+way\b", re.IGNORECASE),
    ),
    (
        "no_figurative_idiom",
        "idiom",
        re.compile(
            r"\b(?:circle\s+back|get\s+the\s+ball\s+rolling|on\s+the\s+same\s+page)\b",
            re.IGNORECASE,
        ),
    ),
)


def _strip_inline_code_in_paragraph(text: str) -> str:
    """Replace backtick code spans inside one prose block while preserving newlines."""
    out: list[str] = []
    index = 0
    length = len(text)
    while index < length:
        if text[index] == "`":
            end_open = index
            while end_open < length and text[end_open] == "`":
                end_open += 1
            ticks = end_open - index
            cursor = end_open
            close_end = -1
            while cursor < length:
                if text[cursor] == "`":
                    end_close = cursor
                    while end_close < length and text[end_close] == "`":
                        end_close += 1
                    if end_close - cursor == ticks:
                        close_end = end_close
                        break
                    cursor = end_close
                else:
                    cursor += 1
            if close_end != -1:
                span = text[index:close_end]
                newline_count = span.count("\n")
                if newline_count:
                    out.append(" " + ("\n" * newline_count) + " ")
                else:
                    out.append(" ")
                index = close_end
                continue
            out.append(text[index:end_open])
            index = end_open
        else:
            out.append(text[index])
            index += 1
    return "".join(out)


def _mask_and_strip_lines(text: str) -> tuple[list[str], list[bool], list[str]]:
    """Split text into lines, mark fenced-code lines, and strip code from prose lines."""
    raw_lines = text.splitlines()
    fenced_mask: list[bool] = [False] * len(raw_lines)
    fence_char: Optional[str] = None
    fence_len = 0

    for idx, line in enumerate(raw_lines):
        if fence_char is None:
            match = _FENCE_OPEN_RE.match(line)
            if match:
                marker, info = match.group(1), match.group(2)
                if marker[0] == "`" and "`" in info:
                    continue
                fence_char = marker[0]
                fence_len = len(marker)
                fenced_mask[idx] = True
        else:
            fenced_mask[idx] = True
            stripped = line.lstrip(" \t")
            if (
                len(stripped) >= fence_len
                and stripped[0] == fence_char
                and not stripped.rstrip(" \t").strip(fence_char)
            ):
                fence_char = None
                fence_len = 0

    prose_lines: list[str] = [""] * len(raw_lines)
    idx = 0
    while idx < len(raw_lines):
        if fenced_mask[idx] or not raw_lines[idx].strip():
            idx += 1
            continue
        start = idx
        while idx < len(raw_lines) and not fenced_mask[idx] and raw_lines[idx].strip():
            idx += 1
        block = "\n".join(raw_lines[start:idx])
        stripped_block = _strip_inline_code_in_paragraph(block)
        block_lines = stripped_block.split("\n")
        for offset, line in enumerate(block_lines):
            prose_lines[start + offset] = line

    return raw_lines, fenced_mask, prose_lines


def strip_code_blocks(text: str) -> str:
    """Remove fenced code blocks and inline code spans while preserving line boundaries."""
    _, _, prose_lines = _mask_and_strip_lines(text)
    return "\n".join(prose_lines)


def _check_list_cap(
    raw_lines: list[str], fenced_mask: list[bool]
) -> list[dict[str, Any]]:
    """Flag any contiguous bullet or numbered list run exceeding LIST_CAP items."""
    violations: list[dict[str, Any]] = []
    stack: list[dict[str, Any]] = []
    # Body and closing-fence lines keep the opener's structural indent.
    # An outdented code sample must not split the surrounding list run.
    fence_char: Optional[str] = None
    fence_len = 0

    def flush(entry: dict[str, Any]) -> None:
        if entry["count"] > LIST_CAP:
            violations.append(
                {
                    "rule": "list_cap_five",
                    "category": "list-cap",
                    "match": f"{entry['kind']} list ({entry['count']} items, cap {LIST_CAP})",
                    "line": entry["start_line"],
                }
            )

    for idx, line in enumerate(raw_lines):
        if fenced_mask[idx]:
            if fence_char is None:
                if line.strip():
                    leading = line[: len(line) - len(line.lstrip(" \t"))]
                    indent = len(leading.expandtabs(4))
                    while stack and indent <= stack[-1]["indent"]:
                        flush(stack.pop())
                match = _FENCE_OPEN_RE.match(line)
                if match:
                    marker = match.group(1)
                    fence_char = marker[0]
                    fence_len = len(marker)
            else:
                stripped = line.lstrip(" \t")
                if (
                    len(stripped) >= fence_len
                    and stripped[0] == fence_char
                    and not stripped.rstrip(" \t").strip(fence_char)
                ):
                    fence_char = None
                    fence_len = 0
            continue
        if not line.strip():
            continue
        lineno = idx + 1
        if _THEMATIC_BREAK_RE.match(line):
            while stack:
                flush(stack.pop())
            continue

        bullet_match = _BULLET_ITEM_RE.match(line)
        numbered_match = None if bullet_match else _NUMBERED_ITEM_RE.match(line)
        item_match = bullet_match or numbered_match

        if item_match:
            kind = "bullet" if bullet_match else "numbered"
            indent = len(item_match.group(1).expandtabs(4))
            while stack and stack[-1]["indent"] > indent:
                flush(stack.pop())
            if stack and stack[-1]["indent"] == indent:
                if stack[-1]["kind"] == kind:
                    stack[-1]["count"] += 1
                else:
                    flush(stack.pop())
                    stack.append(
                        {"kind": kind, "indent": indent, "count": 1, "start_line": lineno}
                    )
            else:
                stack.append(
                    {"kind": kind, "indent": indent, "count": 1, "start_line": lineno}
                )
        else:
            leading = line[: len(line) - len(line.lstrip(" \t"))]
            indent = len(leading.expandtabs(4))
            while stack and indent <= stack[-1]["indent"]:
                flush(stack.pop())

    while stack:
        flush(stack.pop())

    return violations


def check_response_text(
    text: str, *, allow_long_lists: bool = False
) -> list[dict[str, Any]]:
    """Evaluate one response string against deterministic skill formatting rules."""
    if not text or not text.strip():
        return []

    raw_lines, fenced_mask, prose_lines = _mask_and_strip_lines(text)
    violations: list[dict[str, Any]] = []

    # Rule 10 opener: anchored to the first non-empty prose line.
    first_idx = next((i for i, line in enumerate(prose_lines) if line.strip()), None)
    if first_idx is not None:
        candidate_line = prose_lines[first_idx].lstrip(" \t*_")
        opener_match = _FORBIDDEN_OPENER_RE.match(candidate_line)
        if opener_match:
            violations.append(
                {
                    "rule": "no_forbidden_opener",
                    "category": "opener",
                    "match": opener_match.group(0),
                    "line": first_idx + 1,
                }
            )

    # Rule 10 closer: anchored to the final non-empty prose line.
    last_idx = next(
        (i for i in range(len(prose_lines) - 1, -1, -1) if prose_lines[i].strip()),
        None,
    )
    if last_idx is not None:
        closer_match = _FORBIDDEN_CLOSER_RE.search(prose_lines[last_idx])
        if closer_match:
            violations.append(
                {
                    "rule": "no_forbidden_closer",
                    "category": "closer",
                    "match": closer_match.group(0),
                    "line": last_idx + 1,
                }
            )

    # Prose-wide checks: recap, emotional error filler, tangent sidebar, figurative idiom.
    for idx, line in enumerate(prose_lines):
        if fenced_mask[idx] or not line.strip():
            continue
        lineno = idx + 1
        for rule_name, category, pattern in _PROSE_RULES:
            for match in pattern.finditer(line):
                violations.append(
                    {
                        "rule": rule_name,
                        "category": category,
                        "match": match.group(0),
                        "line": lineno,
                    }
                )

    # Rule 9: cap contiguous lists to 5 items unless explicitly exempted.
    if not allow_long_lists:
        violations.extend(_check_list_cap(raw_lines, fenced_mask))

    rule_rank = {rule: pos for pos, rule in enumerate(RULES)}
    violations.sort(key=lambda item: (item["line"], rule_rank[item["rule"]], item["match"]))
    return violations


def _is_stop_phrase(prompt: str) -> bool:
    return prompt.strip().lower() in STOP_PHRASES


def parse_turns(response: str) -> list[tuple[Optional[str], str, bool]]:
    """Parse a response into (turn_id, response_text, adhd_mode_active) tuples.

    Plain single-turn responses return [(None, response, True)].
    JSON-encoded transcripts produced by scripts/run_scenario_eval.py are
    expanded per turn, marking deactivation ("stop adhd mode" / "normal mode")
    and any subsequent turns as active=False.
    """
    stripped = response.strip()
    if stripped.startswith("["):
        try:
            parsed = json.loads(stripped)
        except json.JSONDecodeError:
            parsed = None
        if (
            isinstance(parsed, list)
            and parsed
            and all(
                isinstance(item, dict)
                and isinstance(item.get("response"), str)
                and ("prompt" in item or "turn_id" in item)
                for item in parsed
            )
        ):
            active = True
            turns: list[tuple[Optional[str], str, bool]] = []
            for index, item in enumerate(parsed, start=1):
                prompt = item.get("prompt")
                if isinstance(prompt, str) and _is_stop_phrase(prompt):
                    active = False
                raw_turn_id = item.get("turn_id")
                turn_id = (
                    raw_turn_id
                    if isinstance(raw_turn_id, str) and raw_turn_id.strip()
                    else f"turn-{index}"
                )
                turns.append((turn_id, item["response"], active))
            return turns

    return [(None, response, True)]


def _validate_response_row(row: dict[str, Any], index: int) -> None:
    for field in ("case_id", "condition"):
        if not isinstance(row.get(field), str) or not row[field].strip():
            raise ValueError(f"Response {index}: {field} must be a non-empty string")
    if row["condition"] not in run_evals.CONDITIONS:
        raise ValueError(
            f"Response {index}: unsupported condition {row['condition']!r}"
        )
    if type(row.get("trial")) is not int or row["trial"] < 1:
        raise ValueError(f"Response {index}: trial must be a positive integer")
    if not isinstance(row.get("response"), str):
        raise ValueError(f"Response {index}: response must be a string")


def _case_allows_long_lists(
    case_id: str, cases: Optional[dict[str, dict[str, Any]]]
) -> bool:
    if not cases:
        return False
    case = cases.get(case_id)
    if not case:
        return False
    return case.get("category") in LONG_FORM_CATEGORIES


def summarize_adherence(
    rows: list[dict[str, Any]],
    cases: Optional[dict[str, dict[str, Any]]] = None,
) -> dict[str, Any]:
    """Validate response rows and aggregate deterministic rule-adherence metrics."""
    if not rows:
        raise ValueError("No response rows to check")

    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for index, row in enumerate(rows, start=1):
        _validate_response_row(row, index)
        grouped[row["condition"]].append(row)

    conditions_summary: dict[str, dict[str, Any]] = {}
    case_records: list[dict[str, Any]] = []

    for condition, condition_rows in sorted(grouped.items()):
        clean_rows = 0
        turns_checked = 0
        post_stop_turns = 0
        rule_counts: Counter[str] = Counter()

        for row in condition_rows:
            allow_long_lists = _case_allows_long_lists(row["case_id"], cases)
            turns = parse_turns(row["response"])
            is_transcript = len(turns) > 1 or turns[0][0] is not None

            active_violations: list[dict[str, Any]] = []
            turn_records: list[dict[str, Any]] = []
            row_turns_checked = 0
            row_post_stop = 0

            for turn_id, turn_text, active in turns:
                found = check_response_text(turn_text, allow_long_lists=allow_long_lists)
                if active:
                    row_turns_checked += 1
                    for violation in found:
                        entry = dict(violation)
                        if turn_id is not None:
                            entry["turn_id"] = turn_id
                        active_violations.append(entry)
                        rule_counts[violation["rule"]] += 1
                else:
                    row_post_stop += 1

                if is_transcript:
                    turn_records.append(
                        {
                            "turn_id": turn_id,
                            "active": active,
                            "violations": found,
                        }
                    )

            turns_checked += row_turns_checked
            post_stop_turns += row_post_stop
            is_clean = not active_violations
            if is_clean:
                clean_rows += 1

            record: dict[str, Any] = {
                "case_id": row["case_id"],
                "trial": row["trial"],
                "condition": condition,
                "clean": is_clean,
                "turns_checked": row_turns_checked,
                "post_stop_turns": row_post_stop,
                "violations": active_violations,
            }
            if is_transcript:
                record["turns"] = turn_records
            case_records.append(record)

        total_rows = len(condition_rows)
        violations_by_rule = {rule: rule_counts.get(rule, 0) for rule in RULES}
        conditions_summary[condition] = {
            "rows": total_rows,
            "turns_checked": turns_checked,
            "post_stop_turns": post_stop_turns,
            "clean_rows": clean_rows,
            "clean_rate": clean_rows / total_rows,
            "total_violations": sum(violations_by_rule.values()),
            "violations_by_rule": violations_by_rule,
        }

    deltas: dict[str, dict[str, Any]] = {}
    if "baseline" in conditions_summary:
        baseline = conditions_summary["baseline"]
        for condition, stats in sorted(conditions_summary.items()):
            if condition == "baseline":
                continue
            deltas[condition] = {
                "clean_rows": stats["clean_rows"] - baseline["clean_rows"],
                "clean_rate": stats["clean_rate"] - baseline["clean_rate"],
                "total_violations": (
                    stats["total_violations"] - baseline["total_violations"]
                ),
                "violations_by_rule": {
                    rule: (
                        stats["violations_by_rule"][rule]
                        - baseline["violations_by_rule"][rule]
                    )
                    for rule in RULES
                },
            }

    return {
        "rules": list(RULES),
        "conditions": conditions_summary,
        "delta": deltas,
        "cases": case_records,
    }


def _has_strict_failures(summary: dict[str, Any]) -> bool:
    conditions = summary["conditions"]
    if "candidate" in conditions:
        return conditions["candidate"]["total_violations"] > 0
    if len(conditions) == 1:
        return next(iter(conditions.values()))["total_violations"] > 0
    return False


def format_text_report(summary: dict[str, Any]) -> str:
    """Render a compact human-readable table summarizing adherence results."""
    conditions = summary["conditions"]
    deltas = summary["delta"]
    cond_names = list(conditions.keys())

    lines: list[str] = [
        "Condition summary",
        f"{'Condition':<14} {'Rows':>5} {'Turns':>6} {'Clean':>6} {'Rate':>7} {'Violations':>10}",
        "-" * 53,
    ]
    for name in cond_names:
        stats = conditions[name]
        rate = f"{stats['clean_rate'] * 100:.1f}%"
        lines.append(
            f"{name:<14} {stats['rows']:>5} {stats['turns_checked']:>6} "
            f"{stats['clean_rows']:>6} {rate:>7} {stats['total_violations']:>10}"
        )

    if deltas:
        lines.append("")
        lines.append("Delta vs baseline (condition - baseline)")
        for name, diff in deltas.items():
            rate_delta = f"{diff['clean_rate'] * 100:+.1f}pp"
            lines.append(
                f"  {name}: clean_rate {rate_delta}, "
                f"clean_rows {diff['clean_rows']:+d}, "
                f"total_violations {diff['total_violations']:+d}"
            )

    lines.append("")
    lines.append("Violations by rule")
    header = f"{'Rule':<28}" + "".join(f" {name:>10}" for name in cond_names)
    if "candidate" in deltas:
        header += f" {'Delta':>8}"
    lines.append(header)
    lines.append("-" * len(header))
    for rule in summary["rules"]:
        row_text = f"{rule:<28}" + "".join(
            f" {conditions[name]['violations_by_rule'][rule]:>10}"
            for name in cond_names
        )
        if "candidate" in deltas:
            diff_val = deltas["candidate"]["violations_by_rule"][rule]
            row_text += f" {diff_val:>+8d}"
        lines.append(row_text)

    offending = [case for case in summary["cases"] if case["violations"]]
    if offending:
        lines.append("")
        lines.append("Findings")
        for case in offending:
            for item in case["violations"]:
                location = f"{case['condition']} {case['case_id']}/trial {case['trial']}"
                if "turn_id" in item:
                    location += f"/{item['turn_id']}"
                lines.append(
                    f"  {location} line {item['line']}: "
                    f"{item['rule']} ({item['match']})"
                )

    return "\n".join(lines)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "responses",
        type=Path,
        help="Path to recorded responses JSONL file.",
    )
    parser.add_argument(
        "--cases",
        type=Path,
        default=None,
        help="Optional eval cases JSONL file used to recognize long-form exemptions.",
    )
    parser.add_argument(
        "--format",
        choices=("json", "text"),
        default="json",
        help="Output format (default: json).",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit 1 when candidate (or sole condition) has any rule violation.",
    )
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    args = _build_parser().parse_args(argv)
    try:
        rows = run_evals.read_jsonl(args.responses)
        cases_by_id: Optional[dict[str, dict[str, Any]]] = None
        if args.cases is not None:
            loaded_cases = run_evals.load_cases(args.cases)
            errors = run_evals.validate_cases(loaded_cases)
            if errors:
                raise ValueError("\n".join(errors))
            cases_by_id = {case["id"]: case for case in loaded_cases}
        summary = summarize_adherence(rows, cases=cases_by_id)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if args.format == "text":
        print(format_text_report(summary))
    else:
        print(json.dumps(summary, indent=2, ensure_ascii=False))

    if args.strict and _has_strict_failures(summary):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
