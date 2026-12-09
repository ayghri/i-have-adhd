# Multi-turn state with mixed RTL/LTR tokens (Persian)

`case.jsonl` is the Persian (`fa`, `rtl`) multi-turn scenario paired with the
English control in `../rtl-multi-turn-state-en/`. It evaluates state
restatement, partial-success reporting, tangent suppression, and mixed RTL/LTR
readability across four turns.

## Validate and run

```sh
python3 scripts/run_scenario_eval.py validate evals/scenarios/rtl-multi-turn-state-fa
```

After approving provider spending, capture baseline and candidate runs with
`scripts/run_scenario_eval.py run` and judge them with `scripts/judge.py` using
`--cases evals/scenarios/rtl-multi-turn-state-fa/case.jsonl` as documented in
[evals/README.md](../../README.md#rtl-and-multilingual-evaluations).
