# Multi-turn state with mixed technical tokens (English control)

`case.jsonl` is the English (`en`, `ltr`) control scenario paired with
`rtl-multi-turn-state-fa` and `rtl-multi-turn-state-ar`. It tests state
restatement across four turns, partial-success reporting, tangent suppression,
and visible completion while carrying embedded file paths and shell commands.

## Validate and run

```sh
python3 scripts/run_scenario_eval.py validate evals/scenarios/rtl-multi-turn-state-en
```

After approving provider spending, capture baseline and candidate runs with
`scripts/run_scenario_eval.py run` and judge them with `scripts/judge.py` using
`--cases evals/scenarios/rtl-multi-turn-state-en/case.jsonl` as documented in
[evals/README.md](../../README.md#rtl-and-multilingual-evaluations).
