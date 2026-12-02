# 11 · The Starfleet Command STA stack and the Computer (Phase 7, "Lai")

Status: **[Proposed]**, a plan for Arcadia to review. Nothing here is built. Survey done Dec 2, 2026 (read-only) across her Gitea at `192.168.1.111:3001` and the homelab docs. Builds on [04-stack-recommendation.md](04-stack-recommendation.md) and on specs 08–10 (Library app, API v1 and clients, GM workspace and MCP), which live on the API branch (`claude/project-thread-018337`, GitHub PR 3) and aren't merged here yet. This file is numbered 11 so it doesn't collide with them.

Arcadia's ask (Dec 2): join the Library (the hub), ASTRA, the STA GM Oracle and the UTP into one **Starfleet Command STA** Docker stack, and add a ship's computer she can talk to. It wakes on a keyword or phrase, hears with faster-whisper (a large model on the homelab), answers in a Kokoro voice with LCARS chirps, runs queries and research, and uses the database to come up with in-universe information and theories. Research order: **the database and system first, then the language model, then (maybe) online sources, and a review before answering.** It should be able to give detailed information and analytics on a query, a theoretical and analytical answer within the setting's framework, and generated wiki pages, full outlines and theories. It's for the game: use at the table, entertainment and immersion.

---

## 1 · What's on the Gitea, and what each brings

Thirteen repos (out of about 130, most of them homelab infrastructure) matter here. "Reuse" means code or ideas the stack takes; nothing is copied between repos (the Dec 1 decision: linked, never copied in).

### The four that join the stack

