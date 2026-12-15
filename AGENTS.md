# AGENTS.md — mohawk_generator

## Project
Mohawk verb form generator. Generates conjugated Mohawk verbs from
textbook paradigms, with a full pedagogical trace. Python 3.12, `uv`.

## Commands
- `uv run pytest`: Run the full test suite.
- `uv run python -m mohawk.extractor`: Regenerate `tests/expected_forms/*.jsonl` from `source/*.md`.
- `uv run python -m mohawk.extractor --source source --out tests/expected_forms`: Explicit form.
- `uv run python -c "from mohawk.matrices import RED, BLUE, PURPLE; print(len(RED), len(BLUE), len(PURPLE))"`: Quick matrix count check.

## Architecture
- `mohawk/person_label_map.py`: canonical person labels (FROZEN strings). Do not rename `CANONICAL` keys without a coordinated migration.
- `mohawk/trace.py`: `FormContext`, `TraceNode`, `ConjugationResult`. Status strings are frozen.
- `mohawk/matrix_types.py`: `MatrixCell` (prefix_expression, page, note, highlighted).
- `mohawk/matrices/`: `RED`, `BLUE`, `PURPLE` (hand-transcribed from the book, not extracted). Key shapes:
  - `RED[(person, stem_class)]`, `BLUE[(person, stem_class)]`
  - `PURPLE[(subject, object, stem_class)]`
  - Stem classes: C, A, I, E, O.
- `mohawk/extractor/`: reads `source/*.md` into expected-form rows. Handles markdown tables, HTML tables, tab-delimited blocks, and paragraph-block formats. Output is `ExpectedForm` JSONL.
- `reference/`: canonical design docs. **Do not edit these as agent instructions**; they are the project specification. `AGENTS.md` is separate.
- `source/`: OCR'd textbook markdown. Treat as read-only unless correcting a specific OCR error (note page and change in `source/README.md`).
- `tests/expected_forms/`: generated JSONL (the primary test corpus). Do not hand-edit; regenerate with the extractor.

## Rules
- Never patch engine code to match a broken DB row. Fix the data.
- Predicted forms get `TODO: verify with fluent speaker` (status="pending").
- No heredocs for Unicode content. Use Python file writes or editor.
- The trace is pedagogical: every step must cite a source (page, rule ID, or override row).
- Do not modify `reference/PERSON_LABEL_MAP.md`'s canonical label strings (`"1sg"`, `"3sg.inan"`, etc.). They are frozen contract.
- Matrices are **hand-transcribed**, not extracted. Do not build a chart extractor; the source has ambiguities (p.6 `ra-` errata, p.8 conflicts) a hand-transcription resolves more cleanly. Design notes live in the matrix module docstrings.
- `MatrixCell.note` values (`"*"`, `"**"`, `"reverse of ..."`, `"conflict: also ..."`) are *recorded observations*, not parsed. The trace may cite them; the rules layer must not parse them to determine behavior.
- `MatrixCell.highlighted` is diagnostic only. Rules fire on their own conditions (root-initial, prefix value, pre-prefix state), not on `highlighted`. Use it to check rule completeness: "is there a highlighted cell that no rule fires on?"
- Unit 7 4a rows may have `verb_root = "-"`. This is a known gap (root is not printed in source; derivable after matrix work). Don't try to fix it in the extractor.

## Boundaries
- Never edit files in `instance/*.db` directly. (The DB doesn't exist yet; will hold verified overrides.)
- Never add a new canonical person label without updating `PERSON_LABEL_MAP.md`, `GLOSSARY.md`, `_self_check()` in `person_label_map.py`, and (if it needs matrix entries) `mohawk/matrices/`.
- Never guess at a Mohawk form. If unknown, leave `expected_form=""` with `status="unresolved"`.
- Never resolve a `MatrixCell.note` "conflict" silently. Leave the note in place; the conflict is documented in `QUESTIONS_FOR_PROF` Q-008.

## Reference (do not inline)
- `reference/PERSON_LABEL_MAP.md`: label contract.
- `reference/RULES.md`: rule IDs cited by trace nodes.
- `reference/TRACE.md`: assembly steps and status precedence.
- `reference/GLOSSARY.md`: terms.
- `reference/QUESTIONS_FOR_PROF.md`: open questions (Q-NNN).
- `HANDOFF.md`: state summary + decisions-and-why.
