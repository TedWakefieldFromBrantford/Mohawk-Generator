"""
Paragraph-block extractors for Unit 6 and Unit 7.

Three extractors, all for formats that don't fit the markdown-table
extractors in `tables.py`:

  `extract_paragraph_blocks` (Unit 6):
      Aspect headers as paragraphs; data as tab-delimited rows.

  `extract_shape_4a_blocks` (Unit 7 pp.208–215):
      One root per record; label / stem class / five forms on
      separate lines, with blank lines and lone-tab lines as
      separators.

  `extract_shape_4b_blocks` (Unit 7 pp.216–217):
      Two-column stative paradigm tables with template blanks or
      fully-filled forms.

See reference/EXPECTED_FORMS.md for the schema.
"""

from __future__ import annotations

import re
from typing import Optional

from mohawk.extractor.tables import (
    ExpectedForm,
    _ASPECT_HEADERS,
    _extract_root,
    clean_cell,
    is_filled,
    is_template_blank,
    normalize_person,
    parse_markdown_tables,
)


_ASPECT_WORDS = set(_ASPECT_HEADERS.keys())


# ---------------------------------------------------------------------
# Unit 6: paragraph-header tab-block extractor
# ---------------------------------------------------------------------

_BLOCK_LABEL_RE = re.compile(
    r"^(te-[\w\-\.'’]+\s*\||t-[\w\-\.'’]+\s*\||not\s+[A-Za-z])",
    re.MULTILINE,
)


def _stem_class_from_label(label: str) -> str:
    m = re.search(r"\b([CAIEO])\s+stem\b", label)
    if m:
        return m.group(1)
    return "?"


def _normalize_person(text: str) -> Optional[str]:
    from mohawk.person_label_map import lookup
    try:
        labels = lookup(text, chart="p4_top")
        return str(next(iter(labels)))
    except (KeyError, StopIteration):
        return None


def _find_verb_blocks(text: str) -> list[tuple[str, int, int]]:
    starts = [(m.start(), m.group(0)) for m in _BLOCK_LABEL_RE.finditer(text)]
    blocks = []
    for i, (start, _) in enumerate(starts):
        label_end = text.find("\n", start)
        label = text[start:label_end].strip() if label_end >= 0 else text[start:].strip()
        end = starts[i + 1][0] if i + 1 < len(starts) else len(text)
        blocks.append((label, start, end))
    return blocks


def _aspect_groups_in_block(
    block_text: str,
) -> list[tuple[list[tuple], list[list[str]]]]:
    lines = block_text.splitlines()
    groups: list[tuple[list[tuple], list[list[str]]]] = []
    current_headers: list[tuple] = []
    current_rows: list[list[str]] = []

    def flush_group() -> None:
        nonlocal current_headers, current_rows
        if current_headers and current_rows:
            groups.append((current_headers, current_rows))
        current_headers = []
        current_rows = []

    for line in lines:
        stripped = line.strip()
        if stripped in _ASPECT_WORDS:
            if current_rows:
                flush_group()
            current_headers.append(_ASPECT_HEADERS[stripped])
        elif "\t" in line:
            collapsed = re.sub(r"\t+", "\t", line).strip("\t")
            cells = [c.strip() for c in collapsed.split("\t")]
            if cells and cells[0]:
                current_rows.append(cells)

    flush_group()
    return groups


_PAGE_BEFORE_RE = re.compile(r"^#*\s*Page\s+(\d+)\s*$", re.MULTILINE)


def _find_page_before(text: str, pos: int) -> int:
    last: Optional[int] = None
    for m in _PAGE_BEFORE_RE.finditer(text, 0, pos):
        last = int(m.group(1))
    return last or 0


