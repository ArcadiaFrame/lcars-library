# 07 · Importing Memory Alpha and Memory Beta

Status: **[Proposed]**. Tool: `tools/import_wiki.py` (with `tools/wiki/`). First sample batch run 2026-12-01.

## Licences (checked 2026-12-01)

Recorded in `data/vocab/wiki-licences.yaml` and copied onto every wiki source record.

| Wiki | What it says | What we do |
|---|---|---|
| **Memory Alpha** | *Memory Alpha:Copyrights* (revision 3497067): CC BY-NC 4.0, "intended for personal and non-profit use only". The API's rights info agrees. Images are fair use and not covered. | Attribution (site, page, link, revision) on every imported fact; non-commercial; private to the group; no images. |
| **Memory Beta** | The wiki's configured licence (API rights info) is **CC BY-SA** (Fandom's default). Its own *Memory Beta:Copyrights* page (revision 226295, which flags itself "may be outdated or incorrect") asks for **non-commercial** use, attribution and stating the licence, and says the site is for "personal and non-profit use only". | We apply both: attribution + share-alike + non-commercial, private to the group; no images. [Guess] the BY-SA version is 3.0; Fandom's licensing page couldn't be fetched to confirm. |

Both are compatible with a private, non-commercial group library. Share-alike matters only if we ever *distribute* derived text, which we don't (the repo stays private).

## What one import writes

For a page and its current revision:

| File | What |
|---|---|
| `data/wiki/<site>/<slug>.wiki` | The page's wikitext, verbatim, with an attribution and licence header (an HTML comment). Re-import to refresh; never edit. |
| `data/records/source/source.<site>-<slug>.yaml` | The page as a source: URL, **revision id**, page id, timestamp, categories, redirects (→ aliases), parsed infobox, section headings, licence. Existing source records are updated in place. |
| `data/records/wiki-import/import.<site>-<slug>.yaml` | **Candidate facts**: infobox fields mapped onto our fields (`field` + `value`) or kept as plain claims, candidate relations, proposed categories and aliases, **conflicts** with the target record and its facts, the page's outgoing links (resolved to records, or not yet), and an era span. `state: pending`. |

Defaults (spec 02 step 1): Memory Alpha → `canon`, continuity `prime`; Memory Beta → `apocrypha`, continuity `apocrypha-general`. Titles with "(Kelvin…)" / "(alternate reality)" → `kelvin`, "(mirror…)" → `mirror`. Visibility `players` [Guess: canon is public knowledge]. Candidate facts carry no tags of their own: they inherit the import record's, per the "only what differs" rule.

**Records are never edited by the importer.** Merging candidates into a record (and writing an Omega-001 fact with a ruling where Carrington differs) is the reviewed Phase 3 step, so a canon fact is never overwritten.

## Matching pages to records

In order: `data/vocab/wiki-titles.yaml` (hand map, for records whose title isn't the wiki's, e.g. "Battle of the Binary Stars (May 2256)"); the wiki page a record already cites; the record's title; its aliases. Pages with no match get a `proposed_type` and `proposed_id` from their infobox.

## Politeness

API only (Fandom refuses scripted HTML fetches). One request at a time, ≥1.5 s apart, `maxlag=5`, backoff on 429/5xx and `Retry-After`, up to 50 titles per request, generic user agent with no personal details. Responses are cached in `.cache/wiki/` (git-ignored) per day. The 18-page sample took **2 requests**.

## Scope

* **Default:** records already in the library that are canon/apocrypha or cite a wiki page (58 records × 2 wikis; `python tools/import_wiki.py plan`).
* **Expand:** `expand --limit N` follows the most-linked unresolved links from earlier imports, keeps only entity pages (with a known infobox) whose era overlaps the scoped eras in `eras.yaml` (2150–2279).
* **Not supported:** a full-wiki import. Ask Arcadia first.

## First sample batch (2026-12-01)

Nine records, both wikis. Columns: candidate facts, relations, conflicts, outgoing links that already resolve to records, era span [Guess heuristic].

