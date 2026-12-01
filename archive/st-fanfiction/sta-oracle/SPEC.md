# STA GM Oracle: build specification

*For ChatGPT, from the owner (Arcadia). Nov 25, 2026. Build exactly this. Report against §9 (acceptance tests) with evidence.*

An LCARS-styled, browser-based Star Trek Adventures 2e toolkit for a GM and their table:
- 2d20 dice pools
- Momentum, Threat and Determination trackers
- the Captain's Log oracle
- every roll table from the owner's books
- mission launch
- an original character sheet that saves and exports

**It works like Foundry VTT:**
- **A server on the owner's homelab.** The owner is the GM, and each player opens the same web address from home and logs in.
- **Private, not public:** only invited accounts get in, over the owner's own connection (Cloudflare Tunnel to her domain).
- It also runs entirely on one computer for solo play.

---

## 1. Hard rules

1. **No book text in the code or the bundled data.** Book tables arrive as structure only (`oracle-tables.json`: die, ranges, page, labels, empty results). The owner fills them from her own books with `import_filled.py`. The app reads whatever is filled and shows `needsFill` with the page reference for anything empty. **Never invent text for an empty cell.**
2. **Rules are shown as summaries with page references** (from `RULES-ENGINE.md`), never as copied book text.
3. **Private like Foundry.** The filled table file is private, and nothing is visible without logging in, except the login page itself. See §3.1 and §7.
4. **Original look.** LCARS-inspired CSS geometry and colors only; no copied logos, fonts or screen graphics. Same approach as ASTRA.
5. **Every result is logged** with die, roll, table id and page.
6. **House rules (✎) are switches,** labeled as house rules.

---

## 2. Files supplied (the build kit)

