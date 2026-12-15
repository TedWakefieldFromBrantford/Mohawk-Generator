# HANDOFF — mohawk_generator

**Status:** Extractor and matrices complete. Engine not yet started.

**Last updated:** 2026-12-14.

**Test status:** 49 passing. `uv run pytest` → 49 passed.
**Extractor output:** `uv run python -m mohawk.extractor` →
  unit 4: 142 rows, unit 5: 757, unit 6: 1500, unit 7: 465. Total 2864
  (2258 textbook, 606 unresolved).
**Matrices:** RED 85 (39 highlighted), BLUE 85 (10 highlighted),
  PURPLE 335 (0 highlighted; notes carry asterisks/conflicts).

## Where we are

The **data-extraction phase** is done:

- `mohawk/extractor/` reads `source/unit_*.md` into `ExpectedForm`
  rows (JSONL, in `tests/expected_forms/unit_*.jsonl`).
- `mohawk/matrices/` has the three prefix matrices (RED/BLUE/PURPLE)
  hand-transcribed from Unit 1 pp.4 and 8.
- `mohawk/person_label_map.py` has the frozen canonical label set
  (1sg, 2sg, 3sg.m, 3sg.f, 3sg.inan, 3sg.indef, 1du.in, 1du.ex, 2du,
  3du.m, 3du.f, 3du.mf, 1pl.in, 1pl.ex, 2pl, 3pl.m, 3pl.f, 3pl.mf).
- `mohawk/trace.py` has the `FormContext`, `TraceNode`, `ConjugationResult`
  types (behavior not yet written).
- `reference/` has the design docs: `PERSON_LABEL_MAP.md`, `RULES.md`,
  `TRACE.md`, `OVERRIDES.md`, `EXPECTED_FORMS.md`, `GLOSSARY.md`,
  `QUESTIONS_FOR_PROF.md`.
- `AGENTS.md` has the working rules.

The **engine phase** has not started. What exists is data and design.

## What's next: the engine

The plan sketched across the previous conversation:

1. **`mohawk/engines/assembly.py`** — the shared 7-step pipeline
   (see `reference/TRACE.md`):
   1. resolve pre-prefixes (from FormContext: tense, polarity, root
      requirements, mode)
   2. compose pre-prefixes (Group PP rules: `en- + te- = ten-`,
      `shi- + te- = sha'te-`, ...)
   3. select cell (from RED/BLUE/PURPLE, keyed by subject/object
      and stem class)
   4. apply cell-variant rules (Group P5: weak-e drop, ik-drop,
      ts→h, it-drop)
   5. concatenate
   6. apply phonology (Group P6–13: vowel elision, h-restoration,
      e-drop, ta→hs, ...)
   7. apply lookups (curated exceptions then verified overrides)
2. **One engine** (`mohawk/engines/stative.py` probably — Unit 7's
   paradigms are the most complete) — a thin declaration over
   `assembly.py`: it declares tenses, its chart selector, its suffix
   table, and its irregular bypass.
3. **Test strategy** — the goldens are `tests/expected_forms/unit_*.jsonl`.
   `test_engine.py` walks the JSONL and asserts the engine's
   `ConjugationResult.form` matches `expected_form` (for rows with
   `status="textbook"`). This is the primary correctness check.
   Rows with `status="unresolved"` are gap worklist, not tests.
4. **Trace** — every `ConjugationResult` carries the full derivation.
   The trace's `chart_ref` cites the matrix cell, `rule_ref` cites
   the rule ID, `source_ref` cites the page or speaker.

The engine will reveal whether `assembly.py` needs structural
changes. My bet: it will need at least one revision once we see
how stative vs active vs transitive differ in practice. Write
`assembly.py` for the simplest engine first (stative), then
extend.

## Decisions and why (the reasoning not in reference/)

### Three-layer names
`Person.FIRST` (enum) / `"1sg"` (canonical string, frozen) /
`"I"` (textbook label, displayed to users). The middle layer is the
contract — DB rows, traces, tests all cite the string form. Chosen
over "enum is source of truth" because the contract needs to survive
both the code and the data.

