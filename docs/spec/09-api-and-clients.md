# 09 · One API, three clients: browser, desktop app, Foundry

Status: **[Proposed]**, first pass built Dec 2, 2026. Arcadia asked (Dec 2) for the Library to run in the browser **and** as an Electron desktop app, with an API so people can use it "like a terminal or PADD": players standalone, and inside Foundry VTT. Docker hosting on the home network stays.

## The shape

```
                 records (git) ──build_index.py──▶ library.sqlite
                                                        │
                                       Library server (SvelteKit, Node)
                                       ├─ web pages  /, /library/...
                                       └─ JSON API   /api/v1/...   ◀── the contract
                                                        ▲
          ┌───────────────────────┬─────────────────────┼──────────────────────┐
       Browser                Desktop app (Electron)                     Foundry module (later)
   (iPad, laptop, phone)   local: runs the server itself            fetches /api/v1 from the LAN server,
                           remote: opens a LAN / Docker server      shows records as a PADD window
```

One server, one database, one set of visibility rules. Every client reads through the server, so **a player client can never receive GM-only data**: the server removes it before anything is sent (spec 08).

## API v1

Base path `/api/v1`, JSON, read-only (records change only through files and git). Versioned so a Foundry module written against v1 keeps working; additions are fine within v1, removals or renames mean v2.

| Endpoint | Returns |
|---|---|
| `GET /api/v1` | Server info: API version, which view you get, whether it is locked, index build time and commit, record counts, endpoint list |
| `GET /api/v1/vocab` | Statuses (with labels and meanings), continuities, eras, types, source kinds |
| `GET /api/v1/records` | Filtered, paged list. Same filters as the browse page: `q`, `type`, `status`, `continuity`, `source_kind`, `era`, `category` (repeat or comma-separate), `from`, `to`, `sort` (title, year, type), `page`, `page_size` (max 200). Includes facet counts |
| `GET /api/v1/records/{id}` | One record as the view may see it, its effective data for `lens` (continuity, default Carrington), article as markdown and HTML, facts with tags, relations both ways, backlinks, categories, eras, parents and children, pending imports, and a `titles` map for every id it mentions |
| `GET /api/v1/search?q=` | Quick title / alias lookup (for autocomplete, or a `/lcars Vulcan` chat command) |
| `GET /api/v1/resolve?title=` | Title or alias to record id(s), with the disambiguation page if there is one (for `[[Vulcan]]`-style links in Foundry journals) |
| `GET /api/v1/tree?kind=places\|organizations\|categories` | Nesting tree |

Errors: `{ "error": { "status": 404, "message": "..." } }`. A GM-only record asked for in the players view is a plain 404, the same as a missing one, so its existence doesn't leak.

### Who gets which view

| Server | View |
|---|---|
| Started with `LCARS_VIEW=players` (the Docker `library-players` service, or the desktop app's "players" option) | Always players. Nothing a client sends changes it |
| Normal server | GM by default. A client may ask for the players view with `?view=players` or the header `X-LCARS-View: players` (the web UI uses its cookie) |

Until accounts arrive (Phase 8), **give players the players server**, never the GM one. Phase 8 replaces this with per-user tokens (`Authorization: Bearer ...`, roles gm / player, per-character visibility); clients that already send `X-LCARS-View` keep working.

### Foundry and other origins (CORS)

Foundry runs in the browser at its own address (e.g. `http://192.168.1.20:30000`), so the server must allow it. `LCARS_CORS_ORIGINS` lists the allowed origins, comma-separated; the default allows none. Only `/api/` gets CORS headers, and only `GET`.

### The Foundry module (later, not built)

A small module (its own repo, like ASTRA and the Oracle) with: a setting for the Library URL (the players server); a PADD window (search, browse, record view with the LCARS styles); `[[...]]` enrichment in journals via `/resolve`; optional GM setting pointing at the GM server for the GM only. Arcadia's `kanka-testing` repo on Gitea may have reusable pieces [Open: worth a look before starting].

## Desktop app (Electron)

`desktop/`. Replaces the earlier idea of a PyInstaller `.exe`: same double-click start, plus the remote mode.

* **First start** asks: *This computer* (pick the lcars-library folder) or *Network server* (type the URL, e.g. `http://192.168.1.111:3000`). Remembered; changeable from the menu (Library › Change connection).
* **This computer:** builds the index with the computer's Python (`py -3` or `python`), then runs the Library server inside the app (Electron's own Node, no separate Node needed) on `127.0.0.1` only, and opens it. Rebuilds the index when records change. A players-only toggle restarts it with `LCARS_VIEW=players`.
* **Network server:** just opens that server (Docker on the homelab). Nothing runs locally.
* Window: full LCARS, no browser chrome; F11 full screen for a PADD-style tablet or second screen. Links to other sites open in the normal browser; the window never navigates away from the Library.
* Packaged for Windows with electron-builder (installer and portable `.exe`) by a GitHub Actions job on a Windows runner, run by hand or on a version tag, so nothing needs building on the Surface.

## Docker (home network)

`Dockerfile` + `docker-compose.yml` at the repo root. The repo is mounted read-only (records are never baked into the image), the index lives in a volume and is rebuilt on start and within a minute of a `git pull`. `library` = GM view on port 3000; `library-players` (profile `players`) = locked players view on 3001 with no records mounted at all. Homelab only: never forward these ports on the router.

## Open

* Whether the GM server should need a password before Phase 8 (a shared `LCARS_GM_TOKEN` would be a small step).
* Desktop app icon and name.
* Foundry module scope and which Foundry version she runs.
