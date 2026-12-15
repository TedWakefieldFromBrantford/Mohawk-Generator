"""
Blue prefix matrix (something → someone, patient → agent).

Source: Onkwawenna Kentyohkwa 1st Year Program 2026-2027, Unit 1,
page 4 (bottom grid, "RED and BLUE prefixes — all stems").
Cross-checked against page 7 (standalone Blue chart).

Key: (person_canonical_label, stem_class) -> MatrixCell
Stem classes: C, A, I, E, O.

Conflations expanded (each canonical label gets its own entry):
  - 1du.in = 1du.ex   (both get yonkeni-/yonky-/yonken-...)
  - 1pl.in = 1pl.ex   (both get yonkwa-/yonkw-/yonkwen-...)
  - 3du.m = 3du.mf = 3pl.m = 3pl.mf  (all get roti-/ron-/rot-...)
  - 3du.f = 3pl.f     (both get yoti-/yon-/yot-...)

These collapse groups are properties of the Blue chart; the Red chart
distinguishes them. Matrix expands to distinct entries (same value)
so lookup is uniform across charts.

highlighted=True marks the 10 cells that are yellow in the printed
bottom grid (user-confirmed):
  A stem: he (3sg.m), she (3sg.f), it (3sg.inan)
  I stem: you (2sg), he (3sg.m), she (3sg.f), it (3sg.inan),
          you all & I (1pl.in), they & I (1pl.ex), all of you (2pl)

Total: 17 persons × 5 classes = 85 entries.
"""

from __future__ import annotations

from mohawk.matrix_types import MatrixCell