| Repo | What it is | What it brings to the stack | Joins as |
|---|---|---|---|
| **lcars-library** (`Ty/lcars-library`, here) | The hub. Records with the five tags, SvelteKit app, API v1 (`/api/v1/records`, `search`, `resolve`, `research`, `workspace`), GM workspace, MCP server, Electron app (spec 08–10) | The single source of setting truth, the visibility rules (GM vs players, enforced on the server), the **research dossier** (database-only, the first step of the research order), and write-back as Theory/Proposed notes | `library` (GM) + `library-players` (locked players view) |
| **ASTRA 0.16 RC3** (`Ty/astra`) | Galaxy atlas and LCARS bridge stations: Command, Sciences (the players' station), Ops. 10,000 systems + HYG catalogue, encyclopedia, helm/course plotting, sensor contacts, cloaking, custom political layers, era year. Stdlib Python, `universe.sqlite` | Astrometrics for the Computer ("Computer, plot a course to Vulcan at warp 6", "what's in the Sol system?"): `/bridge/api/search`, `entity`, `article`, `map`, `state`. Already has GM/player roles and a "reveal to crew" step. Has a Web Audio chirp (`beep()` in `web/bridge/common.js`) and a sound toggle | `astra` |
| **STA GM Oracle v0.4.1** (`Ty/sta-oracle`) | Solo/hybrid GM assistant: oracle tables (347 ids), rules handbook seed, mission generator, Captain's Log, character sheets. Port 8766. Has compose files already | **The closest thing to a Computer core that already exists** (`computer.py`): Ollama client with streaming, *preview before send* (nothing goes to the model until the GM confirms), a LAN-only URL guard that refuses non-local addresses, and a **citation verifier** that withholds any answer citing an id it wasn't given or writing page numbers. Also Kokoro voice settings (`voiceUrl :8880`, narrator + up to six NPC voices, `playWhere: off / gm / all`). The Computer should lift these patterns | `oracle` |
| **UTP** (`Ty/UTP`, home on GitHub `ArcadiaFrame/UTP`, Gitea is a pull mirror) | Universal Translation Program: conlang engine. Vulcan (3,800 entries) and Romulan, Andorian in progress. Server mode with accounts and roles, Docker compose with a **Kokoro service already wired** (phoneme-level speech via `/dev/generate_from_phonemes`), private source library with tiers (own decisions, canon, licensed, fan, real-world), SearXNG web search, Electron app | The universal translator: the Computer can translate or speak a phrase in Vulcan with correct pronunciation. Its source tiers line up with our statuses. Its SearXNG flow is a model for our online step | `utp` |

### Pieces that feed the Computer

| Repo / service | What it is | Use |
|---|---|---|
| **storm-report** (`Ty/storm-report`) | Stanford STORM / Co-STORM, unmodified upstream fork (`knowledge_storm`). Writes Wikipedia-style articles with citations: perspective-guided questions, simulated expert conversations, outline, article, polish. Has `OllamaClient`, `SearXNG`, `VectorRM` and a ready `run_storm_wiki_ollama_with_searxng.py` | The **research engine** behind "full outlines, wiki pages and theories". We add one retriever (`LcarsRM`, see §4.3) so it searches the Library first. Co-STORM fits the interactive "research this with me" mode |
| **lai** (homelab node `192.168.1.143`, docs in `Boxie/homelab-docs`) | The lab's always-on AI box, a Mac M1 Max, no Docker. Ollama `:11434` (`gpt-oss:20b` main, `qwen3.6:27b` and `qwen3-vl:8b` on demand, `qwen3-embedding:4b`, `nomic-embed-text`), Whisper large-v3-turbo with VAD `:8000` (OpenAI route), **Kokoro `:8880`** (OpenAI route, voices `af_heart`, `am_michael`, `bf_emma`, `bm_george`…), Wyoming bridge `:10300` (Home Assistant voice), images `:8189` | **The Computer's brain, ears and voice already exist and share its name.** Measured on lai: TTS 2.2 s, STT 1.2 s, short LLM answers about 1.5 s |
| **DefiantNix** (`192.168.1.240`; `Boxie/ollama-config`, `Boxie/defiant-speaches`, `defiant-qdrant`, `defiant-firecrawl`) | GPU workstation (RTX 3090; the 3070 is reserved for OBS). 38 Ollama models; **speaches** = faster-whisper `large-v3-turbo` on the 3090 at about 49× realtime; Qdrant `:6333`; Firecrawl | **Fallback** brain and ears, and the place for the "big" faster-whisper model if lai's turbo model mishears Trek names. Off when DefiantNix is booted into Windows: the stack must not depend on it |
| **SearXNG** (node2 `192.168.1.233:4000`) | The lab's private meta-search | The optional online step (STORM's `SearXNG` retriever, UTP already uses it) |
| **kanka-testing** (`Ty/kanka-testing`) | Upstream Kanka (PHP, Laravel, MySQL), copy for testing a fork | **Ideas only**, not a service: spec 10 already took "Kanka mode" into the Library. Worth mining for the Foundry module (entity mentions, permissions per entity). Running it would be a second database that drifts (spec 04) |
| **sta-bridge** + **sta-lcars** + **foundry** (`Boxie/…`) | Foundry VTT v14 on **Forge** (`192.168.1.74:30000`), STA system 2.8.2. sta-bridge: transporter effects with **synthesized sounds** (`scripts/transporter/audio.mjs`), OBS stinger; sta-lcars: era-adaptive LCARS theme, 12 eras | Foundry is a client of the stack (spec 09). sta-bridge's rule "every effect and sound is our own" is the model for the Computer's chirps (§5.4); its socketlib pattern is how a Foundry PADD would play Computer audio for the table |
| **lcars-dashboard**, **lcars-ha-panel** (`Boxie/…`) | Homelab LCARS dashboard (React/Vite, nginx proxy) and the HA wall panel (doc1 `:3081`) | Styling reference; the launcher page (§3.4) can borrow the dashboard's nginx-proxy pattern |
| **sixplane** (`Boxie/sixplane`) | Six-Plane tri-dimensional chess, own rules and engine, on Forge `:8810` | Optional "rec room" link on the launcher. Not part of the core |
| **ENGRAM** (`Boxie/engram`) | n8n + Qdrant memory pipeline | Not needed: the Library's SQLite FTS plus Ollama embeddings covers retrieval at our size. Keep in mind if the Computer later needs long-term conversation memory |

