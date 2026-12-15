# Trace Schema

The trace is a pedagogical artifact, not a debug log. It must let a
student or instructor answer: "why is this form what it is, and can I
trust it?"

See GLOSSARY.md for term definitions.

## Assembly: seven steps

Every conjugation passes through these steps in order. Each step
produces one or more TraceNodes. Steps 1–2 are new since the first
draft (pre-prefix handling was under-specified).

  1. resolve_pre_prefixes   — decide WHICH pre-prefixes apply, from
                              FormContext (tense, polarity, aspect,
                              root-required markers).
  2. compose_pre_prefixes   — glue them together per Group-PP rules
                              (en- + te- = ten-; shi- + te- = sha'te-;
                              yah + te- = yah te-; ...).
  3. select_cell            — pick the person-prefix string from the
                              matrix chart selected by (person_pair,
                              pre_prefix_state, stem_class).
  4. apply_cell_rules       — p.5 rules (R-P5-1..4): stem-conditioned
                              variants that substitute the cell string.
  5. concatenate            — pre_prefixes + cell + root + suffix.
  6. apply_phonology        — pp.6–13 rules (root-vowel elision, h-
                              restoration, e-drop, ta→hs, ...) on the
                              concatenated string.
  7. apply_lookups          — curated exception table, then verified
                              override table. Substitutions logged.

Generation (steps 1–6) ALWAYS runs, even when a lookup will fire in
step 7. The trace shows both what the engine produced and what was
substituted.

## Types

    @dataclass(frozen=True)
    class FormContext:
        root_id: int
        root_surface: str
        stem_class: str             # C | A | I | E | O | EN | ON
        verb_form_class: str        # intransitive | transitive |
                                    # stative | active | te_verb | t_verb
        subject: PersonLabel
        object: PersonLabel | None
        tense: str | None           # present | past | future |
                                    # conditional | command
        aspect: str | None          # habitual | perfective | definite |
                                    # indefinite | progressive
        polarity: str               # affirmative | negative
        mode: str | None            # e.g. "when" (shi-)
        required_pre_prefixes: tuple[str, ...]  # roots that require
                                                # te-/t- regardless of
                                                # tense/aspect

    @dataclass(frozen=True)
    class ChartRef:
        page: int
        color: str                  # red | blue | purple | lightblue
        cell_key: str               # e.g. "I | -nòn:we's"
        half: str | None            # "top" | "bottom" (p.4 only)
        pre_prefix_state: str | None  # e.g. "te-", "t-", for Unit 6
                                      # charts that change with it

    @dataclass(frozen=True)
    class TraceNode:
        step: int                   # 1..7
        operation: str              # "select_cell", "compose_pre_prefix",
                                    # "apply_rule", "apply_phonology",
                                    # "apply_lookup"
        layer: str                  # pre_prefix | cell_variant |
                                    # matrix_cell | phonology |
                                    # curated | verified
        chart_ref: ChartRef | None
        rule_ref: str | None        # "R-P5-1", "PP-en-ten", ...
        override_ref: str | None    # DB row id for verified override
        input: str
        output: str
        note: str                   # human-readable, student-facing

    @dataclass
    class ConjugationResult:
        form: str
        trace: list[TraceNode]
        status: str                 # machine | textbook | verified |
                                    # pending | unresolved
        source_ref: str | None

## Status values (self-describing; UX-facing)

| value        | UX label                 | meaning                              |
|--------------|--------------------------|--------------------------------------|
| machine      | Machine-generated        | engine produced; not yet cross-checked |
| textbook     | 2026–27 Textbook         | matches a printed form (page cited)  |
| verified     | Verified by ⟨speaker⟩    | fluent speaker confirmed             |
| pending      | Pending verification     | engine is unsure (hedged rule fired, or multi-speaker disagreement) |
| unresolved   | No form generated        | gap; goes on worklist                |

The full source string ("Onkwawenna Kentyohkwa 1st Year Program
2026–2027, p.4") lives in `source_ref`, not in the badge.

## Precedence for status

  verified  >  textbook  >  pending  >  machine  >  unresolved

Rationale:
- verified outranks textbook: a speaker's correction may override
  the book (which has errata).
- textbook outranks machine: a printed form is authoritative for
  that cell.
- pending outranks machine: a hedged rule fired and the form
  differs from the book — the engine wants a check.
- If the engine's form happens to MATCH the book despite a hedged
  rule, textbook wins (the book settles it).

## Multi-speaker disagreement

If two `active` VerifiedOverride rows exist for the same
(FormContext, person_pair), the engine does NOT pick a winner.
Result status = `pending`; the trace shows both overrides;
`source_ref` names both speakers. UX is responsible for surfacing
the disagreement and prompting a resolution.

## Trace verbosity

- happy path (machine/textbook): include only fired steps.
- pending / unresolved: include "checked, no match" nodes for
  layer-7 lookups and for any rule that was evaluated but did not
  fire, so a reader can see WHY nothing helped.
- generation always runs (see above), so even `verified` results
  contain the full generation trace before the substitution node.

## Worked example: "I like it" vs. "it likes me"

    ctx_a = FormContext(root="-nòn:we's", stem="C",
                        verb_form_class="intransitive",
                        subj=1sg, obj=3sg.inan, ...)
    # 1. resolve_pre_prefixes  none
    # 2. compose_pre_prefixes  none
    # 3. select_cell           chart = p.4 top (Red), row "I", col -C
    #                          → "ke-"
    # 4. apply_cell_rules      R-P5-1 no-op (root-initial n)
    # 5. concatenate           ke + -nòn:we's = kenòn:we's
    # 6. apply_phonology       none
    # 7. apply_lookups         none
    #    status = textbook (matches p.4 / p.6)

    ctx_b = FormContext(root="-nòn:we's", stem="C",
                        verb_form_class="intransitive",
                        subj=3sg.inan, obj=1sg, ...)
    # 3. select_cell           chart = p.4 bottom (Blue), row "I", col -C
    #                          → "wake-"
    # 5. concatenate           wake + -nòn:we's = wakenòn:we's
    #    status = textbook

The handoff reported ctx_b returning `ka` (Red). With this schema,
step 3 logs "select_cell chose red at chart_ref p.4 top" — the bug
is visible in one line of trace.

## Open questions

- Trace verbosity: settled (see above).
- Multi-speaker disagreement: settled (see above).
