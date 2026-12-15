# Person Label Map

Stable external contract for person labels. Used by the engine, by
`VerifiedOverride.person_pair` (DB), by the UX, and by expected-form
rows extracted from the unit markdown.

Sources: textbook p.3 (free + bound pronoun taxonomy), pp.4, 5, 6, 7,
8, 9, 11, 12, 13, 14, 15, 16 (chart row labels and footnotes).
Page 10 is **not present in the OCR**; if the textbook has content
there, it must be recovered before the map can be considered complete.

See `GLOSSARY.md` for plain-English definitions of every term used here.
See `QUESTIONS_FOR_PROF.md` for open verification items (Q-NNN).

## The three names of every person

Each person has three names, serving three audiences:

| layer | example | audience | stability |
|---|---|---|---|
| Enum member | `Person.FIRST`, `Number.SINGULAR` | programmer | free to rename |
| Canonical label string | `"1sg"`, `"3sg.inan"` | DB rows, traces, tests, `FormContext` | **FROZEN contract** |
| Textbook label | `"I"`, `"s.o."`, `"two Ms / M&F"` | students, instructors, UX | whatever the book prints |

The mapping is `lookup()` in `mohawk/person_label_map.py`.

## Label contract

The canonical label strings in the code's `CANONICAL` dict are a
**frozen contract**. They appear in:
  - DB rows (`VerifiedOverride.person_pair`)
  - traces (`ChartRef.cell_key` for cell strings; `rule_ref` for rules)
  - expected-form tests
  - the UX

They may not be renamed without a coordinated migration touching
the DB, all traces on file, and every test fixture.

Enum members, the `ALIASES` table, and the `CHART_OVERRIDES` table are
**implementation details** and may change freely; they surround the
frozen strings.

## The five axes

Mohawk person-prefixes vary along five axes. Which axes are active
depends on person:

| person | number      | gender      | clusivity | animacy  | definiteness |
|--------|-------------|-------------|-----------|----------|--------------|
| 1      | sg, du, pl  | —           | du, pl    | —        | —            |
| 2      | sg, du, pl  | —           | —         | —        | —            |
| 3      | sg, du, pl  | du, pl only | —         | sg only  | sg only      |

Consequences:
- 1sg has no clusivity distinction; only 1du and 1pl do.
- 2nd person has no gender distinction at any number.
- 3sg has gender (m / f) but no m/f/mf trichotomy; the mixed
  category appears only at 3du and 3pl.
- 3sg has animacy. Per instructor: **animacy applies to people only;
  animals are treated as inanimate.** So `3sg.anim` = a person;
  `3sg.inan` = any non-human thing, including animals.
- 3 indefinite (`s.o.`) is animate, person 3, number unspecified.

## Canonical labels (frozen contract)

Singular
  1sg
  2sg
  3sg.m           (he)
  3sg.f           (she)
  3sg.anim        (a person referred to as "it"; rare; see aónha below)
  3sg.inan        (any non-human thing, including animals; default "it")
  3sg.indef       (s.o., animate indefinite)

Dual
  1du.in          (you & I)
  1du.ex          (s.o. & I)
  2du             (you two)
  3du.m           (those two, male)         — p.4 "two Ms"
  3du.f           (those two, female)       — p.4 "two Fs"
  3du.mf          (those two, one of each)  — p.4 "M&F"

Plural
  1pl.in          (you all & I)
  1pl.ex          (they & I)
  2pl             (you all / all of you)
  3pl.m           (they Ms)
  3pl.f           (they Fs)
  3pl.mf          (they Ms & Fs)

Direction pair (transitive forms)
  <subject>→<object>, e.g. 1sg→2sg, 3sg.f→1pl.ex, 3pl.m→3pl.f

## Stem classes (C, A, I, E, O + H, K, Y sub-classes)

The book groups roots by their **initial sound after the prefix**.
The five main classes are C (consonant), A, I, E (including EN),
O (including ON). Different stem classes select different prefix
strings, as the charts on pp.4, 6, 7, 8 show.

