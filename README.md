# lcars-library

Private LCARS library computer for Star Trek Adventures and *Star Trek: Carrington*. It holds canon (Memory Alpha), licensed apocrypha (Memory Beta) and Carrington's own continuity, and records what is true **in the Carrington reality**.

**Private.** For Arcadia and her TTRPG group only. Homelab only, never public. Book content and Carrington spoilers stay in this repo.

## Status

- **Phase 0 (Spec):** done. Schemas validate the sample records.
- **Wiki structure + importer:** first sample batch Dec 1, 2026 (9 records from Memory Alpha and Memory Beta, as candidate facts). See [06-wiki-structure.md](docs/spec/06-wiki-structure.md) and [07-wiki-import.md](docs/spec/07-wiki-import.md).
- **Phase 2 (LCARS shell + Library):** first pass Dec 2, 2026: a SvelteKit app over a SQLite index built from the files, with a JSON API (`/api/v1`), Docker hosting and an Electron desktop app. **How to run it: [app/README.md](app/README.md).** See [08](docs/spec/08-library-app.md) and [09](docs/spec/09-api-and-clients.md).
- **Phase 1 (Migrate):** first pass done Dec 1, 2026. Carrington facts are browsable as files: start at [docs/catalog.md](docs/catalog.md). See [05-phase-1-migration.md](docs/spec/05-phase-1-migration.md).

```sh
pip install -r requirements.txt
python tools/validate.py --selftest   # every record valid, 16 bad records rejected
python tools/build_tokens.py          # design/tokens.css + contrast checks
python tools/build_catalog.py         # docs/catalog.md
python tools/import_project_docs.py   # refresh source records after a new archive export
python tools/import_wiki.py plan      # Memory Alpha / Beta import (spec 07)
python tools/build_links.py           # backlinks, categories, eras -> build/links.json
python tools/build_index.py --selftest  # build/library.sqlite for the app; proves the players copy has no GM-only content
python tools/build_obsidian.py --out "<vault>/LCARS Library"   # read-only Obsidian notes, one per record
cd app && npm install && npm run dev  # the Library at http://localhost:5173 (see app/README.md)
```

The tools read and write UTF-8 themselves, so on Windows `PYTHONUTF8=1` is no longer needed.

**Obsidian:** `tools/build_obsidian.py` writes every record as a markdown note with `[[links]]` between records (default `build/obsidian/`, git-ignored). The Carrington Codex vault keeps a generated `LCARS Library` folder; its own notes link in with `lcars_id`. Notes are never edited: change the YAML and regenerate. The script only replaces files listed in its own manifest and refuses any folder it didn't create.

| Read | What |
|---|---|
| [docs/spec/01-fact-model.md](docs/spec/01-fact-model.md) | Record shape, the five tags and how they inherit, facts, relations, the 11 types, source handling, validator rules |
| [docs/spec/02-status-and-adjudication.md](docs/spec/02-status-and-adjudication.md) | Status values and tag rules, continuity branches, the adjudication queue |
| [docs/spec/03-design-system.md](docs/spec/03-design-system.md) | LCARS tokens, free fonts, TNG/TOS eras, contrast |
| [docs/spec/04-stack-recommendation.md](docs/spec/04-stack-recommendation.md) | Framework/DB: **SvelteKit + SQLite [Decided]** |
| [docs/spec/05-phase-1-migration.md](docs/spec/05-phase-1-migration.md) | What Phase 1 migrated, the rulings, conventions, open questions |
| [docs/spec/06-wiki-structure.md](docs/spec/06-wiki-structure.md) | Wiki + Kanka + 5e.tools structure: infoboxes, links and backlinks, categories, redirects, disambiguation, eras, compendium views |
| [docs/spec/07-wiki-import.md](docs/spec/07-wiki-import.md) | Memory Alpha / Beta importer, licences, scope, first sample |
| [docs/spec/08-library-app.md](docs/spec/08-library-app.md) | Phase 2 app: build step, GM/players visibility, what the Library does, data gaps |
| [docs/spec/09-api-and-clients.md](docs/spec/09-api-and-clients.md) | API v1 as the contract for the browser, the desktop app and a later Foundry module; Docker |
| [docs/catalog.md](docs/catalog.md) | Every record, browsable |

## Layout

```
schema/common/      shared schemas: tags, status, source ref, date range, visibility, fact, relation, STA blocks
schema/entities/    one schema per type: person, species, organization, ship, ship-class, star-system,
                    event, mission-brief, theory, publication, award, source, ruling,
                    category, disambiguation, wiki-import
data/vocab/         continuities.yaml, statuses.yaml, eras.yaml, views.yaml, wiki-licences.yaml, wiki-titles.yaml
data/wiki/          imported wiki text, verbatim, with attribution (private)
data/records/       the library itself: <type>/<id>.yaml (+ optional <id>.md article)
tests/invalid/      records that must fail validation
design/             tokens.json (source), tokens.css (built), preview.html
archive/st-fanfiction/  Arcadia's project docs, verbatim (cited by source.doc-* records)
tools/              validate.py, build_tokens.py, build_catalog.py, build_links.py, build_index.py,
                    build_obsidian.py, import_project_docs.py, import_wiki.py (+ wiki/), create_from_imports.py,
                    workspace.py (GM workspace saves)
app/                SvelteKit LCARS shell + Library + GM screen + /api/v1 (reads build/library.sqlite)
campaign/           GM workspace: records made on the GM screen, their pictures, defaults
mcp/                MCP server (search, research, workspace notes) over the API
desktop/            Electron desktop app (local server or network server)
Dockerfile, docker-compose.yml, docker/   home-network hosting
```

## What's in the library

Phase 0 samples (Vulcan, Human, Sol, the barrier crossing) plus the Phase 1 migration: the Crete and her crew with STA 2e stats, the leads and supporting cast, the timeline spine, every titled paper, the decorations, the theories, the Crete mission plan and the rulings where Carrington departs from canon. Values marked **[Guess]** must be checked before anything relies on them.

## Open questions

- **Wiki licences**: checked Dec 1, 2026 (spec 07). Memory Alpha is CC BY-NC 4.0; Memory Beta is CC BY-SA by config with non-commercial terms on its own page, so we apply both.
- **Full wiki import**: not done; only the sample. Arcadia to choose how far to go.
- Carrington's earliest divergence point from Prime.
- One LCARS era style or several; TOS palette.
- Whether `apocrypha-general` should be split into per-line branches.
- Hosting machine; import scope; Kanka alongside.

## Licences and attribution

Memory Alpha and Memory Beta content is used non-commercially with attribution (site name + page link on every imported fact, revision ids kept). STA book content is page references and our own summaries only. Fonts are SIL OFL. No franchise logos. Star Trek and related marks belong to their owners; this is a private, non-commercial fan reference.
