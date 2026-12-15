# Glossary

Plain-English definitions of every technical term used in this
project. Each entry: the term, what it means, an example from the
textbook, and why the engine cares.

## Grammar terms

**Affirmative / negative** — polarity of a statement.
  affirmative: `wakenòn:we's` "I like it"
  negative:    `yah tewakenòn:we's` "I don't like it"
  Engine: polarity is a FormContext field; affects pre-prefix.

**Animacy (animate / inanimate)** — living vs non-living. In this
course, per instructor: **animacy applies to people only; animals
are treated as inanimate**.
  animate:   a person (he/she/they/s.o.)
  inanimate: anything non-human, including animals (`it`)
  Engine: `3sg.anim` vs `3sg.inan`.

**Aspect** — "how the action is viewed" (distinct from tense).
  habitual:    "I do it / I'm a doer"
  perfective:  "I have done it / I did it"
  definite:    "I did it (once)"
  indefinite:  "I would / might do it"
  progressive: "I'm going along doing it"
  Engine: aspect is a FormContext field; selects suffix and
  sometimes root mutation.

**Bound pronoun** — a pronoun glued to a word (noun or verb), not
standing alone.
  `wak-` in `wakenòn:we's`
  Engine: the bound-prefix matrices on pp.4, 6, 7, 8.

**Canonical label** — the engine's internal name for a person.
  `3sg.m` (canonical) for the book's "he" (chart label).

**Chart label** — the label as printed in the textbook.
  "two Ms / M&F", "you all & I", "I ➔ her, them, s.o."

**Clusivity (inclusive / exclusive)** — "we" including vs. excluding
the person addressed. Applies to 1st person dual and plural only.
  inclusive: `you & I` (1du.in), `you all & I` (1pl.in)
  exclusive: `s.o. & I` (1du.ex), `they & I` (1pl.ex)
  Engine: 1du.in / 1du.ex / 1pl.in / 1pl.ex are distinct labels
  and distinct prefix strings.

**Definiteness (definite / indefinite)** — whether a person is
specific (definite) or unspecified (indefinite).
  definite:   "John" — a specific person
  indefinite: "someone" — the book's `s.o.`
  Engine: `3sg.indef` is a distinct canonical label; it's the row
  the book prints as `s.o.` in the Purple chart (p.8).

**Direction pair** — a subject→object label.
  `1sg→2sg` = "I like you"
  `3sg.f→1pl.ex` = "she likes us (exclusive)"
  Engine: key for the Purple (transitive) matrix.

**Dual** — exactly two. Distinct from plural (three or more).
  `two Ms`, `two Fs`, `you two`.

**FormContext** — the engine's input tuple (root, subject, object,
tense, aspect, polarity, etc.). A given sentence corresponds to
exactly one FormContext.

**Free pronoun** — a pronoun standing alone as its own word.
  `í:'i` ("I / we"), `aónha` ("it, living"), `né'e` ("it").
  Engine: not conjugated; used for emphasis and disambiguation.
  See Q-001 on `aónha`.

**Gender (m / f / mf)** — masculine / feminine / mixed.
  Applies only to third person dual and plural.
  `two Ms` (3du.m), `two Fs` (3du.f), `M&F` (3du.mf).
  Singular third uses `he`/`she` — no `mf` at singular.

**Golden test (golden row, golden form)** — a known-correct
example the engine is checked against.
  "Print `ká:tons`" on p.159 — that string is a golden form.

**Inclusive / exclusive** — see Clusivity.

**Layer** — a stage of the engine's assembly where a rule operates.
  Layer 2.5 = pre-prefix composition
  Layer 3   = cell-variant rules (p.5)
  Layer 5   = phonological rules (pp.6–13)

**Number** — singular (one) / dual (two) / plural (three or more).

**Person** — 1st (speaker), 2nd (addressee), 3rd (other).

**Polarity** — affirmative or negative.

**Prefix** — a meaningful string attached to the *beginning* of a
word. `ke-` in `kenòn:we's`.

**Pre-prefix** — a prefix that comes before the person prefix.
  `en-` (future), `a-` (conditional), `te-` (detached marker),
  `shi-` (past "when"), `yah te-` (negative).
  Engine: its own assembly step (step 2 in TRACE_SCHEMA).

**Root / stem** — the core meaningful part of a word, before any
prefixes or suffixes.
  `-nòn:we's` ("like"), `-ahsénthos` ("cry").
  Engine: root_id + root_surface in FormContext.

**Stem class (C, A, I, E, O / EN / ON)** — a category assigned
based on the first sound of the root after the prefix.
  C  = consonant-initial
  A  = a-initial
  I  = i-initial
  E  = e-initial (and EN)
  O  = o-initial (and ON)
  Different stem class → different prefix (p.4).

**Subject / object** — who does what to whom.
  `kenòn:we's` "I like it": subject = I, object = it.
  Engine: subject and object are the two PersonLabels in
  FormContext.

**Tense** — when: present, past, future, conditional, command.

## Software terms

**Alias** — an alternative label that resolves to a canonical one.
  `3m` (alias) → `3sg.m` (canonical).

**Curated exception table** — book-derived per-root overrides,
stored in YAML in the repo, page-cited.

**Verified override** — a fluent-speaker correction stored in the
DB, with audit metadata (who, when, source note, retraction status).

**Nomenclature map** — the table converting chart labels and
shorthand labels to canonical ones. This project: NOMENCLATURE.md.

**Trace** — an ordered list of steps explaining why a form came out
the way it did, for students and instructors. This project:
TRACE_SCHEMA.md.
