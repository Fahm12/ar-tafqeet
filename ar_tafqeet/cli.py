"""Command line: ``python -m ar_tafqeet 1234.50 --currency EGP``."""
from __future__ import annotations

import argparse
import json
import sys

from .spell import CURRENCIES, spell, spell_amount


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="ar_tafqeet", description="Spell a number in Arabic words.")
    parser.add_argument("amount", help="the number, e.g. 1234.50")
    parser.add_argument("--currency", default=None, help=f"one of {', '.join(sorted(CURRENCIES))}")
    parser.add_argument("--no-wrap", action="store_true", help="drop the فقط ... لا غير wrapper")
    parser.add_argument("--json", action="store_true", help="print JSON instead of one line")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.currency:
            words = spell_amount(args.amount, args.currency, wrap=not args.no_wrap)
        else:
            words = spell(args.amount)
    except (ValueError, TypeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({"amount": args.amount, "currency": args.currency, "words": words}, ensure_ascii=False))
    else:
        print(words)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
