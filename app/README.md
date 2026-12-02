# Library app (Phase 2)

SvelteKit app for the LCARS shell and Library. It only reads `build/library.sqlite`, built from the record files. See [docs/spec/08-library-app.md](../docs/spec/08-library-app.md).

Needs Node 22.13+ (Node 26 is fine; `node:sqlite` is built in, nothing native to compile) and Python 3.12 with `pip install -r requirements.txt`.

```sh
cd app
npm install
npm run index          # python ../tools/build_index.py  → ../build/library.sqlite
npm run dev            # http://localhost:5173
```

Run it for the group (homelab only):

```sh
npm run build
node build/index.js                              # PORT=3000 by default; HOST=127.0.0.1 to keep it on this machine
LCARS_VIEW=players PORT=3001 node build/index.js # players-only copy: no GM switch, GM-only content never sent
```

On Windows PowerShell: `$env:LCARS_VIEW='players'; $env:PORT='3001'; node build/index.js`.

After `git pull` or editing records: `python tools/validate.py`, then `npm run index`. The running app picks up the new index by itself.

| Script | What |
|---|---|
| `npm run check` | svelte-check (types) |
| `npm run check:players` | With the app running: fetches every page that has GM-only content as a player and fails on any leak |
| `python tools/build_index.py --selftest` | Builds, then proves the players copy in the database holds nothing GM-only |

Settings: `LIBRARY_DB` (path to the index), `LCARS_ROOT` (repo root, if not run from `app/`), `LCARS_VIEW=players`, `PORT`, `HOST`.