def extract_paragraph_blocks(text: str, unit: int) -> list[ExpectedForm]:
    out: list[ExpectedForm] = []
    for label, start, end in _find_verb_blocks(text):
        block_text = text[start:end]
        page = _find_page_before(text, start)
        polarity = "negative" if label.lower().startswith("not ") else "affirmative"
        verb_form_class = "t_verb" if label.startswith("t-") else "te_verb"
        stem_class = _stem_class_from_label(label)
        verb_root = _extract_root(label)

        for headers, rows in _aspect_groups_in_block(block_text):
            n_aspects = len(headers)
            for cells in rows:
                person_text = cells[0]
                person = _normalize_person(person_text)
                if person is None:
                    continue
                form_cells = cells[1:]
                while len(form_cells) < n_aspects:
                    form_cells.append("")
                for (tense, aspect), form in zip(headers, form_cells):
                    if form:
                        out.append(ExpectedForm(
                            source_page=page, unit=unit,
                            verb_label=label,
                            verb_root=verb_root,
                            stem_class=stem_class,
                            verb_form_class=verb_form_class,
                            person=person,
                            tense=tense, aspect=aspect,
                            polarity=polarity,
                            expected_form=form,
                            status="textbook",
                            column_header=tense or aspect or "?",
                            row_header=person_text,
                        ))
                    else:
                        out.append(ExpectedForm(
                            source_page=page, unit=unit,
                            verb_label=label,
                            verb_root=verb_root,
                            stem_class=stem_class,
                            verb_form_class=verb_form_class,
                            person=person,
                            tense=tense, aspect=aspect,
                            polarity=polarity,
                            expected_form="",
                            status="unresolved",
                            column_header=tense or aspect or "?",
                            row_header=person_text,
                            note=f"blank cell in tab block (p.{page})",
                        ))
    return out


# ---------------------------------------------------------------------
# Unit 7 pp.208–215: stative adjective 1sg-only extractor (shape 4a)
# ---------------------------------------------------------------------

_STATIVE_TENSES = ("present", "past", "future", "conditional", "command")

_STEM_CLASS_LINE_RE = re.compile(
    r"(?:^|\s)(?:[CAIEO]\s+stem|[A-Z]{2}\s+stem)\s*$"
    r"|^ni-\s*\+\s*[CAIEO]\s+stem$"
    r"|^te-\s*\+\s*[CAIEO]\s+stem$"
    r"|^irregular$"
)

_PAGE_HEADER_RE = re.compile(
    r"^#*\s*Page\s+\d+\s*$"
    r"|^Onkwawenna Kentyohkwa"
    r"|^Verbs Describing"
    r"|^The Stative Verbs"
    r"|^How Stative Verbs"
    r"|^Nikawennà:sas"
    r"|^Tehotíhthare"
    r"|^Excluded"
)


def _is_page_header(line: str) -> bool:
    return bool(_PAGE_HEADER_RE.match(line.strip()))


def _is_stem_class(line: str) -> bool:
    return bool(_STEM_CLASS_LINE_RE.match(line.strip()))


def _is_separator(line: str) -> bool:
    return line.strip() == "" or line.strip("\t ") == ""


def _stem_class_from_line(line: str) -> str:
    s = line.strip()
    if s == "irregular":
        return "irregular"
    m = re.search(r"\b([CAIEO])\b", s)
    if m:
        return m.group(1)
    return "?"


def _prev_non_blank(lines: list[str], start: int) -> Optional[int]:
    for k in range(start, -1, -1):
        if lines[k].strip() and not _is_page_header(lines[k]):
            return k
    return None


def _parse_4a_page(page_text: str) -> list[tuple[str, str, list[str]]]:
    """
    Return [(label, stem_class, [present, past, future, cond, cmd]), ...].
    Stem-class-anchored: for each stem-class line, walk back to the
    previous non-blank line for the label, and forward for the 5 forms.
    """
    lines = page_text.splitlines()
    records: list[tuple[str, str, list[str]]] = []

    for idx, line in enumerate(lines):
        if not _is_stem_class(line):
            continue

        label_idx = _prev_non_blank(lines, idx - 1)
        if label_idx is None:
            continue
        label = lines[label_idx].strip()
        if not label or _is_page_header(lines[label_idx]) or _is_separator(lines[label_idx]):
            continue

        forms: list[str] = []
        j = idx + 1
        while j < len(lines) and len(forms) < 5:
            stripped = lines[j].strip()
            if not stripped or stripped == "\t" or _is_separator(lines[j]):
                j += 1
                continue
            if _is_stem_class(lines[j]):
                break
            if _is_page_header(lines[j]):
                j += 1
                continue
            forms.append(stripped)
            j += 1

        if len(forms) == 5:
            records.append((label, _stem_class_from_line(line), forms))

    return records


