"""Spell every integer in a range and count what breaks.

The point is not speed: it is that a rule table this size is only trustworthy
if you can run it over a million numbers and look at the failures.

Run:  python benchmarks/sweep.py --limit 1000000
Writes benchmarks/sweep_results.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ar_tafqeet import spell_amount, spell_integer  # noqa: E402

DIGIT = re.compile(r"[0-9\u0660-\u0669\u06f0-\u06f9]")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=1_000_000)
    parser.add_argument("--out", default="benchmarks/sweep_results.json")
    args = parser.parse_args()

    failures = []
    with_digit = 0
    with_double_space = 0
    empty = 0
    distinct = set()

    started = time.perf_counter()
    for number in range(0, args.limit + 1):
        try:
            words = spell_integer(number)
        except Exception as error:  # noqa: BLE001 - the sweep exists to catch these
            failures.append({"number": number, "error": repr(error)})
            continue
        if not words:
            empty += 1
        if DIGIT.search(words):
            with_digit += 1
        if "  " in words or words != words.strip():
            with_double_space += 1
        if 1 <= number <= 99:
            distinct.add(words)
    elapsed = time.perf_counter() - started

    amounts = ["0", "0.01", "1234.50", "999999999.99", "1000000.05"]
    amount_samples = {a: spell_amount(a, "EGP") for a in amounts}

    results = {
        "integers_spelled": args.limit + 1,
        "range": f"0..{args.limit}",
        "exceptions": len(failures),
        "outputs_containing_a_digit": with_digit,
        "outputs_with_double_or_edge_spaces": with_double_space,
        "empty_outputs": empty,
        "distinct_spellings_for_1_to_99": len(distinct),
        "seconds": round(elapsed, 2),
        "numbers_per_second": round((args.limit + 1) / elapsed),
        "amount_samples": amount_samples,
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
