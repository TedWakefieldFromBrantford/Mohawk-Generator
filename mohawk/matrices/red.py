"""
Red prefix matrix (someone → something, agent → patient).

Source: Onkwawenna Kentyohkwa 1st Year Program 2026-2027, Unit 1,
page 4 (top grid, "RED and BLUE prefixes — all stems"). Cross-checked
against page 6 Table 6 (standalone Red chart) and page 6 Table 5
(partial earlier version).

Key: (person_canonical_label, stem_class) -> MatrixCell
Stem classes: C, A, I, E, O. (The book's "E / EN" and "O / ON"
columns mean E and EN roots share one cell — not two classes.
So one key per column: "E", "O".)

Conflations expanded at transcription:
  - "two Ms / M&F"      -> 3du.m, 3du.mf  (two entries, same value)
  - "they Ms / Ms&Fs"   -> 3pl.m, 3pl.mf  (two entries, same value)

Total: 15 persons × 5 classes = 75 entries.

`highlighted=True` marks cells that are yellow-highlighted on p.4,
meaning "explained in the following pages" (the 11 exception rules).

Known errata (QUESTIONS_FOR_PROF.md Q-006):
  (3sg.m, "A"): p.6 Table 6 prints "ra-". p.4 and p.6 Table 5 print
  "r-". "raató:rats" is not a viable Mohawk form. Matrix uses "r-",
  note records the erratum.
"""

from __future__ import annotations

from mohawk.matrix_types import MatrixCell