| Wiki | Page | Revision | Target | Facts | Rel. | Conflicts | Links → records | Era |
|---|---|---|---|---|---|---|---|---|
| MA | Battle of the Binary Stars | 3473189 | `event.battle-of-the-binary-stars` | 0 | 0 | 0 | 4 | 2245–2256 |
| MA | Christopher Pike | 3518539 | `person.christopher-pike` | 10 | 0 | 0 | 13 | 2223–2267 |
| MA | Constitution class | 3522979 | `class.constitution` | 1 | 0 | 0 | 8 | 2254–2401 |
| MA | Gary Mitchell | 3515058 | `person.gary-mitchell` | 9 | 0 | 0 | 9 | 2263–2381 |
| MA | James T. Kirk | 3528451 | `person.james-t-kirk` | 12 | 0 | 1 | 28 | 2233–2381 |
| MA | Section 31 | 3493449 | `org.section-31` | 4 | 2 | 0 | 12 | 2151–2382 |
| MA | Spock | 3525075 | `person.spock` | 12 | 2 | 0 | 21 | 2230–2381 |
| MA | USS Enterprise (NCC-1701) | 3525590 | `ship.enterprise-ncc-1701` | 4 | 0 | 0 | 21 | 2246–2383 |
| MA | Vulcan | 3517429 | `species.vulcan` | 3 | 0 | 1 | 12 | 2063–2370 |
| MB | Battle of the Binary Stars | 941408 | `event.battle-of-the-binary-stars` | 0 | 0 | 0 | 4 | 2196–2410 |
| MB | Christopher Pike | 982974 | `person.christopher-pike` | 13 | 1 | 0 | 10 | 2219–2373 |
| MB | Constitution class | 983675 | `class.constitution` | 1 | 0 | 0 | 5 | 2155–2293 |
| MB | Gary Mitchell | 982976 | `person.gary-mitchell` | 11 | 1 | 0 | 10 | 2234–2268 |
| MB | James T. Kirk | 980861 | `person.james-t-kirk` | 14 | 0 | 1 | 15 | 2233–2373 |
| MB | Section 31 | 981034 | `org.section-31` | 3 | 1 | 0 | 14 | 2150–2376 |
| MB | Spock | 976569 | `person.spock` | 15 | 2 | 1 | 19 | 2230–2377 |
| MB | USS Enterprise (NCC-1701) | 982293 | `ship.enterprise-ncc-1701` | 4 | 0 | 0 | 17 | 2242–2284 |
| MB | Vulcan | 964781 | `species.vulcan` | 2 | 0 | 1 | 1 | ?–? |

Conflicts found (step 2 of the queue):

* **Kirk's birth year:** both wikis say 2233; Carrington's `person.james-t-kirk#born-carrington` says 2232. Already settled by Arcadia's ruling, so the import marks it "nothing to decide": the queue working as intended.
* **Vulcan classification:** ours "Humanoid (Vulcanoid)", MA "Humanoid", MB "Mammalian humanoid" (wording only).
* **Spock's affiliations:** Memory Beta adds Starfleet Intelligence.

## Wider import (2026-12-01, Arcadia: "go wider")

