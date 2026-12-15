"""
Data types for the prefix matrices.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class MatrixCell:
    """
    One cell of a prefix matrix.

    `prefix_expression` is the prefix string as printed, verbatim
    (may be compound: "ke- / ik-", "hse- / ts- / it-", "rat- / ronn-").
    The rules layer interprets compounds at trace time.

    `page` is the printed page of the source chart (p.4 for Red/Blue,
    p.8 for Purple).

    `note` records errata or other annotations (e.g. the p.6 Table 6
    `ra-` errata for `(3sg.m, "A")`).

    `highlighted` is True if the cell is yellow-highlighted in the
    printed chart. Per p.4 caption: "the prefixes highlighted in
    yellow are explained in the following pages" (pp.5-13 rules).
    This is a diagnostic — the rules layer fires on its own triggers,
    not on this flag — but we can use it to check rule completeness.
    """

    prefix_expression: str
    page: int
    note: Optional[str] = None
    highlighted: bool = False
