# 06 · The structural layer: a wiki, Kanka and 5e.tools in one

Status: **[Proposed]**, for Arcadia to review. Builds on [01-fact-model.md](01-fact-model.md); nothing here changes the five tags.

## The idea in one paragraph

Every record is **a wiki page** (Memory Alpha), **an entity in a graph** (Kanka) and **a row in a filterable compendium** (5e.tools) at the same time. We get all three from the same YAML file by keeping three things separate: the record holds *facts* (with their five tags); `data/vocab/views.yaml` says *how each type is shown* (infobox, list columns, filters, card); and `tools/build_links.py` *computes everything a wiki computes* (backlinks, category trees, era membership, redirects, disambiguation). Nothing computed is stored in a record, so nothing can go stale.

## What each model brings

| From | What we take | Where it lives |
|---|---|---|
| **Memory Alpha / MediaWiki** | Article prose with in-universe and real-world sections; infobox; categories (nested); redirects; disambiguation pages; "See also"; "What links here"; per-era pages | `article` .md, `views.yaml` infobox, `category.*`, `aliases`, `disambig.*`, `see_also`, `build/links.json`, `eras.yaml` |
| **Kanka** | Typed entities; typed, dated relations both ways; nested locations and organisations; timelines; per-entity visibility | Entity types, `relations`, `org.parent` / `part-of` / `located-in`, event records + Chronometrics, `visibility` tag |
| **5e.tools** | Filterable lists with facets; compact cards and stat blocks; source filter ("show only Core + Klingon Core"); every entry cites book and page | `views.yaml` compendium columns, filters and card; `sta` blocks; the `sources` tag with `page` |

## The pieces

### 1. Pages = records

One record per thing, `data/records/<type>/<id>.yaml`, optional article `<id>.md` beside it. The record id is the page's permanent address. Titles may change; ids never do.

### 2. Infobox = typed fields, chosen per type

The infobox is not stored separately: it is a list of field paths into the record's **effective data** (data overlaid with the facts that apply to the reader's continuity, date and visibility). So the same Gary Mitchell infobox shows "Died: 2265, Delta Vega" to someone reading Prime and hides it for a player reading Carrington. Defined in `data/vocab/views.yaml` under `<type>.infobox`.

### 3. Links, both directions

* **Outgoing:** any id-shaped string in a record (relations, refs, facts), and `[[person.spock|Spock]]` links in articles.
* **Backlinks ("What links here"):** computed by `tools/build_links.py`. Never written by hand.
* **Relations** are directional (`child-of`, `parent-of`; `preceded-by`, `succeeded-by`). The app shows the reverse automatically, so write each relation once, on the record it is most about.
* **Added relation types:** `child-of`, `counterpart-of` (the same person or ship in another continuity), `preceded-by`, `succeeded-by`, `subordinate-to`, `mentioned-in`, `opposed-to`.

### 4. Categories (wiki categories + Kanka tags)

`category.*` records. Three kinds:

| Kind | Membership | Example |
|---|---|---|
| `topic` | Hand-listed on records (`categories:`) | Polis program |
| `computed` | A `rule` over effective data, filled by the build | Starfleet personnel (`/affiliations` contains `org.starfleet`); Enterprise personnel (`/service_record/*/unit`) |
| `maintenance` | Editorial queues | Needs a ruling; pending wiki imports |

Categories nest through `parents`; a member of "Enterprise personnel" is also in "Starfleet personnel". Each category can list the wiki categories it mirrors (`wiki:`), so imports propose it automatically. The validator rejects loops.

### 5. Redirects, aliases and disambiguation

* **Aliases** (`aliases:`) are our redirects: "Jim", "Mitch", "NCC-1701". Wiki redirect titles arrive as `aliases` on the wiki import and are offered for merging.
* **Disambiguation** (`disambig.*`): one term, several records, each with a gloss ("Kelvin timeline counterpart"). Search and `[[...]]` links show a chooser. `build_links.py` lists every title or alias shared by two records that has no disambiguation page yet.
* **Counterparts:** Prime Kirk and Kelvin Kirk are two records joined by `counterpart-of`, *unless* the difference is small enough to be facts on one record (the Carrington pattern: Gary Mitchell is one record with a Prime fact and an Omega-001 fact). Rule of thumb [Guess]: separate records when the continuities share no history after the split; facts on one record when they share most of it.

### 6. "See also"

`see_also:` is for curated links only. Backlinks, categories and counterparts are shown automatically, so they don't belong in it.

### 7. Per-era pages

Memory Alpha splits big topics by era ("Starfleet (23rd century)"). We don't make separate records: an **era** is a named year range in `data/vocab/eras.yaml` (Enterprise era, Discovery era, TOS era, plus decades 2150s-2270s), and an era page is a *view* of a record filtered to facts whose date range overlaps it. Articles can mark era sections so the view keeps the right prose:

```markdown
::: era discovery-era
In the 2250s Starfleet's Constitution-class ships...
:::
```

Eras also pick the LCARS style (`lcars_style`, ties to the TOS/TNG variants in the design system) and set the importer's default scope.

### 8. Nesting (Kanka's tree)

Organisations nest by `data.parent` (dated, so Section 31 → Temporal Investigations can change over time). Places nest by `located-in` / `part-of`: quadrant › region › sector › system › planet › site. `views.yaml` names the parent path for each tree type, so the app draws breadcrumbs ("Beta Quadrant › Vulcan system › Vulcan") and tree browsers.

### 9. The compendium (5e.tools)

Each type in `views.yaml` names its list **columns**, **filters** (enum, ref, range, era, bool, plus the five tags for free) and **card** (title, subtitle, summary, stat block). A "source" filter works the 5e.tools way: tick "Screen", "Memory Beta novels", "STA Core 2e", "Carrington" and the list shows only facts from those sources, with each card citing book and page.

### 10. Wiki imports feed the queue

Imported pages never edit records directly: each one is a `wiki-import` record of **candidate facts** (see [07-wiki-import.md](07-wiki-import.md)). The Library shows "N pending imports" on a record until they are merged or rejected.

## Files added

| File | Purpose |
|---|---|
| `schema/entities/category.schema.json` | Category records |
| `schema/entities/disambiguation.schema.json` | Disambiguation pages |
| `schema/entities/wiki-import.schema.json` | Imported candidate facts (spec 07) |
| `schema/common/record.schema.json` | + `categories`, `see_also` on every record |
| `schema/common/relation.schema.json` | + 7 relation types |
| `schema/entities/source.schema.json` | + wiki page id, timestamp, categories, redirects, infobox, sections; licence terms |
| `data/vocab/views.yaml` | Infobox, compendium columns, filters, cards, trees per type |
| `data/vocab/eras.yaml` | Eras and decades |
| `tools/build_links.py` | Backlinks, categories, eras, aliases, disambiguation → `build/links.json` |
| `schema/entities/planet.schema.json`, `region.schema.json`, `phenomenon.schema.json` | Places for the Kanka tree (planet › system › region), added with the wiki import |
| `data/records/category/`, `data/records/disambiguation/` | Samples (placeholders) |

## Open for Arcadia

* Era names and boundaries in `eras.yaml` [Guess].
* The counterpart rule of thumb in §5 [Guess].
* Which categories she wants by hand (topic) versus computed.
