import pytest

from mohawk.person_label_map import (
    ALIASES,
    CANONICAL,
    CHART_OVERRIDES,
    Animacy,
    Clusivity,
    Definiteness,
    Gender,
    Number,
    Person,
    _self_check,
    lookup,
    lookup_pair,
)


def test_self_check_passes():
    _self_check()


# ---------------------------------------------------------------------
# Canonical label contract
# ---------------------------------------------------------------------

def test_canonical_labels_round_trip_through_str():
    for name, person_label in CANONICAL.items():
        assert str(person_label) == name


def test_canonical_label_set_is_exactly_as_expected():
    # Guards against accidental additions / removals. Update only with
    # a coordinated migration (see module docstring "Label contract").
    expected = {
        "1sg", "2sg",
        "3sg.m", "3sg.f", "3sg.anim", "3sg.inan", "3sg.indef",
        "1du.in", "1du.ex", "2du",
        "3du.m", "3du.f", "3du.mf",
        "1pl.in", "1pl.ex", "2pl",
        "3pl.m", "3pl.f", "3pl.mf",
    }
    assert set(CANONICAL) == expected


# ---------------------------------------------------------------------
# Structural invariants (encode the linguistic facts we confirmed)
# ---------------------------------------------------------------------

def test_animals_are_inanimate():
    # Instructor: animals get the inanimate treatment. There is no
    # distinct canonical label for "animal as third singular"; a dog
    # subject resolves to 3sg.inan. The absence of an animal label
    # is the encoding of the rule. See QUESTIONS_FOR_PROF.md Q-001
    # for the related "aónha" open question.
    assert "3sg.animal" not in CANONICAL
    assert "3sg.anml" not in CANONICAL


def test_1sg_has_no_clusivity():
    assert "1sg.in" not in CANONICAL
    assert "1sg.ex" not in CANONICAL


def test_second_person_has_no_gender():
    for name in CANONICAL:
        if name.startswith("2"):
            assert ".m" not in name and ".f" not in name and ".mf" not in name, name


def test_mixed_gender_only_at_third_person_dual_and_plural():
    for name, person_label in CANONICAL.items():
        if person_label.gender is Gender.MIXED:
            assert person_label.person is Person.THIRD, name
            assert person_label.number in (Number.DUAL, Number.PLURAL), name


def test_animate_and_inanimate_are_distinct_labels():
    assert CANONICAL["3sg.anim"] != CANONICAL["3sg.inan"]
    assert CANONICAL["3sg.anim"].animacy is Animacy.ANIMATE
    assert CANONICAL["3sg.inan"].animacy is Animacy.INANIMATE


def test_indefinite_is_animate_singular_third():
    indef = CANONICAL["3sg.indef"]
    assert indef.person is Person.THIRD
    assert indef.number is Number.SINGULAR
    assert indef.animacy is Animacy.ANIMATE
    assert indef.definiteness is Definiteness.INDEFINITE


# ---------------------------------------------------------------------
# Aliases
# ---------------------------------------------------------------------

def test_every_alias_targets_a_canonical_label():
    for alias, target in ALIASES.items():
        assert target in CANONICAL, f"{alias!r} -> {target!r}"


def test_old_handoff_shorthand_resolves():
    assert lookup("3m") == frozenset({CANONICAL["3sg.m"]})
    assert lookup("3f") == frozenset({CANONICAL["3sg.f"]})
    assert lookup("3n") == frozenset({CANONICAL["3sg.inan"]})


def test_textbook_singular_labels_resolve():
    assert lookup("I") == frozenset({CANONICAL["1sg"]})
    assert lookup("he") == frozenset({CANONICAL["3sg.m"]})
    assert lookup("she") == frozenset({CANONICAL["3sg.f"]})
    assert lookup("it") == frozenset({CANONICAL["3sg.inan"]})


def test_textbook_plural_and_dual_labels_resolve():
    assert lookup("you & I") == frozenset({CANONICAL["1du.in"]})
    assert lookup("s.o. & I") == frozenset({CANONICAL["1du.ex"]})
    assert lookup("you two") == frozenset({CANONICAL["2du"]})
    assert lookup("you all & I") == frozenset({CANONICAL["1pl.in"]})
    assert lookup("they & I") == frozenset({CANONICAL["1pl.ex"]})


def test_indefinite_label_resolves():
    assert lookup("s.o.") == frozenset({CANONICAL["3sg.indef"]})


# ---------------------------------------------------------------------
# Chart-specific overrides
# ---------------------------------------------------------------------

def test_p4_top_conflates_two_ms_and_mixed():
    result = lookup("two Ms / M&F", chart="p4_top")
    assert result == frozenset({CANONICAL["3du.m"], CANONICAL["3du.mf"]})


def test_p4_top_conflates_they_ms_and_mixed():
    result = lookup("they Ms/Ms&Fs", chart="p4_top")
    assert result == frozenset({CANONICAL["3pl.m"], CANONICAL["3pl.mf"]})


def test_p8_conflates_she_and_they():
    result = lookup("she, they", chart="p8")
    assert result == frozenset({CANONICAL["3sg.f"], CANONICAL["3pl.f"]})


def test_chart_specific_label_without_chart_raises():
    with pytest.raises(KeyError):
        lookup("two Ms / M&F")


def test_unknown_label_raises_with_helpful_message():
    with pytest.raises(KeyError) as excinfo:
        lookup("not a real label")
    assert "unknown person label" in str(excinfo.value)

def test_capitalized_singular_labels_resolve():
    # Source has inconsistent capitalization ("You" vs "you")
    assert lookup("You") == frozenset({CANONICAL["2sg"]})
    assert lookup("He") == frozenset({CANONICAL["3sg.m"]})
    assert lookup("She") == frozenset({CANONICAL["3sg.f"]})
    assert lookup("It") == frozenset({CANONICAL["3sg.inan"]})


# ---------------------------------------------------------------------
# Direction pairs
# ---------------------------------------------------------------------

def test_lookup_pair_ascii_arrow():
    subject, obj = lookup_pair("1sg->3sg.inan")
    assert subject == CANONICAL["1sg"]
    assert obj == CANONICAL["3sg.inan"]


def test_lookup_pair_unicode_arrow():
    subject, obj = lookup_pair("3sg.f→1pl.ex")
    assert subject == CANONICAL["3sg.f"]
    assert obj == CANONICAL["1pl.ex"]


def test_lookup_pair_book_arrow():
    subject, obj = lookup_pair("I ➔ her")
    assert subject == CANONICAL["1sg"]
    assert obj == CANONICAL["3sg.f"]


def test_lookup_pair_requires_arrow():
    with pytest.raises(ValueError):
        lookup_pair("1sg to 2sg")


def test_lookup_pair_with_ambiguous_side_raises():
    # "she, they" is a p.8 conflated label; as a direction-pair side
    # without chart context, it must refuse rather than guess.
    with pytest.raises(KeyError):
        lookup_pair("she, they -> 1sg")

def test_2_ms_and_2_fs_resolve_to_third_dual():
    # "2 Ms" / "2 Fs" in paradigm tables mean third-person dual
    # ("two Ms" / "two Fs"), not second-person. The "2" is a
    # misnomer for "two."
    assert lookup("2 Ms") == frozenset({CANONICAL["3du.m"]})
    assert lookup("2 Fs") == frozenset({CANONICAL["3du.f"]})
