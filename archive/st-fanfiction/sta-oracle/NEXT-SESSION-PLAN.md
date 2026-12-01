# STA GM Oracle: next session plan (updated 2026-11-26)

**Division of work:** Claude produces the data files, field maps, rules specs and test fixtures. ChatGPT implements them in the app.

## Done 2026-11-26

**Table Filler v1.1**
- All 352 roll tables filled from her PDFs, errata included.
- 62 species' sample names, plus the species-by-era tables.
- crew-manifest-spec.md. ChatGPT brief: v0.4.2.

**Sheet Kit v1.0**
- Field maps for every fillable field on her four sheet PDFs:

| Sheet | Fields | Notes |
|---|---|---|
| 2e character | 58 | six faction styles |
| 2e starship/station | 95 | six styles |
| Starfleet Support File | 78 | two NPCs per page; era and faction emblem layers |
| Captain's Log forms | 151 | three pages |

- Schemas: character (additive update), starship/station, support NPC, Captain's Log record.
- `fill_sheets.py`: pypdf only. Runs pip/tick boxes, flows text across ruled lines, shrinks text to fit, renames fields on repeated pages, and switches emblem layers.
- builder-flow.md: lifepath Core pp.97–141, starship creation pp.192–235, supporting characters pp.144–147, each with table IDs and checks.
- test_sheets.py: 40 checks, all passing on her PDFs.
- ChatGPT brief: v0.4.3.

## Order for Arcadia
Send ChatGPT v0.4.2 first, then v0.4.3.

## Open question
Do the player characters all stand Alpha shift together, or are they spread across shifts? Alpha is the default for now.

## Next
1. Glossary and index: Claude's own glossary, plus each book's index terms and pages.
2. SQLite library: FTS5 page text, sections, index terms, entity candidates for approval. Local only.
3. Supporting-character stat generation rules summary, for the manifest's Generate stats button, if RULES-ENGINE.md lacks it.
4. Portrait and ship-image boxes in fill_sheets.py.
