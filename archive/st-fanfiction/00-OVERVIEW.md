# Star Trek Fanfiction archive — overview for the LCARS Library Computer

*Exported Dec 1, 2026 from Arcadia's claude.ai project "Star Trek Fanfiction", for Phase 1 ("Migrate existing project docs → records") of `lcars-library/PROJECT-OUTLINE.md`. Files keep their original project paths so every cross-reference inside them still resolves.*

## What's in here

| Folder | What it is | LCARS continuity | Default status for imported facts |
|---|---|---|---|
| `carrington/` | **Star Trek: Carrington**, the main fic: planning, ledgers, audits, character references, the rehaul ledger | **Omega-001** (Carrington / the Cretean timeline) | Facts marked [Carrington] → **Carrington**; [Decided]/[Arcadia] → **Carrington** or **Theory**; [Proposed] → **Proposed**; [Open] → **Open**; [Canon] → **Canon** |
| `reference/` | Cross-project science and lore: Vulcanoid xenobiology, telepathy, esper studies, cosmology (Q, Progenitors, the Forge, Yggdrasil), the Iconian network, the xenology decision ledgers, SNW S1–4 canon reference, STA library index, Shackleton Expanse summary | Mostly Omega-001; canon summaries are Prime | [Canon] → **Canon**; [Model]/[Headcanon] → **Proposed** unless a ledger adopted it (then **Theory**) |
| `vulcan-conlang/` | The Vulcan language family (Proto-Vulcan → Classical → Unified → Federation Standard, Romulan branch): dictionaries, grammar, orthography, morphology, anatomy vocabulary, telepathy and social-life guides, lexicon CSVs | All branches (language is setting-wide); Omega-001 for fic usage | Lexicon `source` column: canon → **Canon**; novel/VLD/fandom → **Apocrypha** or **Adopted**; built/designed → **Carrington** |
| `polis-legacy/` | The multi-generation STA campaign design (2254–2420), species registry, Captain's Log solo rules | Omega-001 | **Carrington** / **Proposed** per row tags |
| `alan-rada/` | Three theory and character docs from the earlier **Kelvin-timeline** Alan Rada fic, kept because Carrington docs cite them (biophysics of telepathy, abilities model, origin) | **Kelvin** | Kelvin-branch facts; only the theory toolkit's science carries over |
| `sta-oracle/`, `sta-template/`, `astra/` | Tool specs: the STA GM Oracle (rules engine, table filler), the Scrivener Captain's Log template, ASTRA astrometrics checkpoints and generators | — (add-on material) | Feed the **Operations** and **Astrometrics** add-ons, not the record store |
| `lcars-library/` | The LCARS project outline itself | — | — |
| `extras/game-sheets/` | Alan Rada's STA 2e and Captain's Log character sheets by term (2250–2254) and the USS *Crete* starship sheet (PDF) | Omega-001 | Captain's Log add-on |

**Not included (on purpose):**
- **Chapter prose** (Carrington Ch1–57, the Kelvin fic Ch1–21): being rehauled and edited. Chapters are still the top authority for on-page facts; cite them by chapter number (the ledgers already do).
- Remaining Kelvin-fic planning docs (voice guide, episode engine, story timeline, cast notes, system prompt, chapter template, captain's log): ask if you want them added.
- The Modiphius Quadrant Map PDF (a commercial book file).

## Order of authority (from `reference/xenology-ledger-2026-11-18.md` §32, still in force)

1. Completed Carrington chapters and Arcadia's corrections
2. `carrington/threads-and-contacts.md` and `carrington/craft-notes.md`
3. The reference pages, as reconciled by the xenology ledgers (Nov 18 and Nov 19) and later dated decisions
4. The `vulcan-conlang` files
5. Screen sources

When two docs disagree, the **newer dated decision** wins inside the same tier. `carrington/reference/reference-index.md` says which reference file wins for each topic. Newest planning layer: the Nov 30 docs and `carrington/rehaul-ledger.md` (Dec 1).

## Tag vocabulary used across the docs → LCARS status

| Doc tag | Meaning | LCARS status |
|---|---|---|
| [Canon], [SCREEN] | On screen | Canon |
| [Semi-canon], novels, STA books, STO | Licensed, off screen | Apocrypha (Adopted/Adapted where a doc says it's used) |
| [Fanon], VLD, fan glossaries | Fandom convention | Apocrypha-equivalent; Adopted only where marked |
| [Carrington], [Written], [SET] | On the page / set in the fic | Carrington |
| [Arcadia], [Decided], [AUTHOR] | Arcadia's ruling | Carrington (story facts) or Theory (science models) |
| [Model], [Headcanon], [Proposed], [MODEL] | Working model or suggestion | Proposed |
| [Open], [OPEN] | Undecided | Open |
| [Superseded …] | Replaced by a dated decision | Keep as history; link to the superseding ruling |

## Topic guides

- `02-GUIDES/carrington-canon.md` — the main story's spine and where each fact lives
- `02-GUIDES/xenobiology.md` — Vulcanoid biology, esper science, Progenitors and the Forge
- `02-GUIDES/vulcan-xenolinguistics.md` — the conlang, how it's built, what to import
- `02-GUIDES/minshara-history.md` — Minshara (Vulcan) deep history, Surak, the Sundering, the Sol diaspora

`01-INDEX.md` lists every file with a one-line description.

## Source notes

- **Vulcan conlang:** copied from the master repository (`github.com/ArcadiaFrame/UTP`, folder `vulcan-conlang/`, Nov 18 commit `284bb43`). It is newer than the project copies (3,800 entries vs. 3,645); the project README says the repository wins. Includes the lexicon CSVs (`lexicon.csv`, `meanings.csv`, `derivations.csv`), which are the cleanest import source for a Language/lexeme schema. Corpus files (canon quotes) and tools are not included.
- **Carrington planning and reference docs:** current project versions. `carrington/tools/build_scrivener.py` and `build_scrivener_import.py` may be identical copies.
- **Raw transcripts** (`*/raw/*.txt`): source conversations kept as history. The species bible and ledgers supersede them.
