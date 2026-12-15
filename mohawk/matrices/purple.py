"""
Purple prefix matrix (someone → someone, transitive).

Source: Onkwawenna Kentyohkwa 1st Year Program 2026-2027, Unit 1,
page 8 ("Purple Prefixes – all stems").

Key: (subject_canonical_label, object_canonical_label, stem_class)
     -> MatrixCell

Stem classes: C, A, I, E, O.

Conflation expansions at transcription time:

  Row labels with comma alternatives (e.g. "she, they ➔ me") expand
  to multiple (subject, object) pairs.
  Row labels with "X / Y" (e.g. "I ➔ you two / s.o. & I ➔ you")
  expand to two direction-pairs.
  Compound subject/object phrases ("you + I" = 1du.in, "s.o. + I" =
  1du.ex, "you all & I" = 1pl.in, "they & I" = 1pl.ex, "you two/all
  + I" = 1du.in or 1pl.in, "they/s.o. + I" = 1pl.ex or 1du.ex) expand
  via the _ROW_EXPANSIONS table below.

Bidirectional pairs: p.16 lists prefixes that "work in both
directions" (also marked on the printed p.8 by an italic-rectangle
box around the cell). The reverse direction is added as a separate
entry with the same prefix value; the reverse's `note` says "reverse
of '...'" so the trace can cite where it came from.

Asterisks: the printed book has color-coded asterisks (red, blue,
black+highlight, etc.) next to some cells. The OCR collapsed them
to plain `*` / `**`. We record the asterisk count as-found in `note`
(e.g. note="*" or note="**"). The mapping of colors to footnote
numbers 8–11 is NOT confirmed. Hypothesis: red = footnote 8 (vowel
elision), blue = footnote 9 (etshe e-drop), ** = both. See
QUESTIONS_FOR_PROF Q-007.

`highlighted` is left False for Purple: the printed p.8 uses
yellow/highlight annotations that overlap with the asterisk notes,
and the OCR didn't preserve them reliably. The asterisk `note`
is the signal for Purple, not `highlighted`.

Capital initials: OCR sometimes renders initial letters uppercase
(e.g. "Kony", "Riy"). The printed book is lowercase. We lowercase
the initial during normalization. (Same policy as RED/BLUE, where
we found "Rati-"/"Konti-" in OCR was actually lowercase "rati-"/"konti-"
in print.)

Two expansions are provisional and carry a "verify" note:
  - "you/all + I ➔ her, them, s.o.": assumed 1pl.in (could also be 1du.in)
  - "they ➔ you + I, they + I": assumed 3pl.f (could be 3pl.m/mf)
See the per-entry `note` values where this applies.
"""

from __future__ import annotations

from mohawk.matrix_types import MatrixCell


# ---------------------------------------------------------------------
# Row values from p.8, in C / A / I / E / O order (verbatim from OCR).
# ---------------------------------------------------------------------

