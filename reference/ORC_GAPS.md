# OCR Gap Survey

Purpose: Identify blank cells, faint text, or missing content in the
OCR source files before we build the extractor. Classify each gap as:
- **Worksheet blank**: intentionally empty on the page (student fills it in).
- **OCR drop**: a form exists in the printed book, but the OCR missed it.
- **Structural**: a table or page is missing entirely.

The extractor will turn "worksheet blank" gaps into `unresolved` test
rows (feeding the fluent-speaker worklist). It will skip "OCR drop"
gaps until we can fix the source.

## Unit 5 (`unit_5_part_2.md`)
Status: **No gaps.** Every paradigm table (pp.159–165) is fully
populated. The only "missing" cells are intentional blanks in the
Command column (e.g., 1st person doesn't have a command form; 3rd
person doesn't either). The extractor handles these by skipping
cells where the column header says "COMMAND" and the person is
1sg/3sg.

**Note on duplicate file:** `unit_5_part_1.md` is a truncated copy of
`part_2` (cuts off at p.168). The extractor will parse only `part_2`
and ignore `part_1`.

## Unit 6 (`unit_6.md`)
Status: **Multiple structural/work-sheet gaps.**
- **te-...-hthar (p.183):** The 1st/2nd/3rd singular rows for Command,
  Habitual, and Perfective are completely blank. The book likely
  omitted them because "talk with s.o." is inherently a plural/dual
  action (you can't talk with someone by yourself). The extractor
  will treat these as worksheet blanks (unresolved).
- **t-...-yerit (p.195):** Same pattern, but only for 1st person.
  `tkyé:rits` is given for I, but the command row is blank.
- **t-...-ahrat (p.197):** Similar, but only for 1st person.
  `tkà:rats` is given for I, but the command row is blank.

## Unit 7 (`unit_7.md`)
Status: **Two distinct gap types.**
- **pp.208–215 (Stative Adjectives):** These are **1sg-only** paradigm
  lists. They are *not* gaps; they are a different table shape (Shape
  4a in `EXPECTED_FORMS.md`). They provide 5 tenses for the "I" person
  for ~80 roots.
- **p.216 (`-ahsénthos`, `-hwihshenhé:yon`):** The cells read
  `te___ahsénthos`. This is a **template blank**. The person prefix is
  literally blank in the book, meaning the student must fill it in.
  The extractor must recognize `te___` as a template and emit
  `unresolved` goldens for these 15 rows.
- **p.217 (Irregular Verbs):** Fully populated.
