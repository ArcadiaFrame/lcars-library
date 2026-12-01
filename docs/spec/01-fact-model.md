# 01 · Fact model and the five tags

Phase 0 spec. Status: **[Proposed]** unless marked **[Decided]** (decisions come from the project outline of 2026-12-01).

## Files are the source of truth [Decided]

```
data/records/<type>/<id>.yaml   structured record (validated by schema/entities/<type>.schema.json)
data/records/<type>/<id>.md     optional article body (Memory Alpha-style prose)
data/vocab/continuities.yaml    continuity branches (tag 3 values)
data/vocab/statuses.yaml        status labels and rules (tag 1 values)
```

Everything else (database, search index, web app, AI answers) is built from these files and can be thrown away and rebuilt.

## Record shape

| Key | Required | What it is |
|---|---|---|
| `id` | yes | `<prefix>.<slug>`, e.g. `person.gary-mitchell`. Must match the file name. Never changes once used. |
| `type` | yes | One of the 11 Phase 0 types (below). |
| `title` | yes | Display name. |
| `tags` | yes | **The five tags, all required.** These are the record's *defaults*. |
| `data` | yes | Structured fields, different per type (STA blocks, stellar data, dates, ranks). |
| `facts` | no | Claims that differ from the defaults, each with its own (partial) tags. |
| `relations` | no | Typed, dated links to other records, each with optional tags. |
| `article`, `summary`, `aliases`, `notes` | no | Prose and editorial notes. |
| `placeholder` | no | `true` = sample or guessed content. The validator warns on every one. |

## The five tags [Decided]

| # | Tag | Key | Shape |
|---|---|---|---|
| 1 | Status | `status` | One of the nine values in [02-status-and-adjudication.md](02-status-and-adjudication.md). |
| 2 | Source | `sources` | List of `{ source: source.<id>, page?, chapter?, timestamp?, section?, revision_id?, quote?, note? }`. Points at a **Source record**, which holds licence and handling. |
| 3 | Continuity | `continuity` | List of branch ids from `data/vocab/continuities.yaml`. A fact can be true in several. |
| 4 | Date range | `date_range` | `{ from?, to? }` in-universe. Each end is `{ year?, month?, day?, stardate?, approximate?, note? }`. `{}` means "not time-bound". |
| 5 | Visibility | `visibility` | `{ level: gm \| players \| characters, characters?: [person ids], reveal_note? }`. |

Plus one link that isn't a tag but is enforced with them: `ruling: ruling.<id>`, required whenever status is `adopted`, `adapted` or `not-in-carrington`.

### Inheritance (how "every fact carries five tags" stays writable)

Writing five tags on every field would bury the content. So:

1. The record's `tags` are complete and act as defaults.
2. Anything below it that has a `tags:` block (a fact, a relation, a service-record row, a star, an award recipient...) may give **any subset** of the five. Whatever it omits is inherited from the record.
3. The **effective tags** of any value = record tags overlaid with the nearest `tags:` block above it.

So every fact always *has* all five tags; you only *write* the ones that differ.

### Facts: when the same field differs between continuities

Use `facts` with a `field` (a JSON Pointer into `data`) and a `value`:

```yaml
data:
  died: { year: 2265 }
facts:
  - id: dies-delta-vega
    claim: Mitchell is killed on Delta Vega in 2265.
    field: /died
    value: { year: 2265 }
    tags: { status: canon, continuity: [prime] }
  - id: survives-delta-vega
    claim: In Carrington, Mitchell is saved instead of killed.
    field: /died
    value: null
    supersedes: person.gary-mitchell#dies-delta-vega
    tags: { status: adapted, ruling: ruling.gary-mitchell-survives, continuity: [omega-001], visibility: { level: gm } }
```

To render the record "in Carrington, as of 2266, for a player", a view picks, for each field, the fact whose continuity includes `omega-001`, whose date range covers 2266 and whose visibility allows that player, falling back to `data`. A fact's full address is `<record-id>#<fact-id>`; rulings and articles cite facts by it.

In articles, a block can be tied to a fact so the UI can show its tags on demand and hide it from people who can't see it:

```markdown
::: fact person.gary-mitchell#survives-delta-vega
In the Carrington reality he was saved.
:::
```

### Relations

