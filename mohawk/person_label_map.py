"""
Person label map for the Mohawk verb generator.

Maps chart labels (what the textbook prints) and shorthand labels
(what earlier code and handoff notes used) to canonical PersonLabel
objects that the engine uses internally.

Scope:
  - Person labels only: subjects, objects, and direction-pairs.
  - Includes free-pronoun labels ("i:'i", "aónha") because they
    resolve to the same PersonLabel space.
  - Does NOT include tense / aspect / polarity labels; those live in
    FormContext (see reference/TRACE.md).

Three words matter and are used strictly:
  term  = a word the book uses (e.g. "two Ms / M&F", "perfective")
  label = a name for a person or direction-pair ("3sg.m", "1du.in")
  form  = a conjugated word ("wakenòn:we's")

Label contract:
  The canonical label strings in CANONICAL are a FROZEN contract.
  They appear in DB rows (VerifiedOverride.person_pair), in traces
  (chart_ref.cell_key), and in every golden test fixture. Do not
  rename them without a coordinated migration.

  Enum members, ALIASES, and CHART_OVERRIDES are free to change;
  they are implementation details around the canonical strings.

See reference/PERSON_LABEL_MAP.md for the full reference,
reference/GLOSSARY.md for definitions, reference/QUESTIONS_FOR_PROF.md
for open verification items.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import FrozenSet, Optional


# ---------------------------------------------------------------------
# Feature enums (closed sets — adding a member is a schema change)
# ---------------------------------------------------------------------

class Person(Enum):
    FIRST = 1
    SECOND = 2
    THIRD = 3


class Number(Enum):
    SINGULAR = "sg"
    DUAL = "du"
    PLURAL = "pl"


class Gender(Enum):
    MASCULINE = "m"
    FEMININE = "f"
    MIXED = "mf"      # mixed male-and-female; only valid at third-person
                      # dual and plural
    NONE = "none"     # first/second person, third-person singular, or
                      # not applicable


class Animacy(Enum):
    ANIMATE = "anim"      # a person
    INANIMATE = "inan"    # anything non-human, including animals
    NONE = "none"


class Clusivity(Enum):
    INCLUSIVE = "in"
    EXCLUSIVE = "ex"
    NONE = "none"


class Definiteness(Enum):
    DEFINITE = "def"
    INDEFINITE = "indef"   # the book's "s.o."
    NONE = "none"


# ---------------------------------------------------------------------
# PersonLabel
# ---------------------------------------------------------------------

@dataclass(frozen=True)
class PersonLabel:
    person: Person
    number: Number
    gender: Gender = Gender.NONE
    animacy: Animacy = Animacy.NONE
    clusivity: Clusivity = Clusivity.NONE
    definiteness: Definiteness = Definiteness.NONE

    def __str__(self) -> str:
        """
        Canonical label string, e.g. "1sg", "3sg.m", "1du.in", "3pl.mf".

        This string is a frozen contract (see module docstring).
        Every canonical label round-trips through lookup().
        """

        label = f"{self.person.value}{self.number.value}"
        if self.gender is not Gender.NONE:
            label += f".{self.gender.value}"
        if self.clusivity is not Clusivity.NONE:
            label += f".{self.clusivity.value}"
        # Animacy is suppressed when definiteness is INDEFINITE:
        # "3sg.indef" (someone) implies animate by definition, and
        # spelling it "3sg.anim.indef" adds noise without adding
        # information. See PERSON_LABEL_MAP.md, "Label contract".
        if (
            self.animacy is not Animacy.NONE
            and self.definiteness is not Definiteness.INDEFINITE
        ):
            label += f".{self.animacy.value}"
        if self.definiteness is not Definiteness.NONE:
            label += f".{self.definiteness.value}"
        return label

# ---------------------------------------------------------------------
# Canonical labels (FROZEN contract)
# ---------------------------------------------------------------------

CANONICAL: dict[str, PersonLabel] = {
    # Singular
    "1sg":       PersonLabel(Person.FIRST,  Number.SINGULAR),
    "2sg":       PersonLabel(Person.SECOND, Number.SINGULAR),
    "3sg.m":     PersonLabel(Person.THIRD,  Number.SINGULAR, Gender.MASCULINE),
    "3sg.f":     PersonLabel(Person.THIRD,  Number.SINGULAR, Gender.FEMININE),
    "3sg.anim":  PersonLabel(Person.THIRD,  Number.SINGULAR, animacy=Animacy.ANIMATE),
    "3sg.inan":  PersonLabel(Person.THIRD,  Number.SINGULAR, animacy=Animacy.INANIMATE),
    "3sg.indef": PersonLabel(
        Person.THIRD, Number.SINGULAR,
        animacy=Animacy.ANIMATE, definiteness=Definiteness.INDEFINITE,
    ),

    # Dual
    "1du.in":    PersonLabel(Person.FIRST,  Number.DUAL, clusivity=Clusivity.INCLUSIVE),
    "1du.ex":    PersonLabel(Person.FIRST,  Number.DUAL, clusivity=Clusivity.EXCLUSIVE),
    "2du":       PersonLabel(Person.SECOND, Number.DUAL),
    "3du.m":     PersonLabel(Person.THIRD,  Number.DUAL, Gender.MASCULINE),
    "3du.f":     PersonLabel(Person.THIRD,  Number.DUAL, Gender.FEMININE),
    "3du.mf":    PersonLabel(Person.THIRD,  Number.DUAL, Gender.MIXED),

    # Plural
    "1pl.in":    PersonLabel(Person.FIRST,  Number.PLURAL, clusivity=Clusivity.INCLUSIVE),
    "1pl.ex":    PersonLabel(Person.FIRST,  Number.PLURAL, clusivity=Clusivity.EXCLUSIVE),
    "2pl":       PersonLabel(Person.SECOND, Number.PLURAL),
    "3pl.m":     PersonLabel(Person.THIRD,  Number.PLURAL, Gender.MASCULINE),
    "3pl.f":     PersonLabel(Person.THIRD,  Number.PLURAL, Gender.FEMININE),
    "3pl.mf":    PersonLabel(Person.THIRD,  Number.PLURAL, Gender.MIXED),
}


# ---------------------------------------------------------------------
# Aliases (shorthand / handoff / free-pronoun labels -> canonical)
#
# Every value here MUST be a key in CANONICAL. Enforced by _self_check().
# ---------------------------------------------------------------------

ALIASES: dict[str, str] = {
    # Handoff / earlier-code shorthand
    "1sg":    "1sg",
    "2sg":    "2sg",
    "3m":     "3sg.m",
    "3f":     "3sg.f",
    "3n":     "3sg.inan",        # old shorthand for the "3n" object
    "1du.in": "1du.in",
    "1du.ex": "1du.ex",
    "1pl.in": "1pl.in",
    "1pl.ex": "1pl.ex",
    "2du":    "2du",
    "2pl":    "2pl",
    "3pl.m":  "3pl.m",
    "3pl.f":  "3pl.f",
    "3pl.mf": "3pl.mf",

    # Free-pronoun labels (p.3) that resolve to a single canonical
    # label when number is unambiguous. Ambiguous ones (e.g. "i:'i"
    # can be 1sg, 1du.in, or 1pl.in) are NOT aliased here; callers
    # must narrow number first.
    "ne'e":  "3sg.inan",      # "it", non-living; default inanimate
    "aónha": "3sg.inan",      # TODO Q-001: living-"it" case

    # Chart labels that are unambiguous in isolation (1:1)
    "I":           "1sg",
    "me":          "1sg",
    "my":          "1sg",
    "you":         "2sg",
    "he":          "3sg.m",
    "him":         "3sg.m",
    "his":         "3sg.m",
    "she":         "3sg.f",
    "her":         "3sg.f",
    "it":          "3sg.inan",
    "you & I":     "1du.in",
    "s.o. & I":    "1du.ex",
    "you two":     "2du",
    "you all & I": "1pl.in",
    "they & I":    "1pl.ex",
    "all of you":  "2pl",
    "you all":     "2pl",
    "they Ms":     "3pl.m",
    "they Fs":     "3pl.f",
    "THEY Ms":     "3pl.m",
    "THEY Fs":     "3pl.f",
    "two Ms":      "3du.m",     # p.6 / p.7: third person
    "two Fs":      "3du.f",
    "s.o.":        "3sg.indef",

    # "2 Ms" / "2 Fs" in paradigm tables mean third-person dual
    # (masculine / feminine) — the same "two Ms" pattern from p.4
    # where "2" means "two" not "second person." Confusing but
    # consistent. See reference/PERSON_LABEL_MAP.md.
    "2 Ms":   "3du.m",
    "2 Fs":   "3du.f",
}


# ---------------------------------------------------------------------
# Chart-specific overrides
#
# Some chart labels are ambiguous in isolation. The chart disambiguates.
# lookup() consults this only when the caller passes chart=.
# Values are FROZENSETS because a chart can conflate several
# canonical labels into one cell.
# ---------------------------------------------------------------------

CHART_OVERRIDES: dict[str, dict[str, FrozenSet[str]]] = {
    "p4_top": {
        "two Ms / M&F":  frozenset({"3du.m", "3du.mf"}),
        "they Ms/Ms&Fs": frozenset({"3pl.m", "3pl.mf"}),
    },
    "p4_bottom": {
        "you & I":     frozenset({"1du.in", "1du.ex"}),
        "you all & I": frozenset({"1pl.in", "1pl.ex"}),
    },
    "p6": {
        "two Ms":  frozenset({"3du.m"}),
        "they Ms": frozenset({"3pl.m"}),
    },
    "p7": {
        "two Ms / M&F": frozenset({"3du.m", "3du.mf"}),
    },
    "p8": {
        "she, they":           frozenset({"3sg.f", "3pl.f"}),
        "you two/all":         frozenset({"2du", "2pl"}),
        "they, s.o.":          frozenset({"3pl.m", "3sg.indef"}),
        "they (Ms/Ms&Fs)":     frozenset({"3pl.m", "3pl.mf"}),
        "they (Fs)":           frozenset({"3pl.f"}),
        "I > her, them, s.o.": frozenset({"3sg.f", "3pl.f", "3sg.indef"}),
    },
}


# ---------------------------------------------------------------------
# lookup
# ---------------------------------------------------------------------

def lookup(label: str, chart: Optional[str] = None) -> FrozenSet[PersonLabel]:
    """
    Resolve a chart label or shorthand label to its canonical
    PersonLabel(s).

    - An unambiguous label returns a one-element frozenset.
    - A chart-conflated label returns a multi-element frozenset;
      the caller (matrix selection) picks the cell by (person_pair,
      chart) and uses the chart's own cell key.
    - Direction-pair labels ("1sg->2sg") go through lookup_pair().

    Raises KeyError if the label is unknown. That is a data bug
    (a label in the book we haven't mapped yet), not a runtime
    condition; callers should fail loudly so we notice.
    """
    if chart is not None and label in CHART_OVERRIDES.get(chart, {}):
        return frozenset(CANONICAL[name] for name in CHART_OVERRIDES[chart][label])

    if label in ALIASES:
        return frozenset({CANONICAL[ALIASES[label]]})

    if label in CANONICAL:
        return frozenset({CANONICAL[label]})
    # Case-insensitive fallback for labels that vary in capitalization
    # across the source ("You" vs "you", "He" vs "he", ...). Only
    # fires if no exact match was found.
    lowered = label.lower()
    if lowered != label and lowered in ALIASES:
        return frozenset({CANONICAL[ALIASES[lowered]]})

    raise KeyError(
        f"unknown person label: {label!r} (chart={chart!r}); "
        f"if this is a new chart label, add it to ALIASES or "
        f"CHART_OVERRIDES and note the source page"
    )


# ---------------------------------------------------------------------
# lookup_pair (direction pairs)
#
# Too many combinations to enumerate; parse and look up each side.
# ---------------------------------------------------------------------

def lookup_pair(pair: str) -> tuple[PersonLabel, PersonLabel]:
    """
    Parse a direction-pair label ("1sg->2sg", "3sg.f->1pl.ex",
    "I ➔ her") and return (subject, object) as PersonLabels.

    Accepts "->" and the two Unicode arrows the book uses ("→", "➔").
    """
    for arrow in ("->", "→", "➔"):
        if arrow in pair:
            subject_text, object_text = pair.split(arrow, 1)
            subject = _unwrap_single(lookup(subject_text.strip()))
            obj = _unwrap_single(lookup(object_text.strip()))
            return subject, obj
    raise ValueError(f"not a direction pair: {pair!r}")


def _unwrap_single(label_set: FrozenSet[PersonLabel]) -> PersonLabel:
    """
    Return the sole PersonLabel in a one-element set.

    Raises ValueError if the set is empty or has more than one
    element — meaning the caller passed an ambiguous label without
    the chart context needed to disambiguate it.
    """
    if len(label_set) != 1:
        raise ValueError(
            f"expected exactly one canonical label, got {label_set!r}; "
            f"a chart= argument is required to disambiguate"
        )
    return next(iter(label_set))


# ---------------------------------------------------------------------
# Self-check
# ---------------------------------------------------------------------

def _self_check() -> None:
    """
    Verify internal consistency of CANONICAL, ALIASES, CHART_OVERRIDES.
    Called at import by __init__.py and by the test suite.
    """
    for name, person_label in CANONICAL.items():
        assert str(person_label) == name, (
            f"__str__ mismatch: {name!r} -> {str(person_label)!r}"
        )

    for alias, target in ALIASES.items():
        assert target in CANONICAL, (
            f"alias {alias!r} -> unknown canonical label {target!r}"
        )

    for chart_name, chart_table in CHART_OVERRIDES.items():
        for cell_label, targets in chart_table.items():
            for target in targets:
                assert target in CANONICAL, (
                    f"chart {chart_name!r} / label {cell_label!r} "
                    f"-> unknown canonical label {target!r}"
                )