### Matrices are hand-transcribed, not extracted
The source has ambiguities a parser can't resolve: p.6 `he + -A stem`
prints `ra-` in Table 6 but `r-` in Table 5 and p.4 (`raató:rats`
isn't a valid Mohawk form — Q-006); p.8 has multiple rows expanding
to the same pair with different values (`she, they ➔ her` vs
`she, they ➔ it, her` — Q-008). A human transcription + notes +
review resolves these more cleanly than a parser over them. So
`mohawk/matrices/*.py` is source of truth; no `extract_charts.py`.

### H/K/Y are sub-classes of C, not matrix dimensions
They are root-by-root curated (not "any h-initial root"), and affect
*rule selection* (`R-P5-1` for `ke-`/`hse-` before h/y/k; `PP-take-tak`
for `take-` before H/K/Y) — not matrix lookup. `stem_class` has 5
values (C, A, I, E, O), not 8. `FormContext.stem_subclass` is where
the H/K/Y hint (if known) goes; it's not in the matrices.

### Pre-prefixes are a rules-layer concern, not a matrix concern
Matrices store prefix strings verbatim (compounds like `"ke- / ik-"`,
`"hse- / ts- / it-"`, `"rat- / ronn-"` — and the h-restoration
markers). Group PP (pre-prefix composition) + Group P5 + Group P6–13
interpret them at trace time. The matrix doesn't know about pre-prefixes.

### Blue's 1du.in = 1du.ex collapse
Blue doesn't distinguish inclusive/exclusive for 1du or 1pl (both
`yonkeni-` / `yonkwa-` etc.) — a property of the Blue chart, not a
conflation error. Matrix expands to separate entries with the same
value. Same for `3du.m = 3du.mf = 3pl.m = 3pl.mf` and `3du.f = 3pl.f`
in Blue. Red distinguishes them.

### Purple's conflicts
The book has multiple rows that expand to the same `(subj, obj)` with
different values (3 pairs: `(3sg.f, 3sg.f)`, `(3pl.f, 3sg.f)`,
`(3pl.f, 3pl.f)`). We keep the later row's value and record the
conflict in `note`. See Q-008. The note format is
`"conflict: also '<previous_value>' from another row; using this value. See Q-008."`
Do not resolve the conflict silently — the note is the record.

### `verb_root = "-"` for Unit 7 4a rows
The 4a pages (pp.208–215) list stative adjectives by English gloss
("afraid/terrified", "age, I am __ years old") with no Mohawk root
printed. Root is derivable by stripping the 1sg prefix from the
present-tense form (using the matrices): `wakhterón:ni` minus Blue
1sg C-stem `wakh-` = `-hterón:ni`. Deferred to a post-processing
pass now that the matrices exist. ~375 rows affected; flagged in
`note` on each row.

### Purple's asterisks
The printed book has color-coded asterisks (red, blue, black, and
yellow-highlighted variants) next to some cells — pedagogical
mnemonics, presumably pointing to footnotes 8–11. The OCR collapsed
all of these to plain `*` / `**`. We record the asterisk count as-found
in `MatrixCell.note` (e.g. `"*"`, `"**"`). Hypothesis: red → footnote
8 (vowel elision), blue → footnote 9 (etshe e-drop), `**` → both.
Unconfirmed. See Q-007.

### `highlighted` is diagnostic
`MatrixCell.highlighted` marks yellow-highlighted cells in the printed
chart ("explained in the following pages" per p.4 caption). It's a
*diagnostic* — the rules layer fires on its own conditions (root-initial,
prefix value, pre-prefix state). Use `highlighted` for a completeness
check: "is there a highlighted cell that no rule fires on?" — that's
a rule we're missing. It's not a runtime dependency.

### `two Ms / M&F` = third-person dual
Per p.4 layout (separate `you two` row) and p.6/p.7 use of the label,
`two Ms / M&F` = `3du.m` + `3du.mf` (third person), not second person.
User-confirmed; professor confirmation in Q-004. Same for
`they Ms/Ms&Fs` = `3pl.m` + `3pl.mf`.

### `3sg.anim` vs `3sg.inan`
Per instructor: animacy applies to people only; animals get inanimate
treatment. So `3sg.anim` = a person referred to as "it" (rare; `aónha`
case, Q-001); `3sg.inan` = any non-human thing including animals.
Neither `3sg.anim` nor `3sg.indef` has entries in the Red/Blue
matrices (the book's chart doesn't list them as rows); Purple has
`3sg.indef` (via `s.o.` in the "her, them, s.o." expansions).

