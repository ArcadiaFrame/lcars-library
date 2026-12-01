# 02 · Status values, continuity branches and adjudication

## Status values [Decided]

Stored as lowercase slugs. Labels and rules also live in `data/vocab/statuses.yaml`.

| Slug | Label | Meaning | Needs a ruling? | Default for |
|---|---|---|---|---|
| `canon` | Canon | On screen | no | Memory Alpha imports, episodes, films |
| `apocrypha` | Apocrypha | Licensed, off screen, not ruled on yet | no | Memory Beta imports, STA books |
| `adopted` | Adopted | Apocrypha accepted into Carrington as-is | **yes** | |
| `adapted` | Adapted | Accepted with changes | **yes** (ruling must state the change) | |
| `not-in-carrington` | Not in Carrington | Exists in canon/apocrypha, not in this reality | **yes** | |
| `carrington` | Carrington | Original to the fic or campaign | no | Chapters, campaign docs |
| `theory` | Theory | Arcadia's working theory, tested and adopted | no | Theory records once adopted |
| `proposed` | Proposed | Suggested, not yet ruled on | no | Chat sessions |
| `open` | Open | Undecided | no | |

**Tag rules [Proposed]:**

1. A source's `default_status` is what importers assign (Memory Alpha → canon, Memory Beta → apocrypha, STA books → apocrypha, chat → proposed).
2. Only a ruling moves a fact to adopted / adapted / not-in-carrington. The fact links the ruling; the ruling lists the fact. The validator checks both directions.
3. A `canon` fact is never edited to say something else in Carrington. Instead, add a second fact for `omega-001` with its own status (and `supersedes`), so both stay visible.
4. A Theory record's status is `proposed` while `lifecycle` is proposed/testing, and `theory` once adopted. [Proposed: the validator could enforce this pairing; not yet.]
5. **[Decided, Arcadia, Dec 1]** Canon holds in Carrington by default: canon records list both `prime` and `omega-001`. Where a ruling or a Carrington theory gives a deeper or different account, that account wins, recorded as an `omega-001` fact with its own status (rule 3).
6. STA rules content is `apocrypha` by default (licensed, off screen). [Guess: Arcadia may prefer a separate "rules" flag.]

## Continuity branches [Decided list, Proposed shape]

Ids in `data/vocab/continuities.yaml`: `prime`, `kelvin`, `omega-001` (Carrington / Cretean timeline, the home branch), `prime-02` (SNW fic), `mirror`, plus `apocrypha-general` **[Guess]**, a holding branch for Memory Beta facts whose novel/game line hasn't been mapped yet.

Each branch can name its parent (`diverges_from`) and divergence point. The split itself is an **event record** with `kind: divergence`, so the reasoning has a home and Chronometrics can draw it. Omega-001's earliest divergence point is **[Open]** for Arcadia.

## Adjudication queue (spec §4.3), mapped to records

| Step | What happens | Where it lives |
|---|---|---|
| 1 Import | Importer writes candidate facts with source + default status. | Record `facts`, source `revision_id` |
| 2 Detect conflicts | Two facts on the same `field` with overlapping continuity + date range and different values. | Computed (Phase 3) |
| 3 Suggest | AI proposes a decision with reasons. | `ruling.data.suggestion` |
| 4 Arcadia rules | adopt / adapt (+ change) / not-in-carrington / leave-as-apocrypha. | `ruling.data.decision`, `change`, `reasons` |
| 5 Record | The ruling is its own record; facts link it via `tags.ruling`. | `data/records/ruling/` |
| 6 Re-check | When a watched source's revision changes, flag the ruling. | `ruling.data.watch[].revision_id` |

The sample `ruling.gary-mitchell-survives` shows the whole loop on the outline's own example. Its reasons and date are placeholders for Arcadia to replace.