`{ type, target, role?, note?, tags? }`. Types: served-aboard, commanded, assigned-to, member-of, bonded, married, parent-of, sibling-of, friend-of, rival-of, authored, awarded, located-in, orbits, homeworld, native-to, participant-in, occurred-at, instance-of, part-of, appears-in, cites, related-to. Add more in `schema/common/relation.schema.json` as needed.

## Types (11 from Phase 0, 2 added in Phase 1)

| Type | id prefix | Notes |
|---|---|---|
| Person | `person.` | Name parts, species, birth/death, dated `service_record` rows (feeds Records' "as of stardate X"), abilities, optional STA NPC block. |
| Species | `species.` | Homeworld, telepathy, lifespan; one STA block per edition (attribute bonuses, traits, talents). |
| Ship | `ship.` | Registry, class, operator, COs with dates, refits, fate; STA block (scale, systems, departments). |
| Star system | `system.` | Designations, region, coordinates (galactic or ASTRA frame), stars with real stellar data, bodies. Shared with ASTRA. |
| Event | `event.` | Kind, when, where, participants. `kind: divergence` requires `from_continuity`/`to_continuity`; this is how Carrington's splits from Prime are recorded. |
| Mission brief | `mission.` | STA edition, origin (published/campaign/one-shot), acts, NPCs, threat, played sessions. Published missions store page refs, not text. |
| Theory | `theory.` | Statement, lifecycle (proposed → testing → adopted / rejected / superseded), the six checks from spec §2.3, evidence for/against, history. |
| Publication | `publication.` | In-universe papers and books: authors, field, venue, date, abstract, citations, reception. |
| Award | `award.` | Kind, awarding body, criteria, dated recipients with citations. |
| Source | `source.` | What facts cite: episode, film, novel, STA book, wiki page (+ revision id), Carrington chapter, campaign session, chat session. Holds **licence** and **handling**. |
| Organization | `org.` | Kind, parent (tagged, so Section 31 → Temporal Investigations can change over time), founded, leaders, dated history. *Added in Phase 1.* |
| Ship class | `class.` | Based-on class, role, mission parameters, lead ship, features, STA block. *Added in Phase 1.* |
| Category | `category.` | Wiki category / Kanka tag; nests; hand or computed. *Added with spec 06.* |
| Disambiguation | `disambig.` | One term, several records, each with a gloss. *Added with spec 06.* |
| Wiki import | `import.` | Candidate facts from one wiki page revision, waiting for review. *Added with spec 07.* |
| Ruling | `ruling.` | Arcadia's adjudication: subjects, conflict, decision, required `change` for adapt, reasons, the AI suggestion, date, and which source revisions to watch. |

References to types that get schemas later (region, planet, station, era, timeline, session, tech, phenomenon, language...) are allowed now as **stubs**: the validator warns but doesn't fail. They become errors once that type has a schema.

## Source handling

| `handling` | Used for | Rule |
|---|---|---|
| `attribution-required` | Memory Alpha / Memory Beta pages | Show site name + link wherever the fact is shown. Keep `revision_id`. |
| `citation-only` | Episodes, films, real astronomy | We cite; we copy nothing. |
| `group-private` | STA books and other purchased books | Page refs and our own summaries only. Never leaves the group. |
| `own-work` | Carrington chapters, campaign docs, chat sessions | Arcadia's. |

A `wiki-page` source must carry `wiki` (site, page, URL, revision id) and `licence` (with `verified: true/false`). Both licences are **unverified** right now: see Open questions in the README.

## What the validator enforces

`python tools/validate.py --selftest`

- Every record matches its type's schema; no unknown keys anywhere.
- All five tags present on every record; partial tags valid wherever they appear.
- `adopted` / `adapted` / `not-in-carrington` link a ruling, and that ruling lists the record (or one of its facts) among its subjects.
- `adapt` rulings state the `change`; divergence events state the branches; wiki sources state licence.
- Every id-shaped string resolves to a record (or is a warned stub of a future type); `#fact` refs resolve to a real fact.
- Continuity ids exist in the vocab; `visibility.characters` are people; `sources` point at `source.*`.
- File name = id; ids and fact ids are unique.
- `tests/invalid/` holds 13 records that must each be rejected, so the schemas are proven to bite.