def extract_shape_4a_blocks(text: str, unit: int) -> list[ExpectedForm]:
    from mohawk.extractor.tables import split_pages as _split_pages

    out: list[ExpectedForm] = []
    for page_num, page_text in _split_pages(text):
        if "tsi ní:yoht nón:wa" not in page_text and "s.o. is ..." not in page_text:
            if not any(_is_stem_class(l) for l in page_text.splitlines()):
                continue
        records = _parse_4a_page(page_text)
        for label, stem_class, forms in records:
            for tense, form in zip(_STATIVE_TENSES, forms):
                if not form:
                    continue
                out.append(ExpectedForm(
                    source_page=page_num, unit=unit,
                    verb_label=label,
                    verb_root="-",
                    stem_class=stem_class,
                    verb_form_class="stative",
                    person="1sg",
                    tense=tense, aspect=None,
                    polarity="affirmative",
                    expected_form=form,
                    status="textbook",
                    column_header=tense,
                    row_header="I",
                    note=(
                        f"verb_root unresolved; see reference/"
                        f"EXPECTED_FORMS.md note on shape 4a"
                    ),
                ))
    return out


# ---------------------------------------------------------------------
# Unit 7 pp.216–217: full-paradigm stative (shape 4b)
# ---------------------------------------------------------------------

def _root_from_template(cell: str) -> str:
    cleaned = clean_cell(cell)
    if "___" in cleaned:
        _, _, suffix = cleaned.partition("___")
        return "-" + suffix.strip().lstrip("-")
    return "-"


def _extract_4b_page(
    page_text: str, page: int, unit: int
) -> list[ExpectedForm]:
    """Parse a single 4b page (216 or 217)."""
    out: list[ExpectedForm] = []

    tables = parse_markdown_tables(page_text)
    if not tables:
        return out

    is_template_page = "STATIVE" in page_text and "FUTURE STATIVE" in page_text
    is_irregular_page = (
        "s.o. is dead" in page_text and "s.o. is small" in page_text
    )

    if is_template_page:
        col_labels = [
            ("present", None, "stative"),
            ("future", None, "future stative"),
        ]
    elif is_irregular_page:
        col_labels = [
            ("present", None, "s.o. is dead"),
            ("present", None, "s.o. is small"),
        ]
    else:
        return out

    for table in tables:
        if not table:
            continue
        for row in table:
            # Skip short rows (header rows that only have 2 cells,
            # or fragments). Real data rows have 3 cells:
            # [person_label, form_col_1, form_col_2].
            if len(row) < 3:
                continue
            person_text = clean_cell(row[0])
            if person_text in ("", "Person"):
                continue
            person = normalize_person(person_text, chart="p7")
            if person is None:
                continue

            for col_idx, (tense, aspect, verb_label) in enumerate(col_labels, start=1):
                if col_idx >= len(row):
                    continue
                cell = row[col_idx]
                if is_template_blank(cell):
                    out.append(ExpectedForm(
                        source_page=page, unit=unit,
                        verb_label=verb_label,
                        verb_root=_root_from_template(cell),
                        stem_class="?",
                        verb_form_class="stative",
                        person=person,
                        tense=tense, aspect=aspect,
                        polarity="affirmative",
                        expected_form="",
                        status="unresolved",
                        column_header=tense or aspect or "?",
                        row_header=person_text,
                        note=f"template blank in source (p.{page})",
                    ))
                elif is_filled(cell):
                    out.append(ExpectedForm(
                        source_page=page, unit=unit,
                        verb_label=verb_label,
                        verb_root=_root_from_template(cell),
                        stem_class="?",
                        verb_form_class="stative",
                        person=person,
                        tense=tense, aspect=aspect,
                        polarity="affirmative",
                        expected_form=clean_cell(cell),
                        status="textbook",
                        column_header=tense or aspect or "?",
                        row_header=person_text,
                    ))
    return out

def extract_shape_4b_blocks(text: str, unit: int) -> list[ExpectedForm]:
    """Walk all pages; for each one that `detect_shape` says is 4b,
    parse it with the 4b extractor."""
    from mohawk.extractor.tables import split_pages as _split_pages, detect_shape

    out: list[ExpectedForm] = []
    for page_num, page_text in _split_pages(text):
        if detect_shape(page_text) != "4b":
            continue
        out.extend(_extract_4b_page(page_text, page_num, unit))
    return out