BLUE: dict[tuple[str, str], MatrixCell] = {
    # ---- 1sg ----
    ("1sg", "C"): MatrixCell("wake-", page=4),
    ("1sg", "A"): MatrixCell("wak-", page=4),
    ("1sg", "I"): MatrixCell("wak-", page=4),
    ("1sg", "E"): MatrixCell("wak-", page=4),
    ("1sg", "O"): MatrixCell("wak-", page=4),

    # ---- 2sg ----
    ("2sg", "C"): MatrixCell("sa-", page=4),
    ("2sg", "A"): MatrixCell("s-", page=4),
    ("2sg", "I"): MatrixCell("sen-", page=4, highlighted=True),
    ("2sg", "E"): MatrixCell("s-", page=4),
    ("2sg", "O"): MatrixCell("s-", page=4),

    # ---- 3sg.m ----
    ("3sg.m", "C"): MatrixCell("ro-", page=4),
    ("3sg.m", "A"): MatrixCell("ro-", page=4, highlighted=True),
    ("3sg.m", "I"): MatrixCell("ro-", page=4, highlighted=True),
    ("3sg.m", "E"): MatrixCell("raw-", page=4),
    ("3sg.m", "O"): MatrixCell("ra-", page=4),

    # ---- 3sg.f ----
    ("3sg.f", "C"): MatrixCell("yako-", page=4),
    ("3sg.f", "A"): MatrixCell("yako-", page=4, highlighted=True),
    ("3sg.f", "I"): MatrixCell("yako-", page=4, highlighted=True),
    ("3sg.f", "E"): MatrixCell("yakaw-", page=4),
    ("3sg.f", "O"): MatrixCell("yaka-", page=4),

    # ---- 3sg.inan ----
    ("3sg.inan", "C"): MatrixCell("yo-", page=4),
    ("3sg.inan", "A"): MatrixCell("yo-", page=4, highlighted=True),
    ("3sg.inan", "I"): MatrixCell("yo-", page=4, highlighted=True),
    ("3sg.inan", "E"): MatrixCell("yaw-", page=4),
    ("3sg.inan", "O"): MatrixCell("ya-", page=4),

    # ---- 1du.in (Blue: 1du.in = 1du.ex, same values) ----
    ("1du.in", "C"): MatrixCell("yonkeni-", page=4),
    ("1du.in", "A"): MatrixCell("yonky-", page=4),
    ("1du.in", "I"): MatrixCell("yonken-", page=4),
    ("1du.in", "E"): MatrixCell("yonken-", page=4),
    ("1du.in", "O"): MatrixCell("yonken-", page=4),

    # ---- 1du.ex ----
    ("1du.ex", "C"): MatrixCell("yonkeni-", page=4),
    ("1du.ex", "A"): MatrixCell("yonky-", page=4),
    ("1du.ex", "I"): MatrixCell("yonken-", page=4),
    ("1du.ex", "E"): MatrixCell("yonken-", page=4),
    ("1du.ex", "O"): MatrixCell("yonken-", page=4),

    # ---- 2du ----
    ("2du", "C"): MatrixCell("seni-", page=4),
    ("2du", "A"): MatrixCell("tsy-", page=4),
    ("2du", "I"): MatrixCell("sen-", page=4),
    ("2du", "E"): MatrixCell("sen-", page=4),
    ("2du", "O"): MatrixCell("sen-", page=4),

    # ---- 3du.m / 3du.mf / 3pl.m / 3pl.mf (Blue: all four collapse) ----
    ("3du.m",  "C"): MatrixCell("roti-", page=4),
    ("3du.m",  "A"): MatrixCell("ron-", page=4),
    ("3du.m",  "I"): MatrixCell("rot-", page=4),
    ("3du.m",  "E"): MatrixCell("ron-", page=4),
    ("3du.m",  "O"): MatrixCell("ron-", page=4),
    ("3du.mf", "C"): MatrixCell("roti-", page=4),
    ("3du.mf", "A"): MatrixCell("ron-", page=4),
    ("3du.mf", "I"): MatrixCell("rot-", page=4),
    ("3du.mf", "E"): MatrixCell("ron-", page=4),
    ("3du.mf", "O"): MatrixCell("ron-", page=4),
    ("3pl.m",  "C"): MatrixCell("roti-", page=4),
    ("3pl.m",  "A"): MatrixCell("ron-", page=4),
    ("3pl.m",  "I"): MatrixCell("rot-", page=4),
    ("3pl.m",  "E"): MatrixCell("ron-", page=4),
    ("3pl.m",  "O"): MatrixCell("ron-", page=4),
    ("3pl.mf", "C"): MatrixCell("roti-", page=4),
    ("3pl.mf", "A"): MatrixCell("ron-", page=4),
    ("3pl.mf", "I"): MatrixCell("rot-", page=4),
    ("3pl.mf", "E"): MatrixCell("ron-", page=4),
    ("3pl.mf", "O"): MatrixCell("ron-", page=4),

    # ---- 3du.f / 3pl.f (Blue: both collapse) ----
    ("3du.f", "C"): MatrixCell("yoti-", page=4),
    ("3du.f", "A"): MatrixCell("yon-", page=4),
    ("3du.f", "I"): MatrixCell("yot-", page=4),
    ("3du.f", "E"): MatrixCell("yon-", page=4),
    ("3du.f", "O"): MatrixCell("yon-", page=4),
    ("3pl.f", "C"): MatrixCell("yoti-", page=4),
    ("3pl.f", "A"): MatrixCell("yon-", page=4),
    ("3pl.f", "I"): MatrixCell("yot-", page=4),
    ("3pl.f", "E"): MatrixCell("yon-", page=4),
    ("3pl.f", "O"): MatrixCell("yon-", page=4),

    # ---- 1pl.in (Blue: 1pl.in = 1pl.ex, same values) ----
    ("1pl.in", "C"): MatrixCell("yonkwa-", page=4),
    ("1pl.in", "A"): MatrixCell("yonkw-", page=4),
    ("1pl.in", "I"): MatrixCell("yonkwen-", page=4, highlighted=True),
    ("1pl.in", "E"): MatrixCell("yonkw-", page=4),
    ("1pl.in", "O"): MatrixCell("yonky-", page=4),

    # ---- 1pl.ex ----
    ("1pl.ex", "C"): MatrixCell("yonkwa-", page=4),
    ("1pl.ex", "A"): MatrixCell("yonkw-", page=4),
    ("1pl.ex", "I"): MatrixCell("yonkwen-", page=4, highlighted=True),
    ("1pl.ex", "E"): MatrixCell("yonkw-", page=4),
    ("1pl.ex", "O"): MatrixCell("yonky-", page=4),

    # ---- 2pl ----
    ("2pl", "C"): MatrixCell("sewa-", page=4),
    ("2pl", "A"): MatrixCell("sew-", page=4),
    ("2pl", "I"): MatrixCell("sewen-", page=4, highlighted=True),
    ("2pl", "E"): MatrixCell("sew-", page=4),
    ("2pl", "O"): MatrixCell("tsy-", page=4),
}
