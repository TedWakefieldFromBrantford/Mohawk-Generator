# Verified Override Schema

Ad-hoc corrections from fluent speakers / instructors, gated by
the project owner and trusted by the engine. Distinct from the
curated exception table (which is book-derived, lives in repo).

## Where things live

- Curated exception table: `exceptions/unit_<n>.yaml` in repo.
  Page-cited, diffable, version-controlled. Loaded read-only.
- Verified overrides: DB table `VerifiedOverride`. Runtime data.
  Write surface for the UX. Audit fields mandatory.

## `VerifiedOverride` columns

    id:                integer primary key
    root_id:           FK → Verb
    person_pair:       canonical label string ("1sg→3sg.i.nonliv")
    tense:             string | null
    aspect:            string | null
    polarity:          string ("affirmative" | "negative")
    surface_form:      string (the final form the speaker gave)
    phonology_applied: bool   (True = surface_form is post-phonology;
                               recommended and default)
    source_note:       text   (speaker name, date, context)
    added_by:          text   (username)
    added_at:          timestamp
    supersedes_layer:  text   ("curated" | "rule" | "matrix" —
                               informational; informs trace)
    status:            text   ("active" | "retracted" | "needs_review")

## Precedence contract

Generation ALWAYS runs first. Lookups are post-processing:

  1. Generate candidate via rules+matrices (layers 3, 5 per
     rules.md). Log every step in trace.
  2. Curated lookup: match (root, person_pair, tense, aspect,
     polarity). If hit AND status == 'active': substitute,
     log node with layer="curated", rule_ref=curated yaml entry.
  3. Verified lookup: match same key, status == 'active' only.
     If hit: substitute, log node with layer="verified",
     override_ref=row id, source_ref="<speaker> (<date>)".
  4. Emit ConjugationResult(form, trace, status, source_ref).

`status` on the result is set by the highest layer that fired
(verified > textbook > pending > machine > unresolved), except:
the result's form must EQUAL the substituted form from steps
2–3, and the status reflects that substitution.

## Retraction path

A speaker's correction can be wrong or context-bound. Retraction
sets status='retracted'; the row is preserved for audit; the
engine ignores non-'active' rows. `needs_review` is a soft flag
for "the engine has drifted and this override may be stale".

## Why whole-form, not patches

A verified override stores the FINAL SURFACE FORM, not a patch
against a rule. Rationale: a fluent speaker verifies a word,
not a derivation. Storing whole-form insulates overrides from
later rule changes, and it makes the UX gatekeeping trivial
(the owner compares a printed form to an engine form).

## Open questions

- Should `supersedes_layer` be an enum constraint? I lean yes,
  with values {curated, rule, matrix, phonology, none}.
- When a verified override is added for a form that is currently
  `textbook`, do we keep BOTH and note the disagreement (speaker
  disagrees with book — happens, there are errata), or replace?
  I lean keep both, status becomes `verified`, source_ref
  carries both. Confirm.
- Multi-speaker disagreement (two verified rows for same key,
  both active) — engine must not silently pick one. Proposed:
  the most recent `added_at` wins, and the trace shows BOTH
  ("Speaker A says X; Speaker B says Y (newer); using Y"). If
  this is too much, alternative is to refuse generation
  (status='pending') and surface the disagreement in UX.
  Which?
