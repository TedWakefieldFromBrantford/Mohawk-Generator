# Questions for the professor

Format: each entry has an ID, a page reference, what the engine is
doing in the meantime, and a priority tag.
  blocking         = we can't proceed correctly without an answer
  verification     = engine has a default; prof confirms or corrects
  nice-to-have     = would be good to know; not urgent

---

## Q-001 — `aónha` (living "it")
Page: p.3
Question: The free pronoun `aónha` is glossed "it (living only)".
Does "living" here ever mean *an animal*, or only *a person being
referred to as "it"*? In the verb-prefix system, does `aónha` map to
the same inanimate prefix as `né'e`, or is there a distinct form?
Engine meantime: folds `aónha` into `3sg.inan`; tagged `TODO: verify`.
Priority: verification

---

## Q-002 — 1st-person plural *intransitive / stative* forms
Pages: p.4 (1pl prefixes), p.216/217 (stative paradigms — no 1pl
shown for `-ahsénthos`; 1pl only shown for the irregular "dead" and
"small")
Question: Can you give a worked example of a **stative or intransitive**
verb in 1pl.in and 1pl.ex? For instance, "we (exclusive) don't have the
same philosophy of land management" — how is "we" expressed, and does
the root change (or only the prefix)?
Engine meantime: assumes 1pl prefix = `tewa-`/`yakwa-` (Red) or
`yonkwa-` (Blue) prepended naively; flagged as **unverified** until
confirmed. Won't be used for any golden test until the prof weighs in.
Priority: blocking for the Phase-2 stative engine

---

## Q-003 — `shi-` contraction completeness
Page: p.219
Question: The book shows `shi-` + `ye-` = `shiye-`, `shi-` + `t-` =
`shit-`, `shi-` + `te-` = `sha'te-`. Are those all the contractions
in Year 1, or are there others (e.g. `shi-` + `wa-`, `shi-` + `yo-`)?
Engine meantime: encodes only the three shown + the base case
`shi- + X = shiX`. Flagged `TODO: verify`; more slot in cleanly if
found.
Priority: verification

---

## Q-004 — "Two Ms / M&F" on p.4 = third person?
Page: p.4 (top grid)
Question: The user is confident this means **third-person dual**
(those two, male or mixed), not second-person dual (you two), because
p.4's top grid has a separate `you two` row and because p.6/p.7 use the
same label for third person. Confirm?
Engine meantime: treats it as `3du.m` / `3du.mf`. User-confirmed but
wanting professor confirmation.
Priority: verification

---

## Q-005 — Pre-prefix pages beyond pp.160, 176, 206, 219
Pages: multiple
Question: The student cannot find any further pre-prefix rules beyond
those four pages. Is that the complete set for Year 1, or is there a
dedicated chart/page for pre-prefix combinations (e.g., `shi-` + `en-`,
`yah te-` + `shi-`) that we should look at?
Engine meantime: rules-group PP is drafted for pp.160/176/206/219 only;
designed to extend when more arrive.
Priority: nice-to-have

## Q-007 — Asterisk colors on p.8 (Purple chart)

Page: p.8
Question: The printed p.8 chart has color-coded asterisks (red, blue,
black, and yellow-highlighted variants) next to some prefix cells.
These presumably correspond to footnote numbers 8–11 (which appear
on pp.9, 11, 12, 13). Can you confirm the mapping?

Engine meantime: `note` records the raw asterisk count ("*" or "**")
as OCR collapsed them. The rules layer doesn't rely on `note` yet.
Priority: verification.

## Q-008 — Multiple row labels expanding to the same pair (p.8 Purple)

Page: p.8
Question: Several p.8 rows expand to the same canonical (subject, object)
pair with different prefix values:

  (3sg.f, 3sg.f): "she, they ➔ her" gives yontate*, and
                  "she, they ➔ it, her" gives konwa.
  (3pl.f, 3sg.f): "she, they ➔ her" gives yontate*,
                  "she, they ➔ it, her" gives konwa, and
                  "they (Fs) ➔ her, them" gives yakoti.
  (3pl.f, 3pl.f): "she, they ➔ them (Fs)" gives konwati,
                  "they (Fs) ➔ her, them" gives yakoti.
  (1du.in, 3sg.m): "you + I ➔ him" gives etshiteni*, and
                   "you two/all + I ➔ him" gives etshitewa*.

Which is correct in each case? Is "she, they" meant to include 3pl.f,
or is it a separate category from "they (Fs)"? Does "it, her" mean
"it or her" (both objects) or something else?

Engine meantime: PURPLE dict uses last-wins (the row later in the
source wins), with the conflict recorded in `note`; and for
(1du.in, 3sg.m) the "you two/all + I" row is being read as 1pl.in
only (removing its 1du.in expansion).
Priority: verification.
---

(Add new questions above this line, most recent first. Assign
Q-006, Q-007, ... sequentially.)
