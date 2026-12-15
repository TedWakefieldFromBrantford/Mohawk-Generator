# Rules Layer

Every rule has: stable ID (cited in trace), layer, source page,
trigger predicate over FormContext, transform, verbatim examples from
the book, and a verification status (verified | todo).

## Layers

  2.5  pre_prefix    pre-prefix composition (Group PP)
  3    cell_variant  stem-conditioned substitution of a matrix cell
                     (Group P5)
  5    phonology     post-concatenation string mutations (Groups P6-13)

Note: layer numbers refer to the seven-step assembly in
TRACE_SCHEMA.md. "Layer 2.5" because it sits between
resolve_pre_prefixes (step 1) and select_cell (step 3): composition
happens at step 2.

## Group P5 — Exceptions to RED & BLUE (page 5)

### R-P5-1 — weak `e` drop in ke-/hse-
- Layer: 3
- Source: p.5 rule 1
- Trigger: cell_prefix ∈ {ke-, hse-} AND (
             root_initial ∈ {h, y}
             OR (root_initial = k AND root_id in CURATED_KE_K_DROP))
- Transform: ke- → k- ; hse- → hs-
- Examples: kyentéri, wakyentéri, tekhwíhstayens, wakhwíhstayen,
  kkaranòn:we's, wakká:rayen
- Counter-example: wakeksà:tayen (e stays)
- Verification: verified for h / y; TODO for the -k list (curated)
- Curated seed: CURATED_KE_K_DROP = { "-eksà:tayen" }  # e stays

### R-P5-2 — `ik-` i-drop under prefixation
- Layer: 5
- Source: p.5 rule 2
- Trigger: cell_prefix = ik- AND any pre_prefix present
- Transform: ik- → k-
- Example: íkhswens → yah tékhswens
- Verification: verified

### R-P5-3 — `ts-` → h before -y roots under prefixation
- Layer: 5
- Source: p.5 rule 3
- Trigger: cell_prefix = ts- AND root_initial = y AND pre_prefix present
- Transform: ts- → h- (t drops)
- Examples: tsì:teron → yah téhsi:teron ;
            tsyentéri → yah téhsyentéri
- Verification: verified

### R-P5-4 — `it-` i-drop before -hs roots under prefixation
- Layer: 5
- Source: p.5 rule 4
- Trigger: cell_prefix = it- AND root_initial = hs AND pre_prefix present
- Transform: it- → t-
- Example: íthswens → yah téthswens
- Verification: verified

## Group P6-P13 — Annotations on standalone charts

  R-P6-n5    h_prefixion_restore         layer 5   p.6
  R-P6-n6    a_i_root_elision            layer 5   p.6
  R-P7-n7    transitive_a_i_elision      layer 5   p.7
  R-P8-n8    purple_a_i_elision          layer 5   p.8
  R-P9-n8b   purple_exception_rows       layer 5   p.9
  R-P11-n9   etshe_e_drop                layer 5   p.11
  R-P12-n10  hshe_h_drop                 layer 5   p.12
  R-P13-n11  ta_to_hs                    layer 5   p.13
  R-P13-n11a take_to_tak_before_HKY      layer 3   p.13
  R-P13-n11b tehske_negative_mutation     layer 5   p.13
  R-P13-n11c HK_Y_negative_table         layer 5   p.13

Populated with triggers/transforms/examples as each unit's work
begins. Some may prove to be one rule cited on two pages (e.g.
R-P6-n6 and R-P7-n7 look like one phonological rule); keep separate
IDs so the trace can cite the exact page the student is looking at.

## Group PP — Pre-prefix composition

Sub-rules for step 2 (compose_pre_prefixes). Sources as documented;
EXTENDABLE — if more pre-prefix pages surface, append sub-rules
without changing the state machine's shape.

### PP-te-t-mutation (te- ↔ t-)
- Layer: 2.5
- Source: Unit 6 p.176 ("the te- and t- pre-prefixes change forms
  depending on the personal prefix and the verb aspect")
- Trigger: root requires or chooses a te-/t- pre-prefix
- Transform: choose te- or t- based on (person_prefix, aspect);
  exact table populated from Unit 6 charts when we build them
- Verification: TODO — need Unit 6 chart-level extraction

### PP-en-ten (future pre-prefix)
- Layer: 2.5
- Source: Unit 7 p.206 ("en- or ten- pre-prefix")
- Trigger: tense = future AND any pre_prefix present that combines
- Transform: en- before certain person prefixes; ten- before others
  (the difference tracks whether a te-/t- pre-prefix is also
  required by the root/aspect)
- Examples: enkonnorónhkwake (no te-) vs tenkatska'hònsheke (te- present)
- Verification: verified for the two examples; TODO for the full set

### PP-a-ta (conditional pre-prefix)
- Layer: 2.5
- Source: Unit 7 p.206
- Trigger: tense = conditional
- Transform: a- / ta- (parallel to en-/ten-)
- Verification: TODO

### PP-shi-contraction
- Layer: 2.5
- Source: Unit 7 p.219
- Trigger: mode = "when"
- Transform:
    shi- + ye- = shiye-
    shi- + t-  = shit-
    shi- + te- = sha'te-
    shi- + X   = shiX     (base case)
- Examples: shihonnónnhe, shiyésene'skwe, shityakenì:teron,
            sha'teyonkwatskà:hon
- Verification: verified for the three contractions; treated as
  complete for Year 1 (see QUESTIONS_FOR_PROF Q-003)

### PP-yah-te (negation)
- Layer: 2.5
- Source: Unit 5 p.160
- Trigger: polarity = negative AND not a command
- Transform: yah + te- pre-prefix, possibly with further
  contraction (e.g. yah th + vowel-initial) — exact behavior to be
  derived from Unit 5/6 negative grids during extraction
- Examples: yah teká:tons, yah thaká:ton' (neg definite)
- Verification: TODO — negative composition is grid-shaped; will
  be extracted

### PP-tohsa-command (negative command)
- Layer: 2.5
- Source: Unit 5 p.160
- Trigger: polarity = negative AND tense = command
- Transform: tóhsa + (command form)
- Examples: tóhsa sá:ton
- Verification: verified

### PP-stacking
- Layer: 2.5
- Source: pp.176, 206, 219
- Trigger: more than one pre-prefix applies (e.g. en- + te-;
  shi- + te-; yah + te- + en-)
- Transform: left-to-right composition, each sub-rule applied in turn
- Examples: tenkatska'hònsheke (en- + te-), sha'teyonkwatskà:hon
            (shi- + te-), yah tha'te...- (yah + te- + contraction)
- Verification: TODO — the combination cases are where most
  pre-prefix complexity lives; will be checked unit by unit

## Group LEX — Lexical irregulars

Genuine lexical irregulars labeled "Irregular Verbs" in the book
(p.217) plus the p.163 irregular "say" verb. NOT phonological.

  LEX-IRR-dead    "-hé:yon"                p.217
  LEX-IRR-small   "-ká:'a"                 p.217
  LEX-IRR-say     "-aton / -ihron / -en"   p.163

Full paradigm rows for these come from pp.163, 217 extraction.

## Open questions

- R-P5-1's "-k list" is a curated set seeded with `-eksà:tayen`
  (the e-stays counter-example). Grows as -k roots are encountered.
- Some PP sub-rules (PP-yah-te, PP-stacking) are grid-shaped rather
  than stated in prose. Extract from the negative grids directly.