* **Full default scope:** all 58 records from both wikis. Fourteen titles needed a hand match in `wiki-titles.yaml` (for example Connor = "Danby Connor", Kyle, DeSalle, the Farragut NCC-1647 and Garrovick, whose Memory Beta page is a disambiguation). Records with no page on a wiki are mapped to `null`.
* **One expand round:** `expand --limit 60` added 99 linked entity pages from the 2150s–2270s (UFP, Earth, Klingons, Romulans, Scotty, Archer, Sarek, Una, La'An, Talos IV, Delta Vega and others) as **new-record proposals**. No records were created.
* **Totals:** 210 imports (110 MA, 100 MB). 111 match existing records and 99 are proposals (45 people, 22 planets, 17 species, 5 ships, 5 organisations, 3 phenomena, 2 regions). 1,006 candidate facts and 48 candidate relations in all. About 5 MB of wikitext. 9 API requests.
* **Conflicts:** Kirk's birth year (already ruled, nothing to decide); Spock's affiliations (MB adds Starfleet Intelligence); McCoy's occupation and Vulcan's classification (wording only); Sol system aka "Terran system"; Human homeworld (MA links the Sol system; ours says Earth, a mapping artifact).
* **Second expand round** (Arcadia: "one more step out"): `expand --limit 75` checked the 225 most-linked pages not yet imported and kept the 56 that are entity pages in the 2150s–2270s (Robert April, T'Pol, Tucker, Saru, Tilly, Pelia, Surak, Soval, Khan, Matthew Decker, the Shenzhou, Discovery, the NX-01 and Lexington, Andoria, Ceti Alpha V, Rura Penthe, Alpha Centauri, the Romulan Star Empire, the Vulcan High Command and others). The import now holds **263 pages** (140 MA, 123 MB): 111 match records and 152 are proposals (67 people, 32 planets, 27 species, 10 ships, 8 organisations, 4 regions, 3 phenomena, 1 system). That is 1,254 candidate facts in about 6.5 MB of text, from 2 more requests. [Guess] The era heuristic lets in a few later-era pages through time-travel episodes (Bashir, the Borg Queen, the humpback whale); reject those at review.
* Hatnote templates called "Disambiguation" no longer mark pages as disambiguation pages; only the API page property does.

## Creating records from proposals (2026-12-01, Arcadia: "yes go ahead")

`tools/create_from_imports.py` turns pending, unmatched imports into records. It never touches an existing record.

1. **Pair the wikis.** Memory Alpha and Memory Beta pages for the same thing are paired by title or redirect (e.g. MB "Number One" → MA "Una Chin-Riley"). Before creating, every MB-only proposal was looked up on MA and every MA-only one on MB, so each record gets both sides where they exist.
2. **Type and id.** Type comes from the MA infobox (else MB), and the id from the proposed id. `data/vocab/wiki-create-ids.yaml` overrides it where our records already used another id (Ni'Var → `planet.vulcan`, titled "Vulcan" for the era; Galactic barrier → `region.galactic-barrier`).
3. **Status.** With an MA page: `canon`, continuity `prime, omega-001`. **[Decided, Arcadia, Dec 1]** Canon holds in Carrington by default, unless a ruling or a Carrington theory gives a deeper or different account, which then wins. MB only: `apocrypha`, `apocrypha-general`.
4. **Content.** `data` comes from the main page's candidate facts. Its other claims become `facts`. Memory Beta's claims become `facts` tagged `apocrypha` with their own source, so canon and apocrypha sit side by side. The importer then counts a candidate that matches one of these facts as already recorded, not as a conflict. Candidate relations are copied. Schema-required fields the wiki doesn't give are filled and noted as [Guess] in `notes` (an organisation's `kind`, a star system's placeholder star).
5. **Close the loop.** Each import becomes `state: merged` with its `target`. Re-imports keep that state, and if the wiki page changed they set `partly-merged` with a note to check it.
6. **`--refresh`.** After re-running the importer, re-sync created records with their imports. Links between new records (e.g. to the United Federation of Planets) only resolve once they all exist.

**Result:** the 152 proposal pages (82 MA, 70 MB) became 118 records. 31 things had a page on both wikis, so their two pages became one record each, and 3 pages were left out. That gives 48 people, 21 species, 8 organisations, 7 ships, 26 planets, 5 regions, 2 phenomena and 1 star system. 108 are canon and 10 are Memory Beta-only apocrypha (Vanguard-era characters such as T'Prynn and Rollin Bannock, and a few places), from 152 proposal pages plus the backfill. Three proposals were left out as later-era pages that came in through time travel: Julian Bashir, the Borg Queen and the humpback whale. New schemas `planet`, `region` and `phenomenon` were added so places have a home (spec 06 §8). All 210 imports behind the new records are merged; the 114 pending ones are the original records' own pages, waiting for a hand merge.

**Conflicts left for review (13):** Spock (MB adds Starfleet Intelligence), Soval (MB adds the Coalition of Planets), and the McCoy and Vulcan wording differences. Several records don't yet list the UFP among their affiliations. Also V'Ger's classification and Sol's alias "Terran system".

## Known limits [Guess]

* Infobox mapping covers person, species, ship, ship class, organization, star system and planet. Events have no infobox mapping yet (their pages import with links only).
* Era spans are heuristic (infobox years, year categories, and the middle 80% of year links), so pages about long-lived things span centuries.
* Unresolved links include generic concepts ("Captain", "Feet"); `expand` skips pages without an entity infobox.
* Stub ids already used in records (e.g. `planet.earth`) aren't yet matched to wiki pages; they will be once those types get schemas.

## Commands

```sh
pip install -r requirements.txt
python tools/import_wiki.py plan
python tools/import_wiki.py run --only person.gary-mitchell,species.vulcan
python tools/import_wiki.py run --site memory-beta --limit 10
python tools/import_wiki.py run --pages "Garth of Izar|Robert April" --site memory-alpha
python tools/import_wiki.py expand --limit 20
python tools/validate.py --selftest && python tools/build_links.py && python tools/build_catalog.py
```
