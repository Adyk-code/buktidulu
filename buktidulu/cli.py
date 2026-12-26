"""CLI: verify one claim, or run the synthetic eval dataset.

Examples:
  python3 -m buktidulu.cli --claim "Juara satu menerima $5.000." \
      --source "Pool total $5.000. Juara satu menerima $250."
  python3 -m buktidulu.cli --eval data/eval_cases.jsonl
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .eval_layer import LocalEvalLayer


def run_eval(path: str) -> dict:
    layer = LocalEvalLayer()
    cases = [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
    correct = abstain_total = abstain_correct = guard_leaks = 0
    confusion: dict[str, dict[str, int]] = {}
    failures = []
    for i, case in enumerate(cases):
        verdict = layer.evaluate(case["claim"], case["sources"])
        decision = layer.guard(verdict)
        expected = case["expected"]
        confusion.setdefault(expected, {}).setdefault(verdict.verdict, 0)
        confusion[expected][verdict.verdict] += 1
        if verdict.verdict == expected:
            correct += 1
        else:
            failures.append({"index": i, "claim": case["claim"],
                             "expected": expected, "got": verdict.verdict,
                             "reason": verdict.reason})
        if expected == "insufficient":
            abstain_total += 1
            if verdict.verdict == "insufficient" and not decision["allowed"]:
                abstain_correct += 1
        if decision["allowed"] and expected != "supported":
            guard_leaks += 1
    return {
        "cases": len(cases),
        "accuracy": round(correct / len(cases), 3) if cases else 0,
        "correct": correct,
        "abstain_accuracy": round(abstain_correct / abstain_total, 3) if abstain_total else None,
        "guard_leaks": guard_leaks,
        "confusion": confusion,
        "failures": failures,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="buktidulu")
    parser.add_argument("--claim")
    parser.add_argument("--source", action="append", default=[])
    parser.add_argument("--eval", dest="eval_path")
    args = parser.parse_args(argv)

    if args.eval_path:
        print(json.dumps(run_eval(args.eval_path), ensure_ascii=False, indent=2))
        return 0
    if not args.claim:
        parser.error("--claim wajib, atau pakai --eval")
    layer = LocalEvalLayer()
    verdict = layer.evaluate(args.claim, args.source)
    decision = layer.guard(verdict)
    print(json.dumps({"verdict": verdict.to_dict(), "guard": decision,
                      "trace": layer.trace}, ensure_ascii=False, indent=2))
    return 0 if decision["allowed"] else 2


if __name__ == "__main__":
    sys.exit(main())
