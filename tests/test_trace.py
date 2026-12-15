import pytest

from mohawk.person_label_map import CANONICAL
from mohawk.trace import (
    LAYERS,
    LAYER_CELL_VARIANT,
    LAYER_CURATED,
    LAYER_MATRIX_CELL,
    LAYER_PHONOLOGY,
    LAYER_PRE_PREFIX,
    LAYER_VERIFIED,
    STATUSES,
    STATUS_MACHINE,
    STATUS_PENDING,
    STATUS_PRECEDENCE,
    STATUS_TEXTBOOK,
    STATUS_UNRESOLVED,
    STATUS_VERIFIED,
    ChartRef,
    ConjugationResult,
    FormContext,
    TraceNode,
)


# ---------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------

def test_all_statuses_have_a_precedence_position():
    assert set(STATUS_PRECEDENCE) == STATUSES


def test_status_precedence_order_is_correct():
    # verified > textbook > pending > machine > unresolved
    assert STATUS_PRECEDENCE.index(STATUS_VERIFIED) < STATUS_PRECEDENCE.index(STATUS_TEXTBOOK)
    assert STATUS_PRECEDENCE.index(STATUS_TEXTBOOK) < STATUS_PRECEDENCE.index(STATUS_PENDING)
    assert STATUS_PRECEDENCE.index(STATUS_PENDING) < STATUS_PRECEDENCE.index(STATUS_MACHINE)
    assert STATUS_PRECEDENCE.index(STATUS_MACHINE) < STATUS_PRECEDENCE.index(STATUS_UNRESOLVED)


def test_layer_set_is_exactly_as_specified_in_trace_md():
    assert LAYERS == frozenset({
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

def test_form_context_minimal_construction():
    ctx = FormContext(
        root_id=1,
        root_surface="-nòn:we's",
        stem_class="C",
        verb_form_class="intransitive",
        subject=CANONICAL["1sg"],
        object=CANONICAL["3sg.inan"],
    )
    assert ctx.polarity == "affirmative"       # default
    assert ctx.tense is None
    assert ctx.aspect is None
    assert ctx.mode is None
    assert ctx.required_pre_prefixes == ()


def test_form_context_is_hashable():
    # Frozen so it can be a dict key (VerifiedOverride lookup, cache).
    ctx = FormContext(
        root_id=1,
        root_surface="-nòn:we's",
        stem_class="C",
        verb_form_class="intransitive",
        subject=CANONICAL["1sg"],
        object=CANONICAL["3sg.inan"],
    )
    d = {ctx: "some value"}
    assert d[ctx] == "some value"


# ---------------------------------------------------------------------
# ChartRef
# ---------------------------------------------------------------------

def test_chart_ref_p4_top():
    ref = ChartRef(
        page=4, color="red",
        cell_key="I | -nòn:we's",
        half="top",
    )
    assert ref.page == 4
    assert ref.half == "top"
    assert ref.pre_prefix_state is None


def test_chart_ref_unit6_te_variant():
    ref = ChartRef(
        page=179, color="blue",
        cell_key="I | -nonnyahkw",
        pre_prefix_state="te-",
    )
    assert ref.pre_prefix_state == "te-"
    assert ref.half is None


# ---------------------------------------------------------------------
# TraceNode
# ---------------------------------------------------------------------

def test_trace_node_minimal():
    node = TraceNode(
        step=3,
        operation="select_cell",
        layer=LAYER_MATRIX_CELL,
        input="",
        output="ke-",
        note="Red chart (p.4 top), row I, column -C",
        chart_ref=ChartRef(page=4, color="red",
                           cell_key="I | -nòn:we's", half="top"),
    )
    assert node.step == 3
    assert node.rule_ref is None
    assert node.override_ref is None


def test_trace_node_with_rule_ref():
    node = TraceNode(
        step=4,
        operation="apply_rule",
        layer=LAYER_CELL_VARIANT,
        input="ke-",
        output="k-",
        note="Root starts with h; weak-e drop",
        rule_ref="R-P5-1",
    )
    assert node.rule_ref == "R-P5-1"


def test_trace_node_with_override_ref():
    node = TraceNode(
        step=7,
        operation="apply_lookup",
        layer=LAYER_VERIFIED,
        input="tewakhwihshenhé:yon",
        output="tewakhwihshenhéyon",
        note="Verified override from Speaker A, 2024-11-14",
        override_ref="1288",
    )
    assert node.override_ref == "1288"


# ---------------------------------------------------------------------
# ConjugationResult
# ---------------------------------------------------------------------

def _sample_trace() -> tuple[TraceNode, ...]:
    return (
        TraceNode(
            step=3, operation="select_cell", layer=LAYER_MATRIX_CELL,
            input="", output="ke-",
            note="Red (p.4 top), I | -nòn:we's",
            chart_ref=ChartRef(page=4, color="red",
                               cell_key="I | -nòn:we's", half="top"),
        ),
        TraceNode(
            step=5, operation="concatenate", layer=LAYER_MATRIX_CELL,
            input="ke- + -nòn:we's", output="kenòn:we's",
            note="Person prefix + root",
        ),
    )


def test_conjugation_result_textbook():
    result = ConjugationResult(
        form="kenòn:we's",
        trace=_sample_trace(),
        status=STATUS_TEXTBOOK,
        source_ref="p.4",
    )
    assert result.form == "kenòn:we's"
    assert result.status == STATUS_TEXTBOOK
    assert result.source_ref == "p.4"
    assert len(result.trace) == 2


def test_conjugation_result_is_frozen():
    result = ConjugationResult(
        form="kenòn:we's",
        trace=_sample_trace(),
        status=STATUS_TEXTBOOK,
        source_ref="p.4",
    )
    with pytest.raises(Exception):
        result.form = "wakenòn:we's"  # type: ignore[misc]


def test_conjugation_result_rejects_unknown_status():
    with pytest.raises(ValueError, match="unknown status"):
        ConjugationResult(
            form="kenòn:we's",
            trace=(),
            status="made-up-status",
        )


def test_conjugation_result_unresolved_must_have_empty_form():
    with pytest.raises(ValueError, match="unresolved"):
        ConjugationResult(
            form="kenòn:we's",   # non-empty, but status is unresolved
            trace=(),
            status=STATUS_UNRESOLVED,
        )


def test_conjugation_result_unresolved_with_empty_form_is_ok():
    result = ConjugationResult(
        form="",
        trace=(),
        status=STATUS_UNRESOLVED,
    )
    assert result.form == ""
    assert result.source_ref is None


def test_conjugation_result_verified_carries_speaker():
    result = ConjugationResult(
        form="wakenòn:we's",
        trace=_sample_trace(),
        status=STATUS_VERIFIED,
        source_ref="Speaker A (2024-11-14)",
    )
    assert result.status == STATUS_VERIFIED
    assert "Speaker A" in result.source_ref
