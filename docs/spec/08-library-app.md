# 08 · Phase 2: the LCARS shell and the Library

Status: **built, first pass** (Dec 2, 2026), for Arcadia to try and tune. Stack as decided in [04](04-stack-recommendation.md): SvelteKit (adapter-node) + TypeScript + SQLite with FTS5.

## How it fits together

```
data/records/**.yaml + .md      (source of truth, in git)
        │  python tools/build_index.py      ← validates nothing; run validate.py first
        ▼
build/library.sqlite            (git-ignored; delete and rebuild any time)
        │  node:sqlite (built into Node 22.13+, nothing native to compile on Windows)
        ▼
app/  SvelteKit server  →  browser
```

`build_index.py` reuses `build_links.py` (categories, eras, aliases, disambiguation, pending imports) and adds what the app needs: facets for filtering, links per view, relations both ways, the nesting tree, and full-text search. The file is replaced atomically, and the running app reopens it when it changes, so rebuilding never needs a restart.

## Visibility (GM vs players)

Enforced **on the server, at build time**:

* Every record is stored twice: whole (GM view) and with everything GM-only removed (players view): GM-only records, facts, nested values (a service-record row, a relation), `::: fact` blocks for hidden facts, and `::: gm` blocks in articles. Search, links and facet counts also have a players version.
* The app reads only the players columns in the players view, so GM-only text is never in the page or its embedded data.
* `characters` visibility counts as GM-only until accounts exist (Phase 8).
* No accounts yet, so the **GM / Players** switch in the bottom bar is a cookie, and GM is the default. Anyone at the screen can flip it. To give the group a copy they cannot flip, run a second server with `LCARS_VIEW=players` (the switch disappears and the cookie is ignored).
* Two checks prove it: `python tools/build_index.py --selftest` (the database) and `npm run check:players` (the running app: every page with GM-only content, fetched as a player). Both were shown to fail when visibility handling is deliberately broken.

## What the Library does

| From | In the app |
|---|---|
| Memory Alpha | Article page: infobox from `views.yaml`, article prose with `[[id\|label]]` wiki links, facts with their five tags, relations both directions (a relation written on one record shows on the other), "What links here", sources, categories, pending wiki imports, "Cited by" on source pages, category member lists |
| 5e.tools | `/library`: filter by type, status, continuity, source kind, era, decade, category and a year range, plus full-text search. Within a group any ticked value matches; across groups all must. Status and continuity also match facts inside a record, so ticking "Adapted" finds Gary Mitchell. Counts show what each option would give |
| Kanka | `/library/nesting`: places, organizations and categories as trees, and a breadcrumb on each article. Nesting comes from `parent`, `region`, `system`, `located_in`, `bodies`, or `located-in` / `part-of` / `orbits` / `subordinate-to` relations |
| Spec 01 | **Read as** (bottom bar): the infobox shows effective data for one continuity (default Carrington): facts with a `field` overlay the data, and `supersedes` wins. Facts outside the chosen continuity are dimmed. "All" shows the raw record |
| Design 03 | Tokens straight from `design/tokens.css`; **TNG / TOS** switch; fonts self-hosted from npm (`@fontsource`), no calls out; frame folds into a top strip under 700px for iPad portrait and phones |

Sources and wiki imports are hidden from the browse list unless picked under Type, so the list reads like articles.

## Gaps found in the data (not app bugs)

* **Places barely nest yet**: only Earth sits under Sol. Most planets have only a `location` sentence from the wiki; the nesting page shows it next to each one so `system` / `located_in` are quick to fill in. Organizations nest better (Section 31, Starfleet).
* Only Gary Mitchell has article prose (`.md`); other pages are built from summary, infobox, facts and relations.
* Gary Mitchell's record `summary` (players-visible) says "saved in Carrington", which gives away the GM-only survival fact. [Guess] Arcadia may want that summary reworded.

## Not in this phase

Accounts and per-character visibility (Phase 8), editing (files stay the way to change things), Adjudication queue UI (Phase 3), compendium cards and stat-block filters (Phase 4), timelines (Phase 5).