| File | What it is |
|---|---|
| `oracle-tables.json` | 340 tables: 320 book tables across 10 books (structure only) plus 20 original tables (complete). Each has `display_title`, `edition` (2e / 1e / CL / original), `edition_note`, `errata`, `columns`, `note` |
| `fillin/*.md` | Blank fill-in sheets, one file per book |
| `import_filled.py` | Fills `oracle-tables.json` from completed sheets (all 11 book codes, multi-column rows, reference tables) |
| `RULES-ENGINE.md` | Every rule the app implements: modes, task algorithm, pools, oracle, CL mode, hybrid ✎, 1e handling, errata |
| `errata.json` | 33 errata entries (August 2026) in plain words, each tagged with what it applies to |
| `character-schema.json` | The character sheet's data shape and creation checks (Core p.132) |
| `scan2.py`, `build_oracle_tables.py`, `make_sheets.py` | How the dataset was built (for reference; don't change the table ids) |
| ASTRA generator v0.2 (`astra-generators.js`) | Already implements table rolling, mission launch and system generation against this same format. **Reuse it** |
| ASTRA launcher (`launch_astra.py`) | Reuse as `launch_oracle.py`, port **8766**, same host detection |

---

## 3. Architecture

- **Front end:** static single-page app (HTML/CSS/JS, ES modules, no build step required). Works offline from local files with browser storage.
- **Server:** `server.py`, Python 3.10+, standard library only (`http.server.ThreadingHTTPServer`), listening on `127.0.0.1:8766` by default. It:
  - serves the app, but only to logged-in users (§3.1)
  - stores campaigns in `data/campaigns/<id>.json` (atomic writes, with timestamped backups of the last 20 saves)
  - **pushes live updates with Server-Sent Events** (`GET /api/events/<campaign>`): pools, rolls, chat-style roll log, handouts. Every connected screen updates within a second, like Foundry. Clients reconnect automatically.
  - exposes a JSON API:
    - `GET/PUT /api/campaign/<id>` (GM)
    - `POST /api/roll` (anyone in the campaign; the server records it and broadcasts it)
    - `GET/PUT /api/character/<id>` (its owner and the GM)
    - `GET /api/tables`, `GET /api/errata`, `GET /api/health`

### 3.1 Accounts and roles (Foundry-style)
- **Roles:**
  - **GM:** everything.
  - **Player:** their own characters, the shared Momentum pool, their own rolls and the shared roll log. They never see Threat, GM notes or hidden rolls unless the GM reveals them.
  - **Observer:** read-only.
- **First run:** the server asks on the terminal for the GM account name and password. It won't serve anything until a GM account exists.
- **Inviting players:** the GM creates player accounts in a Players screen, or makes a one-time invite link (expires in 48 hours) where the player sets their own password.
- **Passwords:**
  - hashed with `hashlib.scrypt` and a per-user salt
  - stored in `data/users.json`, never in the campaign file
  - 5 failed logins in 10 minutes locks that name for 15 minutes
- **Sessions:** a random token in a cookie (`HttpOnly`, `Secure` when served over HTTPS, `SameSite=Strict`), 30-day expiry, revocable by the GM ("log everyone out").
- **Every API call checks the role server-side.** Hiding a button is not security.
- **Solo on one computer:** with `--solo`, the server binds to 127.0.0.1 only and skips the login.
- **Data loaded at runtime,** not compiled in: `oracle-tables.json`, `errata.json`, `rules.json` (built by you from `RULES-ENGINE.md` as summaries and page refs). Replacing a data file and reloading must be enough.
- **Campaign file:**
  - mode (2e / CL / hybrid), house-rule switches
  - pools: Momentum, Threat, Determination per character
  - scene and act counters, Mission Tracker
  - characters, roll log, oracle log, open threads, session notes

---

## 4. Screens (LCARS workstations)

### 4.1 Bridge (GM dashboard)
- **Momentum** pool 0–6 with spend buttons (table in RULES §2); **Threat** with a reason for each change; **Determination** per character (0–3).
- **End scene:** Momentum ebbs by 1. In hybrid mode it also rolls the universe's turn and shows the result. In CL and hybrid modes it marks the Mission Tracker delta (filled or X).
- **Mission Tracker:** three acts × N scenes (default 5), editable.
- **Recent rolls**, the oracle log and open threads.

### 4.2 Dice
- **2e task roller** (RULES §1):
  - inputs: character (auto-fills attribute and department), focus, Difficulty, complication range, extra dice bought (auto-charges Momentum or Threat), assistants, ship assist
  - shows each die with success, critical and complication marks, then the result and Momentum generated, with one-click "add to pool"
- **Determination:** Moment of Inspiration (reroll chosen dice) and Perfect Opportunity (set one die to 1), enabled only when a value is selected as the justification.
- **CL roller** (RULES §6), using CL conditions instead of pools.
- **1e reference panel:** challenge dice (d6) for converting 1e material only (RULES §9).
- **Free roll:** any XdY.

### 4.3 Oracle
- Question box, odds selector (CL p.254 thresholds), d20 roll, margin reading ✎.
- Every answer goes to the oracle log. In hybrid mode, the same question can't be asked again until a Determination spend or a "situation changed" note.

### 4.4 Tables
- **Browse** by book, section and edition; search by title. Show display title, page, die, ranges and badges: ⚑ errata, "1e", "needs fill", "original".
- **Roll** any table: result, or `needsFill` with page; multi-column tables roll once per column. Chains: when a result names another table, offer it.
- **Favorites and recent.**
- **Launch mission** wizard: the CL seven steps (RULES §6), each roll shown with its page, ending in a draft opening log the GM can edit.
- **Generators from ASTRA v0.2:** star system, sector, anomaly, contact, exotic object, hazard lookup.

### 4.5 Characters
- **The original LCARS sheet** built on `character-schema.json`:
  - attributes, departments, focuses, values (with challenge and rewrite), talents, traits, Stress (computed), Protection, Determination, injuries, reputation (Acclaim and Reprimand), equipment, attacks, milestones, notes, portrait
- **Creation checks** from the schema, shown as warnings, never blocking. Include the Untapped Potential and cadet variants.
- **Import and export:** JSON (the schema shape), and a **printable PDF of the app's own sheet layout** (print stylesheet, or a small bundled PDF writer).
- **Optional "Fill my official sheet":**
  - the owner uploads her own form-fillable PDF; the app lists its fields and lets her map them to schema fields once (mapping saved per PDF)
  - the app fills a copy in the browser with **pdf-lib, bundled locally** (no CDN)
  - the official PDF is never bundled or uploaded anywhere
- **"After the session":** one button that exports every character (JSON and PDF) plus the campaign file as a dated zip.

### 4.6 Player screen (what a player sees after logging in)
- Their own character sheet (editable, unless the GM locks it), the shared Momentum pool, the shared roll log, and any handouts or oracle results the GM reveals.
- **Threat is hidden** unless the GM turns it on.
- **Live** through the event stream (§3), like Foundry's chat log.
- **Players roll their own 2e tasks:**
  - from their sheet, with their own Determination
  - Momentum generated goes to the shared pool
  - buying dice with Threat adds to the GM's Threat
- The GM can make a roll **hidden** (GM-only) or **public**.

### 4.7 Getting started (help page)
A short page inside the app for players:
1. how to accept an invite and log in
2. how to make a character with the sheet, or import a JSON
3. how to roll
4. **how to download their sheet after each session** (JSON for re-import, PDF to keep)
5. where the GM keeps the campaign backups

### 4.8 Rules
- `rules.json` summaries with page references and ⚑ / ⚠ / ✎ flags, searchable.
- Each rule links to the screens that use it.

---

## 5. Data rules

- **Table ids never change.** ASTRA uses some of them.
- `display_title` is for the screen; `title` is what the fill-in sheets and importer match.
- **Reference tables** (`die: "ref"`) are looked up by row label, never rolled.
- **Errata:** when an `errata.json` entry's `applies_to` names a table id or a screen topic (e.g. `momentum`, `character-sheet`), show ⚑ there with the summary.
- **1e tables:** show the `edition_note`, and a link to the owner's conversion document for that book if she sets a path in Settings.

---

## 6. Look and feel

- LCARS-inspired: black background, rounded elbows, the color bands used in ASTRA, large touch targets (works on a tablet at the table).
- Keyboard shortcuts: R roll, O oracle, M add Momentum, T add Threat, E end scene.
- Light motion only; respect "reduce motion."
- Screen-reader labels on every control; dice results announced.

---

## 7. Running and hosting

**Local:** `python3 launch_oracle.py`, or double-click the start files (ASTRA launcher pattern) → opens `http://127.0.0.1:8766/`.

**Homelab (Docker):**

```yaml
services:
  sta-oracle:
    image: python:3.12-slim
    working_dir: /app
    command: python server.py --host 0.0.0.0 --port 8766
    volumes:
      - ./sta-oracle:/app          # app + oracle-tables.json (filled) + data/
    restart: unless-stopped
    # no ports: published to the LAN only through the reverse proxy
```

**Remote play, Foundry-style, over the owner's own connection:**
1. **Cloudflare Tunnel** → Nginx Proxy Manager → the container. This is the route her other services use, at a hostname like `oracle.<her domain>`, with HTTPS from Cloudflare.
2. **The app's own login** (§3.1) is always on. It's the Foundry-style door.
3. **Recommended outer lock: a Cloudflare Access application** on that hostname. It uses an email one-time PIN and an allow-list of the owner's and her players' emails, so strangers never even reach the login page. Her Cloudflare account has no Access applications yet; the README must walk her through adding this one.
4. **Server-Sent Events through the tunnel:** send `Cache-Control: no-cache` and `X-Accel-Buffering: no`, and a keep-alive comment every 20 seconds so proxies don't buffer or drop the stream.

**Also:**
- `X-Robots-Tag: noindex` and a `robots.txt` disallowing everything.
- The server refuses to bind to anything but 127.0.0.1 unless a GM account exists. In `--solo` mode it binds to 127.0.0.1 only.
- **LAN-only play** (everyone in the same house) uses the same setup without the tunnel route.

---

## 8. Build order

1. Server, accounts and login, data loading, campaign save/load, the event stream.
2. 2e task roller + Momentum/Threat/Determination + End scene, live on GM and player screens. **First demo.**
3. Oracle + tables browser + roll log.
4. CL mode, hybrid switches, Mission Tracker, Launch mission wizard.
5. Character sheet, checks, JSON/PDF export, "after the session" zip.
6. Player screen, invites and the help page.
7. Optional official-PDF filling; ASTRA generators; Docker and access notes.

Deliver each step as a working package, with the tests for that step passing.

---

## 9. Acceptance tests

| # | Test | Pass |
|---|---|---|
| 1 | Target 12, department 3, focus, Difficulty 2, dice [3, 11] | 3 successes (critical + success), success, 1 Momentum generated |
| 2 | Same, no focus, dice [1, 13] | 2 successes (natural 1 is critical), success, 0 Momentum |
| 3 | Complication range 3, dice [18, 5] | 1 complication (18), 1 success |
| 4 | Buying 3 extra dice | costs 1 + 2 + 3 = 6; refused if the pool holds less, unless paid in Threat |
| 5 | Momentum pool | cannot exceed 6; End scene removes 1; never below 0 |
| 6 | Determination | starts at 1 for a new mission; cap 3; spend buttons disabled without a value selected |
| 7 | Buy off a complication | adds 2 Threat and clears the complication |
| 8 | CL mode | 2d20 vs target: one die under = success; both = success + Momentum; any 20 = Threat; holding a second Momentum or Threat is refused |
| 9 | Oracle | Probable succeeds on 1–15 and fails on 16 (the p.187 example's 1–18 is not used) |
| 10 | Tables | every one of the 340 ids loads; an empty cell returns `needsFill` with page; a filled test copy (importer) returns its text; reference tables look up by label |
| 11 | Errata | ⚑ appears on Tech p.114, p.62 and p.63, and on the character sheet's Protection field |
| 12 | Character checks | a 56/16 character with 4 values, 4 talents and 6 focuses shows no warnings; two attributes at 12 warns; Stress max equals Fitness, and Control for a Vulcan |
| 13 | Export | JSON round-trips exactly; PDF prints the app's own sheet; "after the session" zip contains every character and the campaign |
| 14 | Persistence | close and reopen the browser: the campaign is intact (local storage); with the server, a second device sees the same state |
| 15 | Live sync | a Momentum change on the GM screen appears on a player's screen within 1 second; a player's roll appears in the GM's log within 1 second; both survive a dropped connection (auto-reconnect) |
| 16 | Roles | a player's API call for Threat, GM notes, another player's sheet or a hidden roll returns 403; an observer can't write anything |
| 17 | Login | wrong password ×5 locks the name for 15 minutes; passwords are scrypt hashes in `users.json`; an invite link works once and expires after 48 hours; "log everyone out" ends all sessions |
| 18 | Privacy | without a GM account the server won't bind beyond 127.0.0.1; every page except login needs a session; no request leaves the machine (no CDNs, fonts or analytics) |
| 19 | Through the tunnel | the event stream stays open for 10 minutes behind Cloudflare Tunnel and NPM (keep-alives arrive) |
| 20 | No invented text | with an unfilled `oracle-tables.json`, no screen shows any book result text |

---

## 10. Owner actions

- Fill the sheets in `fillin/` from her books (start with Captain's Log and the Exploration Guide), then run `python3 import_filled.py oracle-tables.json fillin/`.
- Keep the filled `oracle-tables.json` on her machines only.
- Create the GM account on first run, then invite players from the Players screen.
- Add the hostname to the Cloudflare Tunnel and a Cloudflare Access application with the players' emails before sending them the address.
- Test on her machines: ArcadiaFrame (Kubuntu, RTX 3080), the M1 Max Macs, and a tablet for the player view.
