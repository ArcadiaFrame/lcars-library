# LCARS Library Computer — Project Outline

*Dec 1, 2026 (revised the same day). Seed document for a new project: Arcadia's private LCARS library computer, the universal host for her Star Trek projects. Everything below is [Proposed] unless marked [Decided].*

---

## 1. Vision [Decided]

**LCARS is an easy, adaptive, intuitive interface laid over a sophisticated wiki-database**, with excellent access, retrieval and read-out.

- **A modern Encarta, but better:** a reference you explore, not just search.
- **AI-accelerated:** AI helps import, structure, link, check and read out the knowledge, the way Mealie turns a pasted link into a clean structured record, but for Star Trek.
- **Connections are the point:** structuring how information links (people, ships, places, events, theories, sources) is a main benefit, not a side feature.
- **Universal host, built for modularity:** one core, with Arcadia's other Star Trek projects plugged in as **add-ons**.
- **Holds canon, apocrypha and Carrington together, and adjudicates them:** Memory Alpha for canon, Memory Beta for licensed apocrypha, and what is true **in the Carrington reality** [Decided].
- **Users:** Arcadia and her TTRPG group only [Decided]. Not public.

---

## 2. Principles

1. **Files are the source of truth.** Markdown articles and JSON/YAML records in a git repository. The database, search index, knowledge graph and AI all rebuild from them.
2. **Every fact carries five tags:** status (§4), source, continuity, in-universe date range, visibility (GM / players / specific characters).
3. **AI suggests; Arcadia decides.** AI drafts records, links, rulings and summaries. Nothing becomes Adopted without her ruling.
4. **Ideas are tested before they're adopted:** canon fit, Carrington's internal rules, real-physics anchors where they exist, costs and limits.
5. **Private and attributed.** Memory Alpha content under its license with attribution; book content stays inside the group.
6. **Planned in chat, built by Claude Code** [Decided, standing preference].

---

## 3. Sources and licensing

| Source | What it gives | License / handling |
|---|---|---|
| **Memory Alpha** | Canon (on-screen) | Creative Commons Attribution-NonCommercial 4.0: non-commercial use with attribution (site name + link). Store page URL and revision ID on every imported fact. |
| **Memory Beta** | Licensed apocrypha | **Check its copyright page before import**; apply attribution and non-commercial handling at minimum. |
| **STA 1e/2e books** | Stats, missions, rules | Private reference; page references; not published. |
| **Existing project docs** | Carrington continuity, theory, campaign | Arcadia's own; migrated in Phase 1. |
| **Carrington chapters** | On-page facts | Cited by chapter. |
| **Anything with a URL** | Ad hoc | Imported through the Mealie-style flow (§6.2), source recorded. |

**Bulk import:** MediaWiki API or dumps; polite rate limits; caching; revision IDs kept for later diffs.

---

## 4. Canon/apocrypha adjudication

### 4.1 Status values

| Status | Meaning |
|---|---|
| **Canon** | On screen (Memory Alpha) |
| **Apocrypha** | Licensed, off screen, not ruled on yet (Memory Beta) |
| **Adopted** | Apocrypha accepted into Carrington as-is |
| **Adapted** | Accepted with changes |
| **Not in Carrington** | Exists elsewhere, not in this reality |
| **Carrington** | Original to the fic or campaign |
| **Theory** | Arcadia's tested, adopted theory |
| **Proposed** | Suggested, not ruled on |
| **Open** | Undecided |

### 4.2 Continuity branches

Prime · Kelvin · **Omega-001 (Carrington / the Cretean timeline)** · Prime-02 · Mirror · others. A fact can be true in several.

### 4.3 The adjudication queue

Import → candidate facts with default status → conflict detection (canon vs. apocrypha vs. Carrington) → AI-suggested ruling with reasons → **Arcadia rules** (Adopt / Adapt / Not in Carrington / Leave) → ruling stored as its own record → re-checked when sources change.

---

## 5. Data model

**Entity types:** Person · Species · Organization · Family/lineage · Region · Star system · Planet · Station · Ship · Ship class · Event · Era · Timeline/branch · Episode/film · Novel/comic · STA mission brief · Carrington chapter · Campaign session · Technology · Phenomenon · Theory · Language · Assignment record · Award · Publication · Source · Ruling.

