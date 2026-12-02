# 06 · Phase 6: Astrometrics (ASTRA) and Operations (STA GM Oracle)

Decided by Arcadia, Dec 2, 2026: ASTRA and the STA GM Oracle stay **their own repositories**, with their own history and releases. The library links to them and reads their data. Neither is copied into `lcars-library`.

| Repo | Home (Gitea, homelab only) |
|---|---|
| lcars-library | http://192.168.1.111:3001/Ty/lcars-library (main remote; GitHub kept as backup) |
| ASTRA | http://192.168.1.111:3001/Ty/astra |
| STA GM Oracle | http://192.168.1.111:3001/Ty/sta-oracle |

## What exists (inspected Dec 2)

| App | Version | Shape | Port |
|---|---|---|---|
| ASTRA | 0.16 RC3 | Python standard-library server + plain JS. 178,646 catalogue entities in `data/universe.sqlite` (FTS5), HYG v4.1 stars, generator v0.2, Command / Sciences / Ops stations. | 8765 |
| STA GM Oracle | 0.4.1 | Python standard-library server + plain JS PWA. 347 table definitions (book results empty until filled from Arcadia's own PDFs), handbook of our summaries with page refs, optional Ollama and Kokoro. | 8766 |

Both bind to 127.0.0.1 by default and need no accounts. The library must not change that.

## Repository notes

- ASTRA's release zip is 385 MB. `data/universe.sqlite` (200 MB) is over GitHub's 100 MB file limit, so it can't go to a GitHub backup of the ASTRA repo; Gitea has no such limit. It and the other derived files (`web/data/*.js`, `ASTRA_Campaign_Lab.html`, `bridge_points.json`, logs and screenshots) are rebuilt with ASTRA's own tools (`tools/build_universe.py`, `build.py`), so Git LFS or release assets keep the history small even on Gitea.
- The scanned commercial star charts (`data/2017.jpg`, `2259.jpg`, `2401.jpg`, `starcharts.jpg`, `toolkit.jpg`, `voyagerPanels.jpg`, `fan*.jpg`) are personal-use references. Keep them in a local folder outside git.
- Filled Oracle tables and fill reports stay in the Oracle's external data folder (`~/STA-Oracle-data`), never in any repo.
- `astra-generators.js` is the same file in ASTRA, the Oracle and `archive/st-fanfiction/astra/generator/`.

## How the library links to them

1. **Identity.** `star-system` records carry `data.astra_id`, the ASTRA entity id (e.g. `madena`, `hyg-159`). Planets, regions and phenomena get the same field once their schemas land on main. ASTRA owns geometry, stellar data and generated bodies; the library owns continuity, status and rulings.
2. **Import.** A `tools/import_astra.py` reads a local `universe.sqlite` (path given on the command line, opened read-only) and proposes records for named, documented entities only, the same review flow as the wiki imports. Generated `Survey NNNNN` and bare HYG rows are not imported; they stay in ASTRA and are linked only when a story needs them.
3. **Shell.** The LCARS Astrometrics and Operations sections link to (or frame) the running apps on their ports, and pass a selected `astra_id` or mission id in the URL.
4. **Design.** Both apps can load `design/tokens.css` so the three look like one computer.
5. **Missions.** `mission.` records and Oracle missions exchange JSON (Oracle exports, library import tool); dice and table results stay in the Oracle.
6. **Computer.** The Oracle's Ollama/Kokoro settings (DS9 and Lai on the LAN) are the starting point for Phase 7.

## Open questions

- Which further integrations Arcadia wants (Kanka, Foundry, others).