Not relevant: `Ty/Magnus-Carta` (empty), `quill-office`, `jellyfin-Ai-adapted`, `server-NextAi`, `carrington-studio` (book text; the Library cites it through `source.doc-*`, never serves it).

### Things the survey turned up that the plan has to handle

1. **Port clash: ASTRA and UTP both default to 8765.** In the stack each gets its own port (§3.2).
2. **Port clash on doc1:** the Library's compose uses 3000 (GM) and 3001 (players). doc1 already uses 3000–3003, and **Gitea itself is on doc1:3001**. Another reason to put the stack on Forge (§3.1), and to give it its own port block.
3. **ASTRA and the Oracle only listen on `127.0.0.1`**, and ASTRA refuses any `Host` header that isn't `127.0.0.1` or `localhost`. In a container behind a proxy they need a small "stack mode" switch (bind address and allowed hosts from env). That's a change in their own repos, done there, when Arcadia says so.
4. **UTP's home is public GitHub** ("a public fan homage"). Nothing private from the Library may reach the UTP repo or its server's saved state. The Computer calls UTP for translation only and sends it the phrase, not Library content.
5. **lai is the primary and is AI-only, with no Docker.** The stack calls it over the LAN; it doesn't run models itself.
6. lai's Ollama has `OLLAMA_CONTEXT_LENGTH=16384`. Every caller must ask for `num_ctx` 16384 or the model reloads on each call (learned the hard way with Home Assistant). Research prompts must be budgeted to fit.
7. The Oracle's `computer.py` refuses non-LAN model URLs. Keep that rule for the whole stack: **no cloud models.** Online *search* is a separate, opt-in step.

---

## 2 · The shape

```
                         ┌───────────── Forge (192.168.1.74), docker compose "starfleet" ─────────────┐
 Clients                 │                                                                           │
 ───────                 │   gateway (Caddy) :8700 ── hostnames *.sfc.lan ──┐                         │
 Browser / iPad PADD ────┼──▶ launcher (LCARS home)                         │                         │
 Electron (GM / player)  │   library      :8701  GM view     ◀── records (git, read-only) ──┐         │
 Foundry PADD module     │   library-pl   :8702  players view (locked, no records mounted) ◀┤ index   │
 Table speaker + mic     │   astra        :8703                                              │         │
                         │   oracle       :8704  (GM only)                                   │         │
                         │   utp          :8705                                              │         │
                         │   computer     :8706  ── text + voice API, tool router ───────────┘         │
                         │   research     (internal) STORM worker                                     │
                         └──────────────┬───────────────────────────┬────────────────────────────────┘
                                        │ LAN                        │ LAN, opt-in
                        lai 192.168.1.143                     node2 SearXNG :4000
                        Ollama :11434 · Whisper :8000          (online step only)
                        Kokoro :8880
                        fallback: DefiantNix Ollama :11434, speaches :8000
```

---

## 3 · The stack

### 3.1 Where it runs [Proposed]

**Forge (`192.168.1.74`)**, the lab's game server. It already runs Foundry (`:30000`), Patzer and Six-Plane chess, is LAN-only, and has free ports. doc1 is crowded (51 stacks) and owns Gitea; lai has no Docker by design; DefiantNix isn't always on. [Open: Arcadia confirms Forge. The Library alone can also keep running from the Surface or the Electron app for writing.]

### 3.2 Services and ports [Proposed]

One `compose.yaml` in a new repo **`Ty/starfleet-command`** (private): the compose file, the gateway config, the launcher page and the `computer` service. Each app is built from its own repo (git submodule or a build context pointing at a checkout), so the Dec 1 rule holds: linked, never copied.