Additionally, **p.13 documents three consonant-initial sub-classes**
for the you→me (`take-`) and negative (`tehske-`) prefixes:

  H-stem    roots beginning with h  (e.g. "hate" -hswenhs)
  K-stem    roots beginning with k  (e.g. "visit" -kwathos)
  Y-stem    roots beginning with y  (e.g. "know" -yenteri)

For these sub-classes the prefix mutates:
  take-  → tak-       (before H, K, Y)
  yah tehske-  → yah tehsek-  (before H, K)
                 yah tehsk-    (before Y)

These sub-classes are engine-visible even though they are not one
of the five main stem classes; the engine must consult them when the
`take-` / `tehske-` prefix is in play. See `RULES.md` Group P13.

## Chart-dependent conflation (the trap)

The book collapses several categories on certain charts. The engine
keeps them distinct internally; the chart supplies a cell key that
may map to more than one canonical label.

  p.4 top   "two Ms / M&F"      → 3du.m and 3du.mf share a cell
  p.4 top   "they Ms / Ms&Fs"   → 3pl.m and 3pl.mf share a cell
  p.6, p.7  "two Ms"            → 3du.m  (third person)
  p.8       "they (Ms/Ms&Fs)"   → 3pl.m and 3pl.mf share a cell

RULE: the canonical label ALWAYS keeps categories distinct. The
chart's collapsed label is a CELL KEY, not a canonical label.
`lookup(label, chart)` returns the SET of canonical labels the chart
conflates; cell lookup uses the chart's own key.

Consequence for VerifiedOverride: `3pl.mf→3pl.f` and `3pl.m→3pl.f`
are distinct rows even if they currently resolve to the same chart
cell. If a future chart distinguishes them, both remain correct.

## "Two Ms / M&F" on p.4 — RESOLVED

Status: **third-person dual.** User-confirmed; awaiting professor
confirmation (see Q-004).

The label `two Ms / M&F` on p.4's top grid could in principle mean
either "you two (m / m-f)" — second person — or "those two (m / m-f)"
— third person. It is resolved as THIRD PERSON because:
  - p.4 is the parent chart of pp.6–7, which use the same label
    unambiguously for third person.
  - p.4 has a separate `you two` row for second-person dual.
  - Any other reading would give p.4 two second-person-dual rows.

## Aliases (handoff shorthand → canonical)

  1sg    → 1sg
  2sg    → 2sg
  3m     → 3sg.m
  3f     → 3sg.f
  3i     → resolve by verb-object animacy; default 3sg.inan
  3n     → 3sg.inan
  1du.in → 1du.in
  1du.ex → 1du.ex
  ... full alias table in mohawk/person_label_map.py; every alias
      round-trips through lookup()

## `aónha` — open question (Q-001)

p.3 free pronouns distinguish:
  né'e   "it" — living OR non-living (so: any non-human thing,
                plus a person treated as "it")
  aónha  "it" — living only

Whether `aónha` appears in verb-agreement positions (vs. only as a
free pronoun for emphasis) and whether it maps to a distinct bound
prefix is unresolved. Engine folds both into `3sg.inan` for now.

See QUESTIONS_FOR_PROF.md Q-001.

## H/K/Y-stem sub-classes and the `take-`/`tehske-` prefix (p.13)

For the `you→me` direction, the prefix is `take-` (affirmative) or
`yah tehske-` (negative). These mutate before H-, K-, and Y-stem
roots:

  Affirmative:
    + C-stem (non-H/K/Y):   takenòn:we's     (take-)
    + H-stem:               tákhswenhs       (tak-)
    + K-stem:               takkwáthos       (tak-)
    + Y-stem:               takyenté:ri      (tak-)

  Negative:
    + C-stem (non-H/K/Y):   yah tehskenòn:we's   (yah tehske-)
    + H-stem:               yah tehsékhswenhs    (yah tehsek-)
    + K-stem:               yah tehsekkwáthos    (yah tehsek-)
    + Y-stem:               yah tehskyenté:ri    (yah tehsk-)

This is engine-visible via the H/K/Y sub-classes, distinct from the
five main stem classes. Full rule in RULES.md, Group P13.