RED: dict[tuple[str, str], MatrixCell] = {
    # ---- 1sg ----
    ("1sg", "C"): MatrixCell("ke- / ik-", page=4, highlighted=True),
    ("1sg", "A"): MatrixCell("k-", page=4),
    ("1sg", "I"): MatrixCell("k-", page=4),
    ("1sg", "E"): MatrixCell("k-", page=4),
    ("1sg", "O"): MatrixCell("k-", page=4),

    # ---- 2sg ----
    ("2sg", "C"): MatrixCell("hse- / ts- / it-", page=4, highlighted=True),
    ("2sg", "A"): MatrixCell("hs-", page=4, highlighted=True),
    ("2sg", "I"): MatrixCell("ts- (hs-)", page=4, highlighted=True),
    ("2sg", "E"): MatrixCell("hs-", page=4, highlighted=True),
    ("2sg", "O"): MatrixCell("hs-", page=4, highlighted=True),

    # ---- 3sg.m ----
    ("3sg.m", "C"): MatrixCell("ra-", page=4),
    ("3sg.m", "A"): MatrixCell("r-", page=4, note=(
        "errata: p.6 Table 6 prints 'ra-'; p.4 and p.6 Table 5 print 'r-'; "
        "'raató:rats' is not viable. See QUESTIONS_FOR_PROF Q-006."
    )),
    ("3sg.m", "I"): MatrixCell("ren-", page=4, highlighted=True),
    ("3sg.m", "E"): MatrixCell("hr-", page=4, highlighted=True),
    ("3sg.m", "O"): MatrixCell("hr-", page=4, highlighted=True),

    # ---- 3sg.f ----
    ("3sg.f", "C"): MatrixCell("ye-", page=4),
    ("3sg.f", "A"): MatrixCell("yon-", page=4, highlighted=True),
    ("3sg.f", "I"): MatrixCell("ye-", page=4, highlighted=True),
    ("3sg.f", "E"): MatrixCell("yak-", page=4, highlighted=True),
    ("3sg.f", "O"): MatrixCell("yak-", page=4, highlighted=True),

    # ---- 3sg.inan ----
    ("3sg.inan", "C"): MatrixCell("ka-", page=4),
    ("3sg.inan", "A"): MatrixCell("w-", page=4),
    ("3sg.inan", "I"): MatrixCell("ken-", page=4, highlighted=True),
    ("3sg.inan", "E"): MatrixCell("w-", page=4),
    ("3sg.inan", "O"): MatrixCell("y-", page=4),

    # ---- 1du.in ----
    ("1du.in", "C"): MatrixCell("teni-", page=4),
    ("1du.in", "A"): MatrixCell("ty-", page=4),
    ("1du.in", "I"): MatrixCell("ten-", page=4),
    ("1du.in", "E"): MatrixCell("ten-", page=4),
    ("1du.in", "O"): MatrixCell("ten-", page=4),

    # ---- 1du.ex ----
    ("1du.ex", "C"): MatrixCell("yakeni-", page=4),
    ("1du.ex", "A"): MatrixCell("yaky-", page=4),
    ("1du.ex", "I"): MatrixCell("yaken-", page=4),
    ("1du.ex", "E"): MatrixCell("yaken-", page=4),
    ("1du.ex", "O"): MatrixCell("yaken-", page=4),

    # ---- 2du ----
    ("2du", "C"): MatrixCell("seni-", page=4),
    ("2du", "A"): MatrixCell("tsy-", page=4),
    ("2du", "I"): MatrixCell("sen-", page=4),
    ("2du", "E"): MatrixCell("sen-", page=4),
    ("2du", "O"): MatrixCell("sen-", page=4),

    # ---- 3du.m / 3du.mf (book's conflated "two Ms / M&F" row) ----
    ("3du.m",  "C"): MatrixCell("hni-", page=4, highlighted=True),
    ("3du.m",  "A"): MatrixCell("hy-",  page=4, highlighted=True),
    ("3du.m",  "I"): MatrixCell("hn-",  page=4, highlighted=True),
    ("3du.m",  "E"): MatrixCell("hn-",  page=4, highlighted=True),
    ("3du.m",  "O"): MatrixCell("hn-",  page=4, highlighted=True),
    ("3du.mf", "C"): MatrixCell("hni-", page=4, highlighted=True),
    ("3du.mf", "A"): MatrixCell("hy-",  page=4, highlighted=True),
    ("3du.mf", "I"): MatrixCell("hn-",  page=4, highlighted=True),
    ("3du.mf", "E"): MatrixCell("hn-",  page=4, highlighted=True),
    ("3du.mf", "O"): MatrixCell("hn-",  page=4, highlighted=True),

    # ---- 3du.f ----
    ("3du.f", "C"): MatrixCell("keni-", page=4),
    ("3du.f", "A"): MatrixCell("ky-", page=4),
    ("3du.f", "I"): MatrixCell("ken-", page=4),
    ("3du.f", "E"): MatrixCell("ken-", page=4),
    ("3du.f", "O"): MatrixCell("ken-", page=4),

    # ---- 1pl.in ----
    ("1pl.in", "C"): MatrixCell("tewa-", page=4),
    ("1pl.in", "A"): MatrixCell("tew-", page=4),
    ("1pl.in", "I"): MatrixCell("tewen-", page=4, highlighted=True),
    ("1pl.in", "E"): MatrixCell("tew-", page=4),
    ("1pl.in", "O"): MatrixCell("ty-", page=4),

    # ---- 1pl.ex ----
    ("1pl.ex", "C"): MatrixCell("yakwa-", page=4),
    ("1pl.ex", "A"): MatrixCell("yakw-", page=4),
    ("1pl.ex", "I"): MatrixCell("yakwen-", page=4, highlighted=True),
    ("1pl.ex", "E"): MatrixCell("yakw-", page=4),
    ("1pl.ex", "O"): MatrixCell("yaky-", page=4),

    # ---- 2pl ----
    ("2pl", "C"): MatrixCell("sewa-", page=4),
    ("2pl", "A"): MatrixCell("sew-", page=4),
    ("2pl", "I"): MatrixCell("sewen-", page=4, highlighted=True),
    ("2pl", "E"): MatrixCell("sew-", page=4),
    ("2pl", "O"): MatrixCell("tsy-", page=4),

    # ---- 3pl.m / 3pl.mf (book's conflated "they Ms / Ms&Fs" row) ----
    ("3pl.m",  "C"): MatrixCell("rati-", page=4),
    ("3pl.m",  "A"): MatrixCell("ron-", page=4, highlighted=True),
    ("3pl.m",  "I"): MatrixCell("rat- / ronn-", page=4, highlighted=True),
    ("3pl.m",  "E"): MatrixCell("ronn-", page=4, highlighted=True),
    ("3pl.m",  "O"): MatrixCell("ronn-", page=4, highlighted=True),
    ("3pl.mf", "C"): MatrixCell("rati-", page=4),
    ("3pl.mf", "A"): MatrixCell("ron-", page=4, highlighted=True),
    ("3pl.mf", "I"): MatrixCell("rat- / ronn-", page=4, highlighted=True),
    ("3pl.mf", "E"): MatrixCell("ronn-", page=4, highlighted=True),
    ("3pl.mf", "O"): MatrixCell("ronn-", page=4, highlighted=True),

    # ---- 3pl.f ----
    ("3pl.f", "C"): MatrixCell("konti-", page=4),
    ("3pl.f", "A"): MatrixCell("kon-", page=4, highlighted=True),
    ("3pl.f", "I"): MatrixCell("kont- / konn-", page=4, highlighted=True),
    ("3pl.f", "E"): MatrixCell("konn-", page=4, highlighted=True),
    ("3pl.f", "O"): MatrixCell("konn-", page=4, highlighted=True),
}