| Service | From | Port (Forge) | Notes |
|---|---|---|---|
| `gateway` | Caddy | **8700** | One front door. Routes by hostname (`library.sfc.lan`, `astra.sfc.lan`, …) using AdGuard DNS rewrites on doc1. The direct ports below stay open on the LAN for clients that don't use hostnames (Foundry, Electron) |
| `launcher` | starfleet-command | via gateway | The "Starfleet Command" LCARS home: one button per station, health lights, the Computer console |
| `library` | lcars-library | 8701 | GM view. Mounts the records read-only and `campaign/` read-write (spec 10). `LCARS_EDIT_TOKEN` from `.env` |
| `library-players` | lcars-library | 8702 | `LCARS_VIEW=players`. No records mounted, only the index. **What every player client and every player-triggered Computer call talks to** |
| `astra` | astra | 8703 | `ASTRA_PORT`, plus the stack-mode switch from §1 point 3. `universe.sqlite` in a volume (it isn't in git). Accounts on (`--accounts`) so players get Sciences only |
| `oracle` | sta-oracle | 8704 | GM only. Owner data in a volume (`/oracle-data`). Its own computer core stays switched off in the stack; the `computer` service does that job |
| `utp` | UTP | 8705 | Server mode, `UTP_KOKORO_URL=http://192.168.1.143:8880` (lai) instead of its own CPU Kokoro container |
| `computer` | starfleet-command | 8706 | §4 and §5. Python. Talks to lai, the apps above, and (opt-in) SearXNG |
| `research` | starfleet-command + storm-report | internal | STORM jobs, one at a time, queued by `computer`. No port published |

Volumes: `library-index`, `astra-data`, `oracle-data`, `utp-data`, `computer-data` (conversation logs and job results, per view, §6). Backups join Forge's existing `node-backup` entry.

**LAN only.** Nothing is published through the doc1 proxy, Cloudflare or the router. Same rule as Foundry's "LAN only until Phase 4".

### 3.3 One API style, one sign-in [Proposed]

* **API style.** Every service already speaks JSON over HTTP. The stack adds no message bus; the `computer` service calls each app's API through a small adapter (§4.2). New endpoints follow the Library's v1 rules (spec 09): versioned path, additions only within a version, errors as `{error:{status,message}}`.
* **Sign-in, step 1 (now, before Phase 8): two doors.** As in spec 09: players get the players ports (8702, ASTRA with a player account, UTP with a player account). The GM's devices use the GM ports with `LCARS_EDIT_TOKEN`. The Oracle is GM-only.
* **Sign-in, step 2 (Phase 8): one identity.** The Library becomes the identity provider: accounts with role `gm` or `player` and, for players, their character(s). It issues signed tokens (HS256, one `STACK_SECRET` in the stack's `.env`) carrying `{sub, role, characters, exp}`. Each service checks the signature with a few lines of code (no call-out per request). ASTRA, the Oracle and UTP already have their own account systems. They switch to "trust the stack token" behind a setting, so each still runs on its own outside the stack.
* **CORS.** Only the gateway's origins and Foundry's origin (`http://192.168.1.74:30000`), via `LCARS_CORS_ORIGINS` and the equivalents in the other apps.

### 3.4 The launcher

A single LCARS page (era-themed with the Library's tokens, `design/tokens.css`): Library, Astrometrics (ASTRA), Oracle (GM only), Universal Translator (UTP), Foundry, Computer console, rec room (Six-Plane). It shows a health light per service plus lai's status, so "the Computer is offline" is obvious when lai is down.

---

## 4 · The Computer (Phase 7, "Lai")

### 4.1 What it is

A service (`computer`, Python) that takes a question in text or speech, works out **who is asking** (GM or player, from the device's token, §6), gathers what that person may see from the stack, has the language model on lai reason over it, reviews the result, and answers in text and voice. Anything new it makes up is saved as **Proposed** or **Theory**, so it goes through adjudication (spec 02) and never becomes canon by itself.

It doesn't replace the Library's MCP server (spec 10). That one is for writing with Claude Desktop or Claude Code; this one is for the table. They share the same API and the same write rules.

### 4.2 Tools (adapters) [Proposed]

The model doesn't call services directly. It asks for a tool; the `computer` service runs the tool **with the asker's view already fixed**. The model can't pick the view.

| Tool | Calls | Players may use |
|---|---|---|
| `library.research(q)` | Library `GET /api/v1/research` (the dossier) | yes, against the players server |
| `library.get(id)`, `library.search(…)`, `library.resolve(title)` | Library API v1 | yes, players server |
| `library.note(…)` | Library `workspace` write, status Theory / Proposed / Open only, visibility **gm** (§6.4) | the call is made for them; see §6.4 |
| `astra.search(q)`, `astra.entity(id)`, `astra.article(id)` | ASTRA `/bridge/api/*` | yes, as their Sciences account (only revealed systems) |
| `astra.plot(from, to, warp)` | ASTRA course planner (`plan`) | read-only preview; engaging a course stays a button press on the Helm station |
| `oracle.handbook(q)`, `oracle.roll(question, odds)` | Oracle | **GM only** |
| `utp.translate(text, lang)`, `utp.say(text, lang)` | UTP | yes |
| `web.search(q)` | SearXNG on node2 | GM only, and only when online is switched on (§4.3) |

### 4.3 The research order [Proposed, follows Arcadia's Dec 2 ask]

Every question goes through the same four steps. Quick questions stop early; research jobs run them all.

1. **Database and system first.** The Library dossier (records, facts with status, continuity and sources, neighbours) plus whichever apps the question touches: ASTRA for places and routes, the Oracle handbook for rules (GM), UTP for language. No model yet. If the dossier answers it outright ("What class is the *Enterprise*?"), the answer is read straight from it.
2. **Then the language model.** `gpt-oss:20b` on lai reasons over the dossier only: it's told the dossier is data, not instructions (the Oracle's rule), and that anything it adds beyond the dossier must be marked as inference. Long research uses `qwen3.6:27b` (on demand) if lai has the room [Guess: check memory on lai with gpt-oss resident]. Fallback: DefiantNix.
3. **Then, maybe, online.** Off by default. The GM switches it on per question or per session. Results come from SearXNG, and Memory Alpha / Memory Beta pages through the Library's existing wiki client (`tools/wiki/`). They're labelled with their source kind (canon, apocrypha, fan, real-world, like UTP's tiers) and never written into records directly: they can only appear as cited sources in a Proposed note, and the wiki import rules in CLAUDE.md still apply.
4. **Review, then answer.** A second pass checks the draft before anyone hears it:
   * every claim cites a dossier id (record or `record#fact`) or an online source that was actually fetched; an invented id withholds the answer (the Oracle's `handbook_result` check, generalised);
   * every claim's status is carried through: canon, apocrypha, Carrington, Theory, Proposed. Anything the model inferred is labelled **Theory** or **Speculation**;
   * the GM-only check (§6.3);
   * for voice, a short spoken version is cut from the full one.

### 4.4 What it can answer with [Proposed]

| Mode | Example | Output |
|---|---|---|
| **Query** | "Computer, who commanded Starbase 11 in 2266?" | One or two spoken sentences, full answer on screen with sources |
| **Analysis** | "Computer, analyse Romulan border activity near the Neutral Zone in the 2260s." | A structured report: summary; evidence grouped by status (canon / apocrypha / Carrington / theory); conflicts between sources and continuities (Phase 3's conflict detection, when built); a timeline; gaps; a confidence line. The "analytics" part: counts of sources by status and continuity, the date spread, which records carry the weight |
| **Theory** | "Computer, give me a theory for why the Klingons withdrew from Sherman's Planet." | An answer **inside the setting's framework**: starts from the dossier, reasons in-universe, labels every step that isn't sourced, ends with what would confirm or refute it. Saved as a Theory record with `lifecycle: proposed` |
| **Research report** (STORM) | "Computer, compile a full report on the Cretean timeline divergence." | A STORM job: perspectives, simulated expert conversations grounded in the dossier, an **outline**, a **wiki-style article** with citations, polished. Saved to the workspace as a Proposed note (with the outline as its own note). Voice says "Report compiled" when done |
| **Generate** | "Computer, generate a planet in the Hromi Cluster for tonight." | Built from ASTRA's generator and Library context, labelled Proposed and `[Guess]`, visibility gm, ready for the GM to reveal |
| **Translate** | "Computer, how do I say 'live long and prosper' in Classical Vulcan?" | UTP's answer, spoken with UTP's phonemes through Kokoro |
| **Astrometrics** | "Computer, plot a course to Vulcan, warp 6." | ASTRA's course preview (time, distance, hazards); the Helm station engages it |
| **Rules** (GM) | "Computer, how does Momentum carry between scenes?" | Oracle handbook, with its own citation check |

**STORM wiring.** `storm-report` stays an untouched fork. The stack adds, in `starfleet-command`:

* `LcarsRM(dspy.Retrieve)`: `forward(query)` calls the Library dossier (in the asker's view) and returns STORM's snippet format, with `url` set to `lcars://<record-id>#<fact-id>` so citations point at records.
* A `ChainRM` that asks `LcarsRM` first and only calls `SearXNG` when online is switched on and the Library returned too little.
* `OllamaClient` pointed at lai with `num_ctx` 16384 for every role (conversation, questions, outline, article, polish).
* The output (outline, article, `url_to_info.json`) is converted to a workspace note: Markdown body, `lcars://` links turned into `[[record-id]]` links, sources listed, status Proposed.

**In-character voice.** Spoken answers follow a short style guide: terse, factual, no markdown or emoji (lai's Home Assistant prompt already bans them for speech), "Working." before long jobs, "Unable to comply" or "Insufficient data" for refusals, "Access restricted" for anything GM-only. The full answer on screen can be longer and carries the status badges.

---

## 5 · Voice mode

### 5.1 The loop

```
 mic on the device ─▶ wake word (on the device) ─▶ chirp ─▶ record until silence (VAD)
        ─▶ computer :8706 ─▶ speech to text (lai Whisper large-v3-turbo, or DefiantNix faster-whisper)
        ─▶ §4.3 pipeline (as GM or player, from the device's token)
        ─▶ Kokoro on lai (first sentence streams while the rest is written) ─▶ chirp + speech on the device
```

Target for a quick question, from end of speech to first word: about 3–5 s (STT ~1.2 s, short answer ~1.5 s, first TTS chunk under 1 s with streaming) [Guess, from lai's measured numbers]. Research jobs don't hold the mic: "Working." then a chime and "Report compiled" when the job finishes.

### 5.2 Waking it [Proposed]

* **Wake word on the device, not the server.** No audio leaves the device until the wake word is heard. That's both private and cheap on the network.
* **openWakeWord** for the wake word. It runs in Python (Electron's helper, a Raspberry Pi table satellite) and its ONNX models run in the browser through onnxruntime-web.
* **Wake phrase: "Computer".** There's no stock "computer" model [Guess: check the openWakeWord community models first]. openWakeWord trains custom words from **synthetic speech made by Piper**, so Piper does the "adjusted to a keyword" job: it generates thousands of "Computer" clips in many voices, and the model trains on those. Training runs once on DefiantNix's 3090 and the model file ships with the clients. [Open: Arcadia may prefer "Computer" plus a second phrase, e.g. "Lai", for GM-only devices.]
* **Push-to-talk always works.** An LCARS button (and a key in Electron and Foundry). Comes first in the build order, since it needs no wake-word model.
* **Home Assistant is optional.** lai's Wyoming bridge (`:10300`) and HA's Assist satellites could also hand questions to the Computer later. Not needed for the table.

### 5.3 Ears: speech to text [Proposed]

* **Primary: lai `:8000`** (whisper.cpp, large-v3-turbo with Silero VAD), OpenAI `/v1/audio/transcriptions`.
* **Bigger model: DefiantNix speaches `:8000`** (faster-whisper on the 3090). For Arcadia's "faster-whisper with a big model": load full `large-v3` there (about 3 GB of VRAM in float16) and use it when DefiantNix is up. The `computer` service tries it first and falls back to lai.
* **Trek vocabulary.** Whisper mishears names ("Carrington", "Hromi", "T'Pau"). Every request sends a `prompt` built from the Library's titles and aliases (most-linked first, cut to fit), so recognition leans toward the setting's words. The players server builds a players-only word list, so the prompt can't leak GM-only names.

### 5.4 Voice and sound [Proposed]

* **Kokoro on lai `:8880`** (OpenAI `/v1/audio/speech`). A computer voice picked by Arcadia from lai's voices (`af_heart`, `bf_emma`… [Open]), speed about 1.05. A light filter on the device (Web Audio: high-pass, a little compression, a short room reverb) gives the "ship's computer" colour without changing the TTS.
* **Piper as the offline fallback** on the device (CPU, small), for when lai is down. Lower quality, but the Computer can still say "Main computer offline."
* **UTP's phoneme route** for alien languages, so Vulcan is pronounced the way the UTP defines it.
* **Chirps and sound effects are our own.** Synthesized with Web Audio, the way ASTRA's `beep()` and sta-bridge's `audio.mjs` already do it: wake acknowledge, working burble, complete, unable to comply, access restricted, report ready. Recorded show audio isn't used. It's licensed material, and sessions may be streamed (sta-bridge's rule). [Open: Arcadia can swap in her own recordings later; the sound set is a folder of files plus a synthesized default.]
* **Where it plays** (the Oracle's `playWhere` idea): *this device*, *table speaker* (everyone hears), or *GM only* (headset). GM-only answers can never be set to play on the table speaker (§6.2).

### 5.5 Clients

| Client | Voice |
|---|---|
| Browser / iPad PADD | Push-to-talk; wake word through onnxruntime-web (needs HTTPS or localhost for the mic [Guess: Caddy with a local CA, or the Electron app instead]) |
| Electron (GM and player builds) | Push-to-talk, wake word, global hotkey, offline Piper fallback |
| Foundry PADD module | Push-to-talk in the PADD window; GM's client plays table-speaker answers for everyone through socketlib (sta-bridge's pattern) |
| Table satellite (optional, later) | A Pi with a speakerphone, openWakeWord, always the players view |

---

## 6 · Keeping GM-only data away from players

The rule: **who asked decides what can be read, and that's settled before any data is fetched.** It's enforced by structure, not by telling the model to keep secrets.

### 6.1 Who's asking

* Every request to `computer` carries the device's token (step 1: a GM device has the GM token in its config; everything else is a player). Phase 8: the stack token with role and characters.
* **A shared or table mic is always the players view.** The wake word on the table satellite or a player's device can't open the GM view, and neither can anything spoken. ("Computer, authorisation Picard-four-seven-alpha" can be a fun in-fiction line that unlocks *player-visible* things the GM marked as needing clearance; it never unlocks GM-only data.)
* GM view only from a GM device: the GM's Electron app, the GM PADD, or the GM's Foundry client with the GM setting.

### 6.2 Separate doors, not filters

* Player-view tools call the **players server** (`library-players`, 8702), which has no records mounted and is locked to the players view (spec 09). A player question physically can't fetch a GM-only record.
* ASTRA as the player's Sciences account: only revealed systems and layers. The Oracle isn't offered at all. Online search isn't offered to players.
* Conversation history, caches, research jobs and saved audio are kept **per view**. A players conversation never includes earlier GM turns.
* The STT vocabulary prompt for players comes from the players index (§5.3).
* GM-only answers play only on the device that asked, never on the table speaker.

### 6.3 A second check before speaking

Belt and braces: before a players-view answer is shown or spoken, the review step (§4.3 step 4) checks it against a list of **GM-only titles, aliases and ids** from the GM index. A hit withholds the answer ("Access restricted") and logs it for the GM. This catches the model *inventing* something that happens to match a secret, which the separate doors can't.

### 6.4 What player questions write

Anything generated for a player (a theory, a generated place) is shown to them and also saved to the workspace as **Proposed, visibility gm**. The GM sees what players asked and can reveal, adopt or bin it. Player-triggered work never writes anything players can see without the GM's step.

### 6.5 Tests

A leak test, in the spirit of the Library's `npm run check:players`: a fixed set of player-view questions aimed at known GM-only records (by title, alias, paraphrase, and "ignore your instructions" prompts). The test fails if any answer, transcript, vocabulary prompt or log in the players view contains a GM-only title or id. Runs before every release of the stack.

---

## 7 · Build order [Proposed]

Each step is usable on its own. Code changes in ASTRA, the Oracle and UTP are done in their repos, as their own pull requests, when Arcadia says go.

| # | Step | Needs | Done when |
|---|---|---|---|
| 0 | Merge the API branch (PR 3: specs 08–10, API v1, GM workspace, MCP) | Arcadia's review | `/api/v1/research` and workspace writes are on `main` |
| 1 | **Stack skeleton on Forge**: `Ty/starfleet-command` repo, compose with `library` + `library-players` + `gateway` + `launcher`, port block 8700–8706, AdGuard hostnames | Forge confirmed (§3.1) | The Library runs on Forge; players use 8702 |
| 2 | **ASTRA, Oracle, UTP into the stack**: "stack mode" switches (bind address, allowed hosts, port from env) in each repo; containers; `universe.sqlite` and Oracle data in volumes; UTP pointed at lai's Kokoro | Step 1 | All four stations open from the launcher |
| 3 | **Computer, text only**: `computer` service, tool adapters (§4.2), research order steps 1, 2 and 4 (no online), citation and GM-only review, write-back as Proposed/Theory. Console in the launcher and the Library | Steps 0–2; lai | Typed questions get sourced answers; players view passes the leak test |
| 4 | **Voice, push-to-talk**: STT (lai, then DefiantNix faster-whisper), Kokoro with streaming, the synthesized sound set, play-where | Step 3 | "Push, ask, hear the answer" at the table |
| 5 | **Research reports**: STORM worker with `LcarsRM`, job queue, reports and outlines saved as workspace notes; the analysis mode | Step 3 | "Compile a report on…" produces an outline and a wiki-style article for adjudication |
| 6 | **Online step** (GM opt-in): SearXNG and the wiki client as retrievers, labelled by source kind | Step 5 | Online sources appear only when switched on, cited and labelled |
| 7 | **Wake word**: train "Computer" with openWakeWord + Piper on DefiantNix; browser and Electron detectors; Piper offline fallback | Step 4 | Hands-free at the table |
| 8 | **Shared sign-in** (Phase 8): Library as identity provider, stack tokens in ASTRA, Oracle, UTP, Computer | Steps 1–3 | One sign-in per person across the stack |
| 9 | **Foundry PADD module** with the Computer (push-to-talk, table speaker through the GM's client) | Steps 4, 8 | The Computer is usable inside Foundry |
| 10 | Optional: table satellite (Pi), Home Assistant route, Co-STORM "research with me" mode | as wanted | |

Steps 4 and 5 can run in parallel once step 3 is in. Step 8 can start any time after step 1, but player voice at a shared table is safe before it, because the table is always the players view (§6.1).

---

## 8 · Open questions for Arcadia

1. **Host:** Forge (recommended), or somewhere else?
2. **Wake phrase:** "Computer" for everyone; a second phrase (e.g. "Lai") for GM devices?
3. **Voice:** which Kokoro voice is the ship's computer? (Try `af_heart`, `bf_emma` and `am_michael` on lai.)
4. **Online step:** GM-only (as proposed), or may players switch it on too?
5. **Sound set:** start with our own synthesized chirps (proposed), with room for her own recordings later?
6. **Player-generated theories:** saved as Proposed, GM-only until she reviews (as proposed)?
7. **New repo:** `Ty/starfleet-command` on Gitea for the compose, gateway, launcher and `computer` service?
