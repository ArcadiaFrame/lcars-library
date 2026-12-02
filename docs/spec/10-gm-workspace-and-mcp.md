# 10 · GM workspace (Kanka mode) and the writing connection (API + MCP)

Status: **[Proposed]**, first slice built Dec 2, 2026. Arcadia (Dec 2): the GM needs a Kanka mode, a sub-database she can edit and build that works with the rest of the ship's computer (not only Foundry), and an API or MCP connection for working on the writing. Then: the GM screen is for personnel entries, tagged entries, insertions and wiki topics to present to players, with screenshots (e.g. from ASTRA) when building planetary and stellar systems, for play and for the fic. Then: a STORM-style research path, database first, then a language model, then (maybe) online, then review and answer.

## Reading of the ask

* **Kanka mode** = a GM workspace inside the Library where she creates and edits campaign entities in the browser or desktop app (people, places, organisations, sessions, quests, notes), nests them, links them to each other and to canon, and keeps them GM-only until she reveals them.
* **Sub-database, editable and buildable** = the workspace has its own folder of records, separate from the curated library (canon, apocrypha, migrated Carrington docs), but built into the same index so everything links both ways and every client (web, desktop, Foundry, ASTRA, GM Oracle, Captain's Log) reads it through the same API.
* **API or MCP for writing** = while writing chapters (with Claude Desktop, Claude Code or Lai), the assistant can look things up in the Library and drop notes or drafts into the workspace.
* **Screenshots** = any workspace entry can carry pictures; each picture has its own visibility, so a system chart can stay GM-only while the planet entry is revealed.
* **Research (STORM-style)** = the Library's part is the first step: a dossier built from the database alone. The later steps (language model, web, review) belong to the Computer (Phase 7), planned in the Starfleet Command STA stack plan; they call this endpoint and save what they conclude back as Theory or Proposed notes.

## Decisions taken in this slice (reversible)

| Question | Choice | Why |
|---|---|---|
| Where edits are stored | **Files**: `campaign/records/<type>/<id>.yaml` (+ `<id>.md` body), same schema as library records | Keeps "files are the source of truth" (spec 04): git history, diffs, backups and Gitea sync work as they do now. The index is still rebuilt from files, in about 3 seconds |
| Same repo or separate | This repo by default; `LCARS_WORKSPACE` points at any other folder (e.g. its own Gitea repo, like ASTRA) | Ids can link to library records and the validator checks them; splitting later is a path change |
| What can be edited | **Workspace records only.** Library records stay file-and-adjudication only (Phase 3) | Protects canon and the rulings rule in CLAUDE.md; promoting a workspace record into the library is a Phase 3 action |
| Defaults for new entries | Continuity `polis-legacy` (the campaign), status `carrington`, visibility **gm**, source `source.gm-workspace` | GM content starts hidden; she reveals by switching visibility to players. Defaults live in `campaign/workspace.yaml` |
| Who may edit | Never on a players-locked server. On a GM server: when it listens on `127.0.0.1` only (the desktop app's own server), or with `LCARS_EDIT_TOKEN` (Docker / LAN): the UI asks for it once and keeps it in a cookie; API and MCP clients send `Authorization: Bearer <token>` | Pre-Phase 8, so people on the LAN can read the players port but can't change anything |

## Workspace

* New record types for campaign play, Kanka-style: **`note`** (journal, free text), **`session`** (date, stardate, who played, what happened), **`quest`** (status, giver, steps), **`site`** (a place below planet level: station, city, building, room). People, organisations, ships, planets, events and the rest use the existing types.
* Every workspace record carries the five tags like any other. The edit form shows them as plain choices (status, continuity, when, who can see it).
* **Nesting:** `site.data.located_in` (planet, system, region or another site) and organisation `parent`; shown in the Nesting tree and breadcrumbs.
* **Relations** to anything in the library or workspace, both directions (spec 06).
* **Pictures:** `images: [{file, caption, credit, tags}]` on any record; files live in `campaign/media/<id>/`. Uploaded on the edit form (png, jpg, webp, gif, up to 20 MB). A picture is GM-only by default; `/media/<id>/<file>` serves it only if the record and that picture are visible in the view.
* **GM screen** (`/gm`, GM view only): unlock, quick note, "New" buttons per type, and the workspace list with Reveal / Hide. The edit form (`/gm/edit/<id>`, `/gm/new?type=`) is Kanka-like: structured fields per type (person: name, species, affiliations, born...; site: kind, located in...; planet, star system, quest, session, note, ship, organization, event), article markdown with `[[links]]` and `::: gm` blocks, relations, pictures, and an "Other details (YAML)" box for every other field the schema allows. Fields a schema requires get a plain default (a person's name from the title), so a quick entry always saves.
* **Quick note:** one box on the GM screen ("a line about tonight's session") makes a `note` straight away.
* **Build:** saving writes the YAML, validates that one file against the schemas and the whole library, and rebuilds the index. A save that fails validation is refused with the validator's message, and the file is left as it was.
* `campaign/` is committed to git like everything else (she commits and syncs to Gitea as now; an "auto-commit on save" option is [Open]).

## Write API (added to v1)

| Endpoint | Does |
|---|---|
| `GET /api/v1/workspace` | Workspace info: path, defaults, types it can create, whether this client may edit |
| `POST /api/v1/workspace/records` | Create (JSON body: type, title, summary, body markdown, data, tags, relations). Id is made from the title if not given |
| `PUT /api/v1/workspace/records/{id}` | Replace a workspace record |
| `PATCH /api/v1/workspace/records/{id}` | Append to the body, add relations, change visibility |
| `DELETE /api/v1/workspace/records/{id}` | Delete a workspace record (git keeps the history) |

| `POST /api/v1/workspace/records/{id}/images` | Add a picture (multipart: `file`, `caption`, `credit`, `visibility`) |
| `POST /api/v1/workspace/unlock` | Browser unlock: `{"token": ...}` sets an httpOnly cookie |
| `GET /api/v1/research?q=` | Research dossier (below). `format=markdown` for the text only |

Library records answer `403` to every write. Writes must be JSON (or multipart for pictures) and, from a browser, same-origin.

## Research dossier

`GET /api/v1/research?q=...&limit=8&lens=omega-001`. Library only: no language model, no web. In the view asked for, so a players dossier holds nothing GM-only (`npm run check:players` checks it).

* **records**: the best full-text matches (every word, then any word if that finds little), with summary, a snippet, infobox, status, continuity and sources.
* **facts**: each fact on those records with its claim, status, continuity, sources and `supersedes`.
* **differences**: where one continuity's fact overrides another (Prime says..., Carrington says...).
* **gaps**: facts with status Theory, Proposed or Open.
* **related**: records one step away (relations and links both ways), ranked by how many matches they touch.
* **analytics**: counts by type and status, facts by status and continuity, year span.
* **citations**, a **suggested outline** for a wiki article or answer, and the whole thing as **markdown**.

The Computer's pipeline (Phase 7) is: this dossier, then reasoning over it, then outside sources only when asked, then review; results go back with `workspace_note` as Theory/Proposed, never Canon.

## MCP server

`mcp/`: a small MCP server (stdio) for Claude Desktop, Claude Code or any MCP client, talking to a Library server over the API. Tools:

| Tool | Does |
|---|---|
| `library_research` | The research dossier; the first call for any question |
| `library_search` | Filtered full-text list (type, status, continuity, year range, text) |
| `library_find` | Title and alias lookup |
| `library_get` | One record: summary, effective data for a continuity, facts with tags, relations, article |
| `library_resolve` | Title to id(s) |
| `library_tree` | Places / organisations tree |
| `workspace_list` | Workspace entries and whether this connection may edit |
| `workspace_note` | Add a GM note (optionally linked to records); status Theory by default |
| `workspace_create`, `workspace_update` | Create or change workspace records |

Settings: `LCARS_URL`, `LCARS_VIEW` (gm or players; players keeps an assistant writing player-facing text spoiler-safe), `LCARS_TOKEN` (the edit token; not needed against a desktop app's own server). Writes from the MCP tools can only use the statuses Theory, Proposed, Open or Carrington: never Canon, Apocrypha or a ruling status. Setup in `mcp/README.md`.

## Later

* Promotion: workspace record → library record through the Adjudication queue (Phase 3).
* Per-character reveals (`visibility: characters`) once accounts exist (Phase 8).
* Add-on hooks: ASTRA and the GM Oracle read and write workspace records through the same API (Phase 6/7 manifests).
* Calendars and maps (Kanka has them; not in this slice). Drag-and-drop pictures straight from ASTRA once it has an export button.
* Auto-commit on save [Open].