_ROW_VALUES: dict[str, tuple[str, str, str, str, str]] = {
    "I ➔ you":                     ("kon",        "kony",      "kon*",       "kony",     "Kony"),
    "I ➔ him":                     ("ri",         "riy",       "r",          "riy",      "Riy"),
    "I ➔ her, them, s.o.":         ("khe",        "khey",      "khe*",       "khey",     "Khey"),
    "I ➔ you two / s.o. & I ➔ you": ("keni",      "ky",        "ken",        "ken",      "Ken"),
    "I ➔ you all / they & I ➔ you": ("kwa",       "kw",        "kwen*",      "kw",       "Ky"),
    "you ➔ me":                    ("take*",      "takw",      "tak",        "tak",      "Tak"),
    "you ➔ him":                   ("etshe**",    "etsh*",     "etsh*",      "etsh*",    "etsh*"),
    "you ➔ her, them":             ("hshe*",      "hshey*",    "hshe",       "hshey*",   "hshey*"),
    "you ➔ them & me / you all ➔ me": ("takwa",   "takw",      "takwen*",    "takw",     "Taky"),
    "you + I ➔ him":               ("etshiteni*", "etshity*",  "etshiten*",  "etshiten*", "etshiten*"),
    "you/all + I ➔ her, them, s.o.": ("yethi",    "yethiy",    "yeth",       "yethiy",   "Yethiy"),
    "you two ➔ me, you ➔ s.o. & me": ("takeni",   "taky",      "taken",      "taken",    "Taken"),
    "you two ➔ him":               ("etshiseni*", "etshitsy*", "etshisen*",  "etshisen*", "etshisen*"),
    "you two/all + I ➔ him":       ("etshitewa*", "etshisew*", "etshitewen**", "etshitew*", "etshity*"),
    "you all ➔ him":               ("etshisewa*", "etshisew*", "etshisewen**", "etshisew*", "etshitsy*"),
    "he ➔ me":                     ("rake*",      "rakw",      "rak",        "rakw",     "Rak"),
    "he ➔ you":                    ("hya",        "hy",        "hyen*",      "hyay",     "Hyay"),
    "he ➔ him":                    ("ro",         "ro",        "ro*",        "raw",      "Ra"),
    "he ➔ her, them":              ("hshako*",    "hshako*",   "hshako**",   "hshakaw*", "hshaka*"),
    "he ➔ us two":                 ("hshonkeni*", "hshonky*",  "hshonken*",  "hshonken*", "hshonken*"),
    "he ➔ us all":                 ("hshonkwa*",  "hshonkw*",  "hshonkwen**", "hshonkw*", "hshonky*"),
    "she, they ➔ me":              ("yonke*",     "yonkw",     "yonk",       "yonkw",    "yonk"),
    "she, they ➔ you":             ("yesa",       "yes",       "yesen*",     "yes",      "yesay"),
    "she, they ➔ him":             ("ronwa",      "ronw",      "ronwen*",    "ronw",     "ronway"),
    "she, they ➔ her":             ("yontate*",   "yontat",    "yontat",     "yontat",   "yontat"),
    "she, they ➔ it, her":         ("konwa",      "konw",      "konwen*",    "konw",     "konway"),
    "she, they ➔ you two/all":     ("yetshi",     "yetshiy",   "yetsh",      "yetshiy",  "yetshiy"),
    "she, they ➔ them (Ms)":       ("ronwati",    "ronwan",    "ronwat",     "ronwat",   "ronwan"),
    "she, they ➔ them (Fs)":       ("konwati",    "konwan",    "konwat",     "konwat",   "konwan"),
    "s.o. + I ➔ him":              ("hshakeni*",  "hshaky*",   "hshaken*",   "hshaken*", "hshaken*"),
    "they + I ➔ him":              ("hshakwa*",   "hshakw*",   "hshakwen*",  "hshakw*",  "hshaky*"),
    "they/s.o. + I ➔ her, them":   ("yakhi",      "yakhiy",    "yakh",       "yakhiy",   "yakhiy"),
    "they ➔ you + I, they + I":    ("yonkhi",     "yonkhiy",   "yonkh",      "yonkhiy",  "yonkhiy"),
    "they (Ms/Ms&Fs) ➔ her, them": ("hshakoti*",  "hshakon*",  "hshakot*",   "hshakon*", "hshakotiy*"),
    "they (Fs) ➔ her, them":       ("yakoti",     "yakon",     "yakot",      "yakon",    "yakotiy"),
}


# ---------------------------------------------------------------------
# Canonical expansion per row label.
#
# Each entry is a list of (subject_canonical, object_canonical) tuples.
# Canonical labels match PERSON_LABEL_MAP: 1sg, 2sg, 3sg.m, 3sg.f,
# 3sg.inan, 3sg.indef, 1du.in, 1du.ex, 2du, 3du.m, 3du.f, 3du.mf,
# 1pl.in, 1pl.ex, 2pl, 3pl.m, 3pl.f, 3pl.mf.
# ---------------------------------------------------------------------

