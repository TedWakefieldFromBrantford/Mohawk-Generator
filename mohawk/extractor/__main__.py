"""
CLI: python -m mohawk.extractor --source source/ --out tests/expected_forms/
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from mohawk.extractor.runner import (
    extract_source,
    summarize,
    write_jsonl,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Extract expected forms from source markdown."
    )
    parser.add_argument("--source", type=Path, default=Path("source"))
    parser.add_argument("--out", type=Path, default=Path("tests/expected_forms"))
    args = parser.parse_args(argv)

    if not args.source.is_dir():
        print(f"error: source directory not found: {args.source}", file=sys.stderr)
        return 1

    rows = extract_source(args.source)
    args.out.mkdir(parents=True, exist_ok=True)

    # Group by unit for tidier diffs
    by_unit: dict[int, list] = {}
    for row in rows:
        by_unit.setdefault(row.unit, []).append(row)

    for unit, unit_rows in sorted(by_unit.items()):
        out_path = args.out / f"unit_{unit}.jsonl"
        write_jsonl(unit_rows, out_path)
        print(f"unit {unit}: {len(unit_rows)} rows → {out_path}")

    summary = summarize(rows)
    print(
        f"total: {summary['total']} rows "
        f"({summary['textbook']} textbook, "
        f"{summary['unresolved']} unresolved)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
