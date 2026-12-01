# 04 · Framework and database recommendation

**[Decided 2026-12-01]: SvelteKit + SQLite**, as recommended below. Nothing is built yet; Phase 2 starts from this.

## Recommendation

| Layer | Pick | Why |
|---|---|---|
| Source of truth | Markdown + YAML in git **[Decided]** | Already in place. |
| Validation, import, index build | **Python** | Matches the outline (MediaWiki API, wikitext parsing). The validator is already Python. |
| Index / DB | **SQLite**, rebuilt from the files on every change | One group, thousands to tens of thousands of records: SQLite is plenty, it's a single file, and it can be deleted and rebuilt (spec §8). Postgres adds a server to run for no gain at this size. |
| Search | **SQLite FTS5** first; Meilisearch only if needed | FTS5 is inside the same file, no extra service. Move to Meilisearch if typo-tolerance or faceting gets painful. |
| Web app | **SvelteKit** with `adapter-node` | The modules are app-like (Adjudication queue, Compendium filters, GM Console, "as of stardate" sliders) and need logins. Visibility filtering **must happen on the server**, so a purely static site can't do Phase 8. SvelteKit does server routes, forms and auth in one small Node process, and pages render fast on an iPad. |
| Auth | Simple local accounts (or Tailscale identity headers) with roles gm / player | Homelab-only, a handful of users. |
| AI layer | Lai reads the same SQLite index through a small retrieval endpoint that applies visibility before anything reaches the model | Answers can only cite what the asker may see. |

Build loop: `git pull` → `python tools/validate.py` → `python tools/build_index.py` (Phase 2) → `build/library.sqlite` → SvelteKit serves it. A file watcher or git hook reruns the build.

## Alternatives considered

| Option | Good | Why not first choice |
|---|---|---|
| **Astro** (static, content collections) | Superb for markdown articles; Library alone would be quick | Visibility per player needs a server anyway; Astro's server mode works but the interactive modules would be islands bolted on. A fine second choice if Arcadia prefers it. |
| Postgres | Richer queries, concurrent writes | Writes go to files, not the DB, so its strengths go unused. |
| Kanka alongside | Ready-made UI now | Separate data that drifts from the files. If used during the build, treat it as read-only. (Still **[Open]**.) |
| Static per-role builds | Zero server | Breaks down with per-character visibility (one build per player per spoiler state). |

## Open questions this doesn't settle

Which homelab machine hosts the app vs. Lai; how much of Memory Alpha to import first; Memory Beta's licence.