_ROW_EXPANSIONS: dict[str, list[tuple[str, str]]] = {
    "I ➔ you":                     [("1sg", "2sg")],
    "I ➔ him":                     [("1sg", "3sg.m")],
    "I ➔ her, them, s.o.": [
        ("1sg", "3sg.f"),
        ("1sg", "3pl.f"),
        ("1sg", "3sg.indef"),
    ],
    "I ➔ you two / s.o. & I ➔ you": [
        ("1sg", "2du"),
        ("1du.ex", "2sg"),
    ],
    "I ➔ you all / they & I ➔ you": [
        ("1sg", "2pl"),
        ("1pl.ex", "2sg"),
    ],
    "you ➔ me":                    [("2sg", "1sg")],
    "you ➔ him":                   [("2sg", "3sg.m")],
    "you ➔ her, them": [
        ("2sg", "3sg.f"),
        ("2sg", "3pl.f"),
    ],
    "you ➔ them & me / you all ➔ me": [
        ("2sg", "1pl.ex"),
        ("2pl", "1sg"),
    ],
    "you + I ➔ him":               [("1du.in", "3sg.m")],
    "you/all + I ➔ her, them, s.o.": [
        # "you/all + I" assumed 1pl.in. Provisional; could also be 1du.in.
        ("1pl.in", "3sg.f"),
        ("1pl.in", "3pl.f"),
        ("1pl.in", "3sg.indef"),
    ],
    "you two ➔ me, you ➔ s.o. & me": [
        ("2du", "1sg"),
        ("2sg", "1du.ex"),
    ],
    "you two ➔ him":               [("2du", "3sg.m")],
    "you two/all + I ➔ him":       [("1pl.in", "3sg.m")],
    "you all ➔ him":               [("2pl", "3sg.m")],
    "he ➔ me":                     [("3sg.m", "1sg")],
    "he ➔ you":                    [("3sg.m", "2sg")],
    "he ➔ him":                    [("3sg.m", "3sg.m")],
    "he ➔ her, them": [
        ("3sg.m", "3sg.f"),
        ("3sg.m", "3pl.f"),
    ],
    "he ➔ us two":                 [("3sg.m", "1du.ex")],
    "he ➔ us all":                 [("3sg.m", "1pl.ex")],
    "she, they ➔ me": [
        ("3sg.f", "1sg"),
        ("3pl.f", "1sg"),
    ],
    "she, they ➔ you": [
        ("3sg.f", "2sg"),
        ("3pl.f", "2sg"),
    ],
    "she, they ➔ him": [
        ("3sg.f", "3sg.m"),
        ("3pl.f", "3sg.m"),
    ],
    "she, they ➔ her": [
        ("3sg.f", "3sg.f"),
        ("3pl.f", "3sg.f"),
    ],
    "she, they ➔ it, her": [
        ("3sg.f", "3sg.inan"),
        ("3sg.f", "3sg.f"),
        ("3pl.f", "3sg.inan"),
        ("3pl.f", "3sg.f"),
    ],
    "she, they ➔ you two/all": [
        ("3sg.f", "2du"),
        ("3sg.f", "2pl"),
        ("3pl.f", "2du"),
        ("3pl.f", "2pl"),
    ],
    "she, they ➔ them (Ms)": [
        ("3sg.f", "3pl.m"),
        ("3pl.f", "3pl.m"),
    ],
    "she, they ➔ them (Fs)": [
        ("3sg.f", "3pl.f"),
        ("3pl.f", "3pl.f"),
    ],
    "s.o. + I ➔ him":              [("1du.ex", "3sg.m")],
    "they + I ➔ him":              [("1pl.ex", "3sg.m")],
    "they/s.o. + I ➔ her, them": [
        ("1pl.ex", "3sg.f"),
        ("1pl.ex", "3pl.f"),
        ("1du.ex", "3sg.f"),
        ("1du.ex", "3pl.f"),
    ],
    "they ➔ you + I, they + I": [
        # "they" alone assumed 3pl.f. Provisional; could also be 3pl.m.
        ("3pl.f", "1du.in"),
        ("3pl.f", "1pl.ex"),
    ],
    "they (Ms/Ms&Fs) ➔ her, them": [
        ("3pl.m", "3sg.f"),
        ("3pl.m", "3pl.f"),
        ("3pl.mf", "3sg.f"),
        ("3pl.mf", "3pl.f"),
    ],
    "they (Fs) ➔ her, them": [
        ("3pl.f", "3sg.f"),
        ("3pl.f", "3pl.f"),
    ],
}


