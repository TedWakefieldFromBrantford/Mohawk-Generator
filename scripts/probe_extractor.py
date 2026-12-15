"""
Diagnostic probe: show what shape is detected for each page, and
how many rows each page produces. Run this before trusting the
extractor output.
"""

from pathlib import Path

from mohawk.extractor.tables import detect_shape, split_pages
from mohawk.extractor.runner import (
    _UNIT_FOR_FILE,
    _extract_shape_1_tables,
    _extract_shape_2_tables,
    extract_source,
)


def main():
    source_dir = Path("source")
    for path in sorted(source_dir.glob("*.md")):
        unit = _UNIT_FOR_FILE.get(path.name)
        if unit is None:
            continue
        print(f"\n=== {path.name} (unit {unit}) ===")
        text = path.read_text(encoding="utf-8")
        pages = split_pages(text)
        if not pages:
            print("  !! no page markers found (## Page N)")
            continue
        for page_num, page_text in pages:
            shape = detect_shape(page_text)
            print(f"  p.{page_num}: shape={shape}")
        # Now try extracting and count
        rows = extract_source(source_dir)
        per_unit = {}
        for row in rows:
            per_unit[row.unit] = per_unit.get(row.unit, 0) + 1
        print(f"\nRow counts per unit: {per_unit}")
        break  # only need one pass; extraction is global


if __name__ == "__main__":
    main()