### `expected_form` vs `status`
`ExpectedForm.status` is one of `"textbook"` (form printed in the
book) or `"unresolved"` (gap — template blank in source, or blank
cell). The extractor never guesses; unresolved cells are the worklist.
Verified overrides (future DB) and engine-generated predictions use
a *different* status set on `ConjugationResult` (`"machine"`,
`"textbook"`, `"verified"`, `"pending"`, `"unresolved"`) — do not
conflate the two statuses.

## What's missing / deferred

- **Unit 4's verb_root extraction is poor** (labels like `Verb Charts —
  **t-...-e**` yield `verb_root = "-...-e"`). Unit 4's h3 format
  differs from Unit 5/6/7. Not critical (Unit 4 = active verbs; we'll
  build stative first).
- **The activities table (Unit 5 pp.150–153)** — 30 verbs, 1sg-only,
  4 cells per row each with 2 aspects. Not extracted. Needs its own
  `extract_shape_5`. Not critical.
- **`verb_root = "-"` on Unit 7 4a** — post-process pass (see above).
- **`aónha`** (living "it") — Q-001. Engine folds into `3sg.inan` for now.
- **`they ➔ you + I, they + I`** — "they" assumed 3pl.f (Q-008/9).
- **`you/all + I ➔ her, them, s.o.`** — "you/all + I" assumed 1pl.in
  (Q-008/9).
- **Unit 5's 757 rows** vs ~800-1000 estimated earlier — the gap is
  because we skipped the activities table (pp.150-153) and maybe some
  other tables. Worth a spot check later but not blocking.
- **`test_matrices.py`** — skipped by choice. Matrix correctness is
  checked against the book images; engine tests will exercise them
  end-to-end.
- **`reference/OCR_GAPS.md`** — proposed, never created. The gap info
  is in `expected_forms` notes and this handoff. Not urgent.

## Questions for the professor

See `reference/QUESTIONS_FOR_PROF.md`. Notable:

- **Q-001**: `aónha` (living "it") — does it map to a distinct bound
  prefix, or fold into `3sg.inan`?
- **Q-002**: 1pl intransitive/stative forms — verify the 1pl prefix
  from Red/Blue matrices applies uniformly.
- **Q-003**: `shi-` contraction completeness (p.219).
- **Q-004**: `two Ms / M&F` = third-person dual confirmation.
- **Q-005**: pre-prefix pages beyond pp.160/176/206/219.
- **Q-006**: p.6 Table 6 `he + -A stem` errata (`ra-` should be `r-`).
- **Q-007**: asterisk color coding on p.8 (mapping to footnotes 8–11).
- **Q-008**: p.8 multi-row conflicts (which value is right for
  `(3sg.f, 3sg.f)`, `(3pl.f, 3sg.f)`, `(3pl.f, 3pl.f)`).

## Where to look first

1. `AGENTS.md` — how to work in the repo.
2. `reference/TRACE.md` — the 7-step assembly, status precedence.
3. `reference/RULES.md` — Group P5, Group P6–13, Group PP, Group LEX.
4. `reference/PERSON_LABEL_MAP.md` — the frozen canonical labels.
5. `mohawk/matrices/red.py` — the simplest matrix, as a template.
6. `tests/expected_forms/unit_7.jsonl` — the stative goldens (start
   here for the stative engine).
7. This file.

## How to start the engine work

The first design question is whether to write `assembly.py`
(the shared 7-step pipeline) first, or to write one engine
(`stative`) directly and factor `assembly.py` out after.

My recommendation: **write `assembly.py` first, but as minimally as
possible** — just the 7 step functions, with stubs for rules not yet
needed. Then write `stative` against it. The first test is: does
`stative` produce the forms in `unit_7.jsonl` (at least the
`status="textbook"` ones)? If yes, proceed; if no, `assembly.py`
needs a shape change.

The trace is not optional. `ConjugationResult.trace` must show
every step with a `chart_ref` or `rule_ref` for each transformation.
If a step is too opaque to trace, that's a signal the step needs
splitting.

Then extend to `active`, `te_verb`, `t_verb`, `transitive`,
`irregular` engines.

## The state in one paragraph

Extractors done; matrices hand-transcribed; trace types exist (no
behavior); person labels frozen; rules drafted in `reference/RULES.md`
(not yet implemented); 49 unit tests pass; 2864 expected forms in
JSONL; three matrices (RED 85, BLUE 85, PURPLE 335); no engine code
yet. All the design decisions are either in `reference/` or in this
file. Ready to build.
