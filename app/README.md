# LCARS Library: running it

Three ways to run the same Library, all reading the same index built from the record files. How they fit together, and the API: [docs/spec/09-api-and-clients.md](../docs/spec/09-api-and-clients.md). What the Library shows: [docs/spec/08-library-app.md](../docs/spec/08-library-app.md).

| Way | For | Start |
|---|---|---|
| **Desktop app** | Your Surface: double-click, runs everything itself, or opens the homelab server | [desktop/README.md](../desktop/README.md) |
| **Docker** | Hosting on the home network for the group (browsers, iPads, desktop app, Foundry) | below |
| **From source** | Working on the app | below |

## Docker (home network)

Needs Docker with Compose. From the repo folder:

```sh
docker compose up -d --build                     # GM view on http://<server>:3000
docker compose --profile players up -d --build   # also a players-only copy on :3001
```

* The repo is mounted read-only; nothing from it is baked into the image. After a `git pull`, the index rebuilds by itself within a minute (`REINDEX_SECONDS`).
* Give the group **port 3001** (players-only: no GM switch, and GM-only content never leaves the server). Port 3000 shows GM content to anyone who can reach it; `LCARS_GM_BIND=127.0.0.1` keeps it on the server machine only.
* Ports and binds: `LCARS_GM_PORT`, `LCARS_PLAYERS_PORT`, `LCARS_GM_BIND`, `LCARS_PLAYERS_BIND` (in a `.env` file next to `docker-compose.yml`, or the shell).
* **GM screen editing over the network:** put `LCARS_EDIT_TOKEN=<a long secret>` in that `.env`. Without it the GM service is read-only (the players copy never edits). The GM workspace `campaign/` is mounted writable; the container runs as uid 1000, so that folder must be writable by uid 1000 on the host.
* For a Foundry module on another machine, add `LCARS_CORS_ORIGINS: "http://<foundry-host>:30000"` under the service's `environment`.
* Homelab only: never forward these ports on the router.

## From source

Needs Node 22.13+ (Node 26 is fine; `node:sqlite` is built in, nothing native to compile) and Python 3.12 with `pip install -r requirements.txt`.

```sh
cd app
npm install
npm run index          # python ../tools/build_index.py  -> ../build/library.sqlite
npm run dev            # http://localhost:5173
npm run build && node build/index.js            # production, PORT=3000 by default
```

Windows PowerShell, players-only copy: `$env:LCARS_VIEW='players'; $env:PORT='3001'; node build/index.js`.

## API

`/api/v1` (JSON): `/api/v1/records`, `/api/v1/records/{id}`, `/api/v1/search?q=`, `/api/v1/resolve?title=`, `/api/v1/tree`, `/api/v1/vocab`, `/api/v1/research?q=` (library-first dossier), and the GM workspace writes under `/api/v1/workspace` (spec 10). Ask for the players view with `?view=players` or the `X-LCARS-View: players` header; a players-locked server ignores both. Details in spec 09.

## GM screen and MCP

* `/gm` (GM view): create and edit workspace entries (people, sites, quests, sessions, notes, planets, systems...), add pictures, reveal to players. Editing is allowed when the server listens on `127.0.0.1` (desktop app, `HOST=127.0.0.1`) or with `LCARS_EDIT_TOKEN`. Saves run `tools/workspace.py`, so Python must be on the path (or `LCARS_PYTHON`).
* `mcp/`: MCP server for Claude Desktop, Claude Code or any MCP client (search, research, notes). See `mcp/README.md`.

## Checks

| Command | What |
|---|---|
| `python tools/build_index.py --selftest` | Builds the index, then proves the players copy holds nothing GM-only (values, facts, article blocks, and the ids of GM-only records) |
| `npm run check` | svelte-check (types) |
| `npm run check:players` | With the app running: fetches every page, API record and research dossier that touches GM-only content as a player, and fails on any leak |
| `cd ../mcp && npm test` | With the app running (`LCARS_URL`): MCP tools, plus a note round trip when it may edit |

## Settings

`LIBRARY_DB` (index path), `LCARS_ROOT` (repo root, if not run from `app/`), `LCARS_VIEW=players`, `LCARS_CORS_ORIGINS`, `PORT`, `HOST` (`127.0.0.1` = this machine only, and editing allowed), `LCARS_EDIT_TOKEN`, `LCARS_WORKSPACE` (another folder for the GM workspace), `LCARS_PYTHON`.
