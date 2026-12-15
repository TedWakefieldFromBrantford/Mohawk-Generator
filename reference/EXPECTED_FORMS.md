# Golden Test Extraction Spec

Goal: convert unit markdown grid tables into golden rows for the
test corpus, mechanically. Hand-writing ~2,000 cells is not
viable and would drift from the book.

## Golden row schema

    GoldenRow(
      source_page: int,
      unit: int,
      verb_label: str,            # e.g. "-nòn:we's (like s.t.)"
      verb_root: str,             # normalized root
      stem_class: str,
      verb_form_class: str,
      person: PersonLabel | DirectionPair,
      tense: str | None,
      aspect: str | None,
      polarity: str,
      expected_form: str,
      column_header: str,         # verbatim from book
      row_header: str,            # verbatim from book
      notes: str,
    )

## The four table shapes observed

Shape 1 — Unit 5 single-participant (pp.159–160, 164–165)
   "Person | COMMAND | HABITUAL | PERFECTIVE"
   then "Person | DEFINITE | INDEFINITE | FUTURE"
   15 rows. Positive and negative appear as separate tables.
   Polarity from table title ("ká:tons" vs "I don't become").

Shape 2 — Unit 5 transitive (pp.161–162)
   "Person / Relation | COMMAND | HABITUAL | PERFECTIVE"
   36 rows. Person field is "I > you" etc. → DirectionPair.

Shape 3 — Unit 6 te-/t- verbs (pp.179–198)
   Same shape as Shape 1, but verb_label is "te- ... -X |
   te- + C stem" etc., and negative tables follow.

Shape 4 — Unit 7 stative (pp.216–217, and pp.208–215)
   Two sub-shapes:
   4a. p.208–215 "1sg-form 2sg-form 3sg-form ..." interleaved
       across 5 tenses (rows = root, columns = tense; cells
       are complete conjugations — actually these are 1sg-only,
       the columns are tense).
       CORRECTION: p.208–215 is 1sg-per-tense. Not full paradigm.
   4b. p.216–217 full 15-person paradigm per verb per tense.
       This is the one that matters for the extractor.

## Hand-checked samples (prove the schema generalizes)

Shape 1 — `-aton` p.159
  I | HABITUAL | affirmative | "ká:tons"        ✓
  you | PERFECTIVE | affirmative | "satón:hon"  ✓
  they Fs | FUTURE | affirmative | "enkón:ton'"  ✓

Shape 2 — `-yenawa's` p.161
  I > you | HABITUAL | affirmative | "konyenawà:ses"  ✓
  he > me | PERFECTIVE | affirmative | "rakyenawà:se"  ✓
  they (Ms) > her, them, s.o. | HABITUAL | "shakotiyenawà:ses"  ✓
  (row label "they (Ms) > her, them, s.o." → 3pl.m → 3sg.f/3pl/3sg.indef
   via chart resolution, NOT string parsing)

Shape 3 — `-nonnyahkw` p.179
  I | HABITUAL | affirmative | "tekenonnyáhkwa"  ✓
  you | DEFINITE | affirmative | "wa'tehsenónnyahkwe'"  ✓
  they Fs | FUTURE | affirmative | "tenkontinónnyahkwe'"  ✓

Shape 4b — `-ahsénthos` p.216 (STATIVE, currently all 15 person
  cells show same stem with blank prefix — this is a template
  with prefix slot empty; expected_form cannot be read directly.
  Hand-curation required for this verb, or the extractor must
  recognize the "te___ahsénthos" pattern as "prefix TBD" and
  emit a golden row of form "(unresolved)".

## Extractor behavior

- For Shapes 1–3: fully mechanical. Emit one GoldenRow per
  cell; blank cells → skip (the book itself omits them).
- For Shape 4a: mechanical, 1sg only.
- For Shape 4b: recognize prefix-slot templates and emit
  "unresolved" goldens (they become gap worklist entries).
- All extraction preserves verbatim column_header and
  row_header for trace cross-reference.

## Open questions

- Shape 4b templates ("te___ahsénthos") — should the extractor
  emit these as goldens at all, or just log them as gaps? I lean
  emit-as-gap, so the gap worklist is generated automatically.
- p.165 contains a partial second table for `-ehre`. Handle as
  Shape 4a continuation? Yes.
- Should the extractor normalize `-ita` vs `-í:ta` (root
  spelling)? Yes, via a small root-alias table so the golden
  joins to the Verb row regardless of accent in the source.

  ### Known deferral: 4a verb_root = "-"

**Status:** deferred until the Unit 1 chart extractor exists.
**Affected:** ~375 rows on Unit 7 pp.208–215 (4a pages), plus
~30 rows from p.217 (dead/small irregulars).
**Flag:** every affected row already carries the note
"verb_root unresolved; see reference/EXPECTED_FORMS.md note on
shape 4a".

**Why it's deferred.**
The 4a pages list stative adjectives by English gloss (e.g.
"afraid/terrified", "age, I am __ years old") with no Mohawk root
printed in the source. The root is derivable from the 1sg
present-tense form by stripping the person prefix:

  wakhterón:ni   →   strip Blue 1sg-C-stem prefix "wakh-"   →   "-hterón:ni"

That strip requires the Red/Blue prefix strings from Unit 1
(pp.4, 6, 7), which the chart extractor produces. So the
inference waits.

**Post-processing plan.**
After the chart extractor lands and `mohawk/matrices/*.py` has
the prefix strings, write a one-shot pass (probably
`mohawk/extractor/infer_roots.py`) that:
  1. loads unit_7.jsonl
  2. for each row with verb_root = "-", takes the present-tense
     `expected_form` and strips the 1sg prefix for the row's
     stem class
  3. updates verb_root in place

Then rerun the extractor and confirm the "-" count drops to ~30
(the p.217 "dead"/"small" rows, whose forms are irregular and
won't yield to mechanical prefix-stripping). Those 30 get
manual override in `lexical_irregulars.py` (or wherever the
irregular table lands).

**Manual fallback:** if the post-processing proves unreliable,
the 4a verb labels ("afraid/terrified", etc.) can be manually
mapped to roots with a small dictionary, but we'd rather the
program do it — the 4a list is ~100 verbs and a hand-map is
fragile.
