"""
Trace types for the Mohawk verb generator.

The trace is a pedagogical artifact, not a debug log. It must let a
student or instructor answer: "why is this form what it is, and can
I trust it?" See reference/TRACE.md for the full specification.

This module defines four data types, all immutable:

  FormContext        — the input to a conjugation (what to conjugate)
  ChartRef           — a citation of a chart cell (where the prefix came from)
  TraceNode          — one step in the derivation (how we got here)
  ConjugationResult  — the output (form + trace + status + source)

The five status values (machine / textbook / verified / pending /
unresolved) are string constants in STATUSES, not an Enum, because
they appear verbatim in traces, DB rows, and the UX, and string
constants are the stable contract (see PERSON_LABEL_MAP.md, "Label
contract"). Enums can wrap them later; strings cannot drift silently.

See reference/TRACE.md for the seven-step assembly each ConjugationResult
records, the worked examples, and the status-precedence rules.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import FrozenSet, Optional

from mohawk.person_label_map import PersonLabel


# ---------------------------------------------------------------------
# Status values
#
# These are the badges shown in the UX. Frozen contract, like the
# canonical person labels.
# ---------------------------------------------------------------------

STATUS_MACHINE = "machine"        # engine produced; not yet cross-checked
STATUS_TEXTBOOK = "textbook"      # matches a printed form (page in source_ref)
STATUS_VERIFIED = "verified"      # fluent speaker confirmed
STATUS_PENDING = "pending"        # engine is unsure, or speakers disagree
STATUS_UNRESOLVED = "unresolved"  # no form generated; gap

STATUSES: FrozenSet[str] = frozenset({
    STATUS_MACHINE,
    STATUS_TEXTBOOK,
    STATUS_VERIFIED,
    STATUS_PENDING,
    STATUS_UNRESOLVED,
})

# Precedence for assigning a status, highest first. See TRACE.md
# "Precedence for status" for the rationale.
STATUS_PRECEDENCE: tuple[str, ...] = (
    STATUS_VERIFIED,
    STATUS_TEXTBOOK,
    STATUS_PENDING,
    STATUS_MACHINE,
    STATUS_UNRESOLVED,
)


# ---------------------------------------------------------------------
# Layer values
#
# Which stage of the seven-step assembly a TraceNode belongs to.
# The names match TRACE.md and RULES.md's "Layer" lines.
# ---------------------------------------------------------------------

LAYER_PRE_PREFIX = "pre_prefix"      # step 1–2, Group PP rules
LAYER_CELL_VARIANT = "cell_variant"  # step 4, Group P5 rules
LAYER_MATRIX_CELL = "matrix_cell"    # step 3, the cell lookup itself
LAYER_PHONOLOGY = "phonology"        # step 6, Groups P6–P13
LAYER_CURATED = "curated"            # step 7a, curated exception table
LAYER_VERIFIED = "verified"          # step 7b, VerifiedOverride table

LAYERS: FrozenSet[str] = frozenset({
    LAYER_PRE_PREFIX,
    LAYER_CELL_VARIANT,
    LAYER_MATRIX_CELL,
    LAYER_PHONOLOGY,
    LAYER_CURATED,
    LAYER_VERIFIED,
})


# ---------------------------------------------------------------------
# FormContext
# ---------------------------------------------------------------------

@dataclass(frozen=True)
class FormContext:
    """
    Input to a conjugation: what to conjugate.

    Frozen so it can be used as a dict key (e.g. when caching
    ConjugationResults, or when keying a VerifiedOverride row).

    Fields that are genuinely optional are Optional[...] rather than
    empty-string defaults, so a caller omitting them is explicit.

    `root_id` is a DB primary key; `root_surface` is the human-readable
    root string ("-nòn:we's"). Both are stored because trace nodes
    display the surface and tests correlate on the id.
    """

    root_id: int
    root_surface: str
    stem_class: str              # "C" | "A" | "I" | "E" | "O" | "EN" | "ON"
    verb_form_class: str         # "intransitive" | "transitive" | "stative"
                                 # | "active" | "te_verb" | "t_verb"

    subject: PersonLabel
    object: Optional[PersonLabel] = None

    tense: Optional[str] = None      # "present" | "past" | "future"
                                     # | "conditional" | "command"
    aspect: Optional[str] = None     # "habitual" | "perfective" | "definite"
                                     # | "indefinite" | "progressive"
    polarity: str = "affirmative"    # "affirmative" | "negative"
    mode: Optional[str] = None       # "when" (shi-)

    # Roots that require a specific pre-prefix regardless of tense/aspect
    # (Unit 6's te- / t- roots). Empty tuple means "no required pre-prefix."
    required_pre_prefixes: tuple[str, ...] = ()


# ---------------------------------------------------------------------
# ChartRef
# ---------------------------------------------------------------------

@dataclass(frozen=True)
class ChartRef:
    """
    A citation of a chart cell.

    `page` is the printed page number (int) so traces can say "p.4".
    `color` is the pedagogical color name ("red" / "blue" / "purple"
    / "lightblue") as an annotation, not a dispatch key. See
    PERSON_LABEL_MAP.md for why color is annotation, not routing.
    `cell_key` is the chart's own row/column label, verbatim
    ("I | -nòn:we's", "two Ms / M&F | -ata'karí:te").
    `half` is "top" or "bottom" for p.4 (Red on top, Blue on bottom);
    None for charts that don't stack.
    `pre_prefix_state` is "te-" / "t-" / None for Unit 6 chart variants,
    which change the cell strings without changing the chart's shape.
    """

    page: int
    color: str
    cell_key: str
    half: Optional[str] = None
    pre_prefix_state: Optional[str] = None


# ---------------------------------------------------------------------
# TraceNode
# ---------------------------------------------------------------------

@dataclass(frozen=True)
class TraceNode:
    """
    One step in a conjugation's derivation.

    `step` is the integer step in the seven-step assembly (1–7),
    matching TRACE.md. Multiple nodes may share a step (e.g. several
    phonology rules firing in sequence).
    `operation` is the human-readable action ("select_cell",
    "apply_rule", "compose_pre_prefix", "apply_phonology",
    "apply_lookup").
    `layer` is one of LAYERS.
    `chart_ref` is present when the node cites a chart cell.
    `rule_ref` is present when a Group P5 / P6–P13 / PP / LEX rule fired.
    `override_ref` is present when a VerifiedOverride row fired
    (DB row id as a string, so traces serialize cleanly to JSON).
    `input` and `output` are the strings before and after this step.
    `note` is student-facing prose.
    """

    step: int
    operation: str
    layer: str
    input: str
    output: str
    note: str
    chart_ref: Optional[ChartRef] = None
    rule_ref: Optional[str] = None
    override_ref: Optional[str] = None


# ---------------------------------------------------------------------
# ConjugationResult
# ---------------------------------------------------------------------

@dataclass(frozen=True)
class ConjugationResult:
    """
    Output of a conjugation.

    `form` is the final conjugated word ("" if status is "unresolved").
    `trace` is the full derivation, ordered by step.
    `status` is one of STATUSES.
    `source_ref` is the provenance string:
      - for textbook: "p.4" or "p.7" (page number as it appears)
      - for verified: "<speaker name> (<date>)"
      - for pending:  the rule id or "multi-speaker disagreement"
      - otherwise:    None

    Frozen so callers can't accidentally mutate a result mid-render.
    """

    form: str
    trace: tuple[TraceNode, ...]
    status: str
    source_ref: Optional[str] = None

    def __post_init__(self) -> None:
        if self.status not in STATUSES:
            raise ValueError(
                f"unknown status {self.status!r}; "
                f"must be one of {sorted(STATUSES)}"
            )
        if self.status == STATUS_UNRESOLVED and self.form != "":
            raise ValueError(
                "unresolved results must have form=''; "
                f"got {self.form!r}"
            )