**Each record has:** a markdown article body (in-universe and real-world sections); structured fields validated by JSON Schema (STA stat blocks, stellar data, dates, ranks); facts with the five tags; typed, dated relations with the five tags.

**Schemas to write first:** Person · Species · Ship · Star system · Event · Mission brief · Theory · Publication · Award · Source · Ruling · **Add-on manifest** (§6.4).

---

## 6. Architecture: one core, many add-ons [Decided: modular]

### 6.1 The core

| Core service | What it does |
|---|---|
| **Record store** | The git repository of files, plus a database index rebuilt from it |
| **Knowledge graph** | Every relation as a typed, dated, tagged link; "how is X connected to Y" queries; path finding |
| **Search** | Full-text and semantic (meaning-based) search together; filters on all five tags |
| **Access control** | Accounts, roles (GM, player), visibility enforced everywhere, including AI answers |
| **LCARS shell** | The interface frame every module and add-on lives inside (§7) |
| **AI services** | Shared by all modules (§6.2–6.3) |
| **Add-on host** | Loads add-ons, gives them data and panels, enforces their permissions (§6.4) |

### 6.2 AI for getting knowledge in (the Mealie pattern)

- **Paste a link or a document → a structured candidate record.** Memory Alpha/Beta pages, book notes, chat transcripts, chapter drafts.
- **Field extraction:** infoboxes, dates, ranks, registries, relations.
- **Link suggestions:** "this mentions the USS *Crete*, Halloran and 2255: link them?"
- **Duplicate and conflict detection:** same entity under two names; facts that disagree.
- **Ruling suggestions** for the adjudication queue.
- **Everything lands as Proposed** until Arcadia accepts it.

### 6.3 AI for getting knowledge out (access, retrieval, read-out)