# ---------------------------------------------------------------------
# Bidirectional reverses, per p.16 ("these prefixes work in both
# directions") and the italic-rectangle box on the printed p.8.
#
# Each entry: (reverse_subject, reverse_object, original_row_label).
# The reverse entry gets the original row's prefix values (same for
# each class), with a note recording the origin.
# ---------------------------------------------------------------------

_REVERSE_PAIRS: list[tuple[str, str, str]] = [
    ("3sg.m", "2du",  "you two ➔ him"),           # etshiseni
    ("3sg.m", "2pl",  "you all ➔ him"),           # etshisewa
    ("2du",   "3sg.f", "she, they ➔ you two/all"),  # yetshi
    ("2pl",   "3sg.f", "she, they ➔ you two/all"),
    ("2du",   "3pl.f", "she, they ➔ you two/all"),
    ("2pl",   "3pl.f", "she, they ➔ you two/all"),
]


# ---------------------------------------------------------------------
# Build the PURPLE dict
# ---------------------------------------------------------------------

_STEM_CLASSES = ("C", "A", "I", "E", "O")


def _strip_asterisk(value: str) -> tuple[str, str | None]:
    """Return (prefix, asterisk_note). Asterisks are footnote markers."""
    if value.endswith("**"):
        return value[:-2], "**"
    if value.endswith("*"):
        return value[:-1], "*"
    return value, None


def _lowercase_initial(value: str) -> str:
    """OCR renders some cells with capital initials; book is lowercase."""
    return value[0].lower() + value[1:] if value else value


PURPLE: dict[tuple[str, str, str], MatrixCell] = {}

for _label, _values in _ROW_VALUES.items():
    _pairs = _ROW_EXPANSIONS.get(_label)
    if _pairs is None:
        raise ValueError(f"missing expansion for row label: {_label!r}")
    for _subj, _obj in _pairs:
        for _stem, _val in zip(_STEM_CLASSES, _values):
            _prefix, _ast = _strip_asterisk(_val)
            _key = (_subj, _obj, _stem)
            _cell = MatrixCell(
                prefix_expression=_lowercase_initial(_prefix),
                page=8,
                note=_ast,
            )
            _existing = PURPLE.get(_key)
            if _existing is not None and _existing.prefix_expression != _cell.prefix_expression:
                # Conflict: two rows expand to the same pair with
                # different values. Keep the later (current) value,
                # record the conflict in note. See Q-008.
                _note = (
                    f"conflict: also {_existing.prefix_expression!r} "
                    f"from another row; using this value. See Q-008."
                )
                _cell = MatrixCell(
                    prefix_expression=_cell.prefix_expression,
                    page=8,
                    note=(f"{_note}; asterisk {_ast}" if _ast else _note),
                )
            PURPLE[_key] = _cell

for _subj, _obj, _orig_label in _REVERSE_PAIRS:
    for _stem, _val in zip(_STEM_CLASSES, _ROW_VALUES[_orig_label]):
        _prefix, _ast = _strip_asterisk(_val)
        _note = f"reverse of {_orig_label!r}; p.16"
        if _ast:
            _note += f"; asterisk {_ast}"
        PURPLE[(_subj, _obj, _stem)] = MatrixCell(
            prefix_expression=_lowercase_initial(_prefix),
            page=8,
            note=_note,
        )
