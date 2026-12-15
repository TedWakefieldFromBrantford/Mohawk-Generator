"""
Extractor runner.
"""

from __future__ import annotations

import json
from pathlib import Path

from mohawk.extractor.paragraph_blocks import (
    extract_paragraph_blocks,
    extract_shape_4a_blocks,
    extract_shape_4b_blocks,
)
from mohawk.extractor.tables import (
    ExpectedForm,
    detect_shape,
    extract_shape_1,
    extract_shape_2,
    parse_markdown_tables,
    split_pages,
)


_UNIT_FOR_FILE = {
    "unit_1.md": 1,
    "unit_3.md": 3,
    "unit_4.md": 4,
    "unit_5_part_2.md": 5,
    "unit_5_part_1.md": 5,
    "unit_6.md": 6,
    "unit_7.md": 7,
    "unit_9.md": 9,
}

# Units whose primary table format is paragraph-block, not markdown.
_PARAGRAPH_BLOCK_FILES = {"unit_6.md", "unit_7.md"}


def extract_source(source_dir: Path) -> list[ExpectedForm]:
    out: list[ExpectedForm] = []

    for path in sorted(source_dir.glob("*.md")):
        unit = _UNIT_FOR_FILE.get(path.name)
        if unit is None:
            continue
        text = path.read_text(encoding="utf-8")

        if path.name in _PARAGRAPH_BLOCK_FILES:
            out.extend(extract_paragraph_blocks(text, unit))
            out.extend(extract_shape_4a_blocks(text, unit))
            out.extend(extract_shape_4b_blocks(text, unit))
            continue

        for page_num, page_text in split_pages(text):
            shape = detect_shape(page_text)
            if shape is None:
                continue
            if shape == "1":
                out.extend(_extract_shape_1_from_page(page_text, page_num, unit))
            elif shape == "2":
                out.extend(_extract_shape_2_from_page(page_text, page_num, unit))
            elif shape == "4b":
                out.extend(extract_shape_4b(page_text, page_num, unit))

    return out


def _extract_shape_1_from_page(
    page_text: str, page: int, unit: int
) -> list[ExpectedForm]:
    out: list[ExpectedForm] = []
    polarity = "negative" if "don't " in page_text or "I don't" in page_text else "affirmative"
    verb_form_class = _detect_verb_form_class(page_text)
    verb_label = _first_h3(page_text)
    stem_class = _stem_class_from_label(page_text)
    for table in parse_markdown_tables(page_text):
        out.extend(extract_shape_1(
            table=table, page=page, unit=unit,
            verb_label=verb_label, stem_class=stem_class,
            verb_form_class=verb_form_class, polarity=polarity,
            chart="p4_top",
        ))
    return out


def _extract_shape_2_from_page(
    page_text: str, page: int, unit: int
) -> list[ExpectedForm]:
    out: list[ExpectedForm] = []
    polarity = "negative" if "don't" in page_text else "affirmative"
    verb_label = _first_h3(page_text)
    stem_class = _stem_class_from_label(page_text)
    for table in parse_markdown_tables(page_text):
        out.extend(extract_shape_2(
            table=table, page=page, unit=unit,
            verb_label=verb_label, stem_class=stem_class,
            verb_form_class="active", polarity=polarity,
        ))
    return out


def _detect_verb_form_class(page_text: str) -> str:
    if "te- ... -" in page_text or "te-..." in page_text:
        return "te_verb"
    if "t- ... -" in page_text or "t-..." in page_text:
        return "t_verb"
    if "Stative" in page_text or "stative" in page_text:
        return "stative"
    return "active"


def _first_h3(text: str) -> str:
    for line in text.splitlines():
        if line.startswith("###"):
            return line.lstrip("#").strip()
    return ""


def _stem_class_from_label(text: str) -> str:
    import re
    m = re.search(r"\b([CAIEO])\s*stem\b", text)
    if m:
        return m.group(1)
    if "irregular" in text.lower():
        return "irregular"
    return "?"


def write_jsonl(rows: list[ExpectedForm], out_path: Path) -> None:
    with out_path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row.to_dict(), ensure_ascii=False) + "\n")


def summarize(rows: list[ExpectedForm]) -> dict:
    return {
        "total": len(rows),
        "textbook": sum(1 for r in rows if r.status == "textbook"),
        "unresolved": sum(1 for r in rows if r.status == "unresolved"),
    }