- **Ask the computer:** natural-language questions answered with citations, filtered by continuity and visibility. *"Computer, list Constitution-class ships in service in 2265, Omega-001."*
- **Read-out modes:** quick readout (a few lines), full article, GM brief, player-safe brief, in-character readout (as the ship's computer would say it).
- **Voice:** optional spoken read-out (Kokoro voices, already planned).
- **Connections on request:** "show me everything linking Gary Mitchell to the barrier," as a graph or a narrative.
- **Gap and contradiction reports:** what's thin, what disagrees, what's Open.
- **Runs on Lai** (homelab AI), with cloud models optional for heavy jobs.

### 6.4 Add-ons

Each add-on ships with a **manifest** declaring: the entity types or fields it adds, the LCARS panels it provides, the data it reads and writes, and the permissions it needs. Add-ons can be switched on and off without touching the core.

| Add-on (LCARS station) | Arcadia's existing project | What it adds |
|---|---|---|
| **Astrometrics** | **ASTRA** | Maps, stellar cartography, generators, transit routes |
| **Operations** | **STA GM Oracle** | Dice, trackers, rules engine, oracle tables |
| **Holodeck / AI GM** | AI GM on Lai | Narration, NPC voices, session logs → script episodes |
| **Captain's Log** | Polis Legacy / STA campaign | Sessions, character sheets, Captain's Log journaling |
| **Literature** | Carrington chapters, Scrivener pipeline | The fic, chapter facts, export to Scrivener/AO3 |
| **Linguistics / Universal Translator** | **UTP** + **Vulcan conlang** | Lexicons, grammars, language family trees, translation |
| **Recreation** | **3D chess variant** | Rules, board, games |
| **Imaging** | **Creative studio** | Character art, comic scenes, references |
| **Library, Compendium, Adjudication, Records, Chronometrics** | (core modules) | Articles; filtered lists; rulings; service records; timelines and branches |

---

## 7. LCARS interface [Decided]

- **Easy, adaptive, intuitive:** the interface adapts to the device (desktop, iPad, phone), to the role (GM sees more), and to the task (reading, filtering, adjudicating, running a session).
- **A custom LCARS design system:** elbow frames, color blocks, pill buttons, condensed type, numbered panels; era variants (TOS-era plain panels for 2250s scenes; TNG-era LCARS as default).
- **Free, openly licensed fonts**; no franchise logos.
- **Every add-on uses the same design system**, so the whole library feels like one ship's computer.
- **Accessibility:** keyboard navigation, contrast for long reading, optional sound.

---

## 8. Hosting and access

- **Homelab only,** over the LAN or Tailscale; never exposed to the web.
- **Accounts:** Arcadia (GM/admin), each group member (player).
- **Backups:** the git repository is the backup of record; everything else rebuilds.
- **Machines:** which homelab machine runs the web app, database and search, and which runs Lai's AI: **[Open]**.

---

## 9. Technology (proposed, for Claude Code to confirm in Phase 0)

- **Repository:** markdown + YAML/JSON; JSON Schema validation; git.
- **Import and processing:** Python (MediaWiki client, wikitext/infobox parsing, AI extraction).
- **Database and graph:** Postgres (with a graph layer or graph tables) or SQLite to start.
- **Search:** full-text (e.g., Meilisearch) plus vector embeddings for semantic search.
- **Web app:** a modern framework (e.g., SvelteKit), with an add-on loading system.
- **AI:** Lai via the existing Open WebUI setup or a small retrieval service; models swappable.

---

## 10. Build phases

| Phase | Goal | Done when |
|---|---|---|
| **0. Spec** | Schemas (incl. add-on manifest), tag rules, status values, LCARS design tokens, stack choice | Schemas validate sample records |
| **1. Migrate** | Existing project docs → records | Carrington facts exist as files |
| **2. Core + LCARS shell + Library** | Record store, index, search, the interface frame, article view | Arcadia can read and search in LCARS |
| **3. Ingestion + Adjudication** | Mealie-style import; Memory Alpha/Beta bulk import; conflict detection; ruling queue | First 100 rulings recorded |
| **4. Knowledge graph + Compendium** | Relations, connection queries, filtered lists and cards, STA stat blocks | "How is X connected to Y" works |
| **5. Records + Chronometrics** | Service records by date; branch timelines | The four leads' records render "as of" any date |
| **6. Computer** | AI retrieval and read-out modes, voice | Cited answers that respect visibility |
| **7. Add-on host + first add-ons** | Manifest loading; Astrometrics (ASTRA) and Operations (GM Oracle) | One star system appears in both |
| **8. More add-ons** | Linguistics, Literature, Captain's Log, Holodeck, Recreation, Imaging | Each on/off without breaking the core |
| **9. Group access** | Accounts, roles, GM Console | A player can't see GM-only facts, even through AI |

---

## 11. Roles

- **Arcadia:** author, adjudicator, GM; final say.
- **Chat Claude:** specs, schemas, migration plans, adjudication suggestions, prompts for Claude Code.
- **Claude Code:** the build.
- **ChatGPT:** where Arcadia already uses it (the GM Oracle); reads the same files.

---

## 12. Seed documents for the new project

From the Star Trek Fanfiction project:
- `carrington/reference/scholarship-and-reputation.md`, `klingon-war-record.md`, `rada-uhura-correspondence.md`, `investigations-divisions.md`
- `reference/cosmology-q-progenitors-multiverse.md`, `esper-studies-and-barrier.md`, `iconian-gateway-network.md`
- `carrington/arc-2265-barrier-esper.md`, `early-chapters-extension.md`, `roadmap-2254-2266.md`, `threads-and-contacts.md`, `crete-manifest.md`
- `reference/vulcan-telepathy-and-spock-hybridism.md`, `vulcanoid-species-bible.md`, `carrington/alan-abilities.md`
- `reference/sta-library-index.md`
- ASTRA (`astra/`), STA GM Oracle (`sta-oracle/`), STA template (`sta-template/`), Vulcan conlang (`vulcan-conlang/`)

---

## 13. Open decisions

- Memory Beta's license terms.
- Which homelab machines host what.
- Stack (Claude Code recommends in Phase 0).
- First import scope: all of Memory Alpha, or the 2150s–2270s first.
- Which add-on comes first after the core (ASTRA or the GM Oracle).
- Whether Kanka runs alongside temporarily (private only).
- LCARS era variants: one style or several.
