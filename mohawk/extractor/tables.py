"""
Extractor tables module.

Two responsibilities:

  1. Read a source markdown file and split it into pages (via the
     `Page N` line markers).

  2. Parse each page into a list of `ExpectedForm` rows.

The unit markdown files use several different table formats. We handle
them in two layers:

  Normalizers (applied inside `split_pages`):
    - `normalize_html_tables`: <table>...</table> blocks to markdown
      pipe tables.
    - `normalize_tab_tables`: runs of tab-delimited rows to markdown
      pipe tables.

  Extractors (one per shape, applied per page):
    - `extract_shape_1`: markdown tables with in-table aspect headers.
    - `extract_shape_2`: markdown tables with "Person / Relation"
      rows and "I > you"-style direction labels.
    - (Shapes 4a and 4b live in `paragraph_blocks.py` because they
      have a fundamentally different record structure.)

See `reference/EXPECTED_FORMS.md` for the schema and
`reference/OCR_GAPS.md` for the known source gaps.
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Optional


# ---------------------------------------------------------------------
# Output type
# ---------------------------------------------------------------------

@dataclass
class ExpectedForm:
    source_page: int
    unit: int
    verb_label: str
    verb_root: str
    stem_class: str
    verb_form_class: str
    person: str
    tense: Optional[str]
    aspect: Optional[str]
    polarity: str
    expected_form: str
    status: str
    column_header: str
    row_header: str
    note: str = ""

    def to_dict(self) -> dict:
        return {
            "source_page": self.source_page,
            "unit": self.unit,
            "verb_label": self.verb_label,
            "verb_root": self.verb_root,
            "stem_class": self.stem_class,
            "verb_form_class": self.verb_form_class,
            "person": self.person,
            "tense": self.tense,
            "aspect": self.aspect,
            "polarity": self.polarity,
            "expected_form": self.expected_form,
            "status": self.status,
            "column_header": self.column_header,
            "row_header": self.row_header,
            "note": self.note,
        }


# ---------------------------------------------------------------------
# Page markers
# ---------------------------------------------------------------------

_PAGE_RE = re.compile(r"^#*\s*Page\s+(\d+)\s*$", re.UNICODE)


# ---------------------------------------------------------------------
# HTML table normalization
# ---------------------------------------------------------------------

class _HTMLTableToRows(HTMLParser):
    """Feed a <table>...</table> block, retrieve rows of plain strings."""

    def __init__(self) -> None:
        super().__init__()
        self._rows: list[list[str]] = []
        self._current_row: Optional[list[str]] = None
        self._current_cell: Optional[list[str]] = None

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag == "tr":
            self._current_row = []
        elif tag in ("td", "th"):
            self._current_cell = []
        elif tag == "br" and self._current_cell is not None:
            self._current_cell.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag == "tr" and self._current_row is not None:
            self._rows.append(self._current_row)
            self._current_row = None
        elif tag in ("td", "th") and self._current_cell is not None:
            if self._current_row is not None:
                self._current_row.append("".join(self._current_cell).strip())
            self._current_cell = None

    def handle_data(self, data: str) -> None:
        if self._current_cell is not None:
            self._current_cell.append(data)

    def handle_entityref(self, name: str) -> None:
        if self._current_cell is not None:
            self._current_cell.append(html.unescape(f"&{name};"))

    def handle_charref(self, name: str) -> None:
        if self._current_cell is not None:
            self._current_cell.append(html.unescape(f"&#{name};"))

    def rows(self) -> list[list[str]]:
        return self._rows


def normalize_html_tables(text: str) -> str:
    out: list[str] = []
    pos = 0
    for m in re.finditer(
        r"<table\b.*?</table>", text, flags=re.DOTALL | re.IGNORECASE,
    ):
        out.append(text[pos:m.start()])
        parser = _HTMLTableToRows()
        parser.feed(m.group(0))
        rows = parser.rows()
        if rows:
            out.append("\n".join(
                "| " + " | ".join(row) + " |" for row in rows
            ))
        pos = m.end()
    out.append(text[pos:])
    return "".join(out)


def normalize_tab_tables(text: str) -> str:
    lines = text.splitlines()
    result: list[str] = []
    block: list[str] = []

    def flush_block() -> None:
        if not block:
            return
        if len(block) < 2:
            result.extend(block)
            return
        normalized = []
        for line in block:
            collapsed = re.sub(r"\t+", "\t", line).strip("\t")
            cells = [c.strip() for c in collapsed.split("\t")]
            normalized.append(cells)
        max_cols = max(len(cells) for cells in normalized)
        for cells in normalized:
            while len(cells) < max_cols:
                cells.append("")
            result.append("| " + " | ".join(cells) + " |")

    for line in lines:
        if "\t" in line and line.strip():
            block.append(line)
        else:
            flush_block()
            block = []
            result.append(line)
    flush_block()
    return "\n".join(result)


def split_pages(text: str) -> list[tuple[int, str]]:
    text = normalize_html_tables(text)
    text = normalize_tab_tables(text)

    pages: list[tuple[int, str]] = []
    current_page: Optional[int] = None
    current_lines: list[str] = []

    for line in text.splitlines():
        m = _PAGE_RE.match(line.strip())
        if m:
            if current_page is not None:
                pages.append((current_page, "\n".join(current_lines)))
            current_page = int(m.group(1))
            current_lines = []
        else:
            current_lines.append(line)

    if current_page is not None:
        pages.append((current_page, "\n".join(current_lines)))
    return pages


# ---------------------------------------------------------------------
# Markdown-table parsing
# ---------------------------------------------------------------------

_ROW_RE = re.compile(r"^\|(.+)\|$")
_SEPARATOR_RE = re.compile(r"^\|[\s|:-]+\|$")


def parse_markdown_tables(text: str) -> list[list[list[str]]]:
    tables: list[list[list[str]]] = []
    current: list[list[str]] = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("|"):
            if current:
                tables.append(current)
                current = []
            continue
        if _SEPARATOR_RE.match(line):
            continue
        m = _ROW_RE.match(line)
        if not m:
            continue
        current.append([c.strip() for c in m.group(1).split("|")])
    if current:
        tables.append(current)
    return tables


def clean_cell(cell: str) -> str:
    return cell.replace("**", "").replace("*", "").replace("`", "").strip()


def is_template_blank(cell: str) -> bool:
    return "___" in cell


def is_filled(cell: str) -> bool:
    return bool(clean_cell(cell)) and not is_template_blank(cell)

def _looks_like_person_label(text: str) -> bool:
    """
    True if `text` is shaped like a person label — used to suppress
    warnings when the extractor passes a header/description cell
    through normalize_person by mistake.

    Descriptions tend to contain " is ", " are ", " be ", a comma,
    ellipsis, or be longer than a label ever is.
    """
    s = text.strip()
    if not s:
        return False
    if len(s) > 25:
        return False
    if "," in s:
        return False
    lower = s.lower()
    if " is " in lower or " are " in lower or " be " in lower:
        return False
    if " - " in s or "..." in s:
        return False
    return True

def normalize_person(text: str, chart: str) -> Optional[str]:
    from mohawk.person_label_map import lookup, lookup_pair
    import warnings

    text = text.strip()
    if not text:
        return None
    for arrow in ("->", "→", "➔"):
        if arrow in text:
            try:
                subj, obj = lookup_pair(text)
                return f"{subj}→{obj}"
            except (KeyError, ValueError):
                return None
    if ">" in text and "->" not in text:
        try:
            subj, obj = lookup_pair(text.replace(">", "->").strip())
            return f"{subj}→{obj}"
        except (KeyError, ValueError):
            return None
    try:
        labels = lookup(text, chart=chart)
        return str(next(iter(labels)))
    except (KeyError, StopIteration):
        if _looks_like_person_label(text):
            warnings.warn(
                f"unknown person label: {text!r} (chart={chart})",
                stacklevel=2,
            )
        return None

def detect_shape(page_text: str) -> Optional[str]:
    if "Person / Relation" in page_text:
        return "2"
    if "STATIVE" in page_text and "___" in page_text:
        return "4b"
    if "s.o. is dead" in page_text and "s.o. is small" in page_text:
        return "4b"
    if "tsi ní:yoht nón:wa" in page_text:
        return "4a"
    if "| Person" in page_text and (
        "COMMAND" in page_text or "HABITUAL" in page_text
    ):
        return "1"
    return None


# ---------------------------------------------------------------------
# Aspect / tense headers
#
# Sorted by descending length so "INDEFINITE" is checked before
# "DEFINITE" (which it contains as a substring). Without this, every
# INDEFINITE column gets mislabeled as DEFINITE.
# ---------------------------------------------------------------------

_ASPECT_HEADERS = {
    "COMMAND":     ("command",    None),
    "HABITUAL":    (None,         "habitual"),
    "PERFECTIVE":  (None,         "perfective"),
    "DEFINITE":    (None,         "definite"),
    "INDEFINITE":  (None,         "indefinite"),
    "FUTURE":      ("future",     None),
    "PROGRESSIVE": (None,         "progressive"),
}

_ASPECT_KEYWORDS_BY_LENGTH = sorted(
    _ASPECT_HEADERS.keys(), key=len, reverse=True
)


def _classify_header(header_text: str) -> Optional[tuple[Optional[str], Optional[str]]]:
    upper = header_text.upper()
    for keyword in _ASPECT_KEYWORDS_BY_LENGTH:
        if keyword in upper:
            return _ASPECT_HEADERS[keyword]
    return None


def extract_shape_1(
    table: list[list[str]],
    page: int,
    unit: int,
    verb_label: str,
    stem_class: str,
    verb_form_class: str,
    polarity: str,
    chart: str,
) -> list[ExpectedForm]:
    if not table or len(table) < 2:
        return []
    header = [clean_cell(h) for h in table[0]]
    columns: list[tuple[int, Optional[str], Optional[str], str]] = []
    for i, h in enumerate(header[1:], start=1):
        classified = _classify_header(h)
        if classified is not None:
            tense, aspect = classified
            columns.append((i, tense, aspect, header[i]))

    out: list[ExpectedForm] = []
    for row in table[1:]:
        if not row:
            continue
        person_text = clean_cell(row[0])
        if not person_text:
            continue
        person = normalize_person(person_text, chart=chart)
        if person is None:
            continue
        for col_idx, tense, aspect, col_header in columns:
            if col_idx >= len(row):
                continue
            cell = row[col_idx]
            if is_template_blank(cell):
                out.append(ExpectedForm(
                    source_page=page, unit=unit,
                    verb_label=verb_label,
                    verb_root=_extract_root(verb_label),
                    stem_class=stem_class,
                    verb_form_class=verb_form_class,
                    person=person, tense=tense, aspect=aspect,
                    polarity=polarity,
                    expected_form="",
                    status="unresolved",
                    column_header=col_header,
                    row_header=person_text,
                    note=f"template blank in source (p.{page})",
                ))
                continue
            if not is_filled(cell):
                if tense == "command" and person in (
                    "1sg", "3sg.m", "3sg.f", "3sg.inan", "3sg.anim"
                ):
                    continue
                out.append(ExpectedForm(
                    source_page=page, unit=unit,
                    verb_label=verb_label,
                    verb_root=_extract_root(verb_label),
                    stem_class=stem_class,
                    verb_form_class=verb_form_class,
                    person=person, tense=tense, aspect=aspect,
                    polarity=polarity,
                    expected_form="",
                    status="unresolved",
                    column_header=col_header,
                    row_header=person_text,
                    note=f"blank cell in source (p.{page}); verify whether intentional",
                ))
                continue
            out.append(ExpectedForm(
                source_page=page, unit=unit,
                verb_label=verb_label,
                verb_root=_extract_root(verb_label),
                stem_class=stem_class,
                verb_form_class=verb_form_class,
                person=person, tense=tense, aspect=aspect,
                polarity=polarity,
                expected_form=clean_cell(cell),
                status="textbook",
                column_header=col_header,
                row_header=person_text,
            ))
    return out


def extract_shape_2(
    table: list[list[str]],
    page: int,
    unit: int,
    verb_label: str,
    stem_class: str,
    verb_form_class: str,
    polarity: str,
) -> list[ExpectedForm]:
    return extract_shape_1(
        table=table, page=page, unit=unit,
        verb_label=verb_label, stem_class=stem_class,
        verb_form_class=verb_form_class, polarity=polarity,
        chart="p8",
    )


def _extract_root(verb_label: str) -> str:
    m = re.match(r"^\s*(\-[^\s—|*]+)", verb_label)
    if m:
        return m.group(1)
    m = re.search(r"(\-[^\s—|*]+)", verb_label)
    if m:
        return m.group(1)
    return clean_cell(verb_label)
