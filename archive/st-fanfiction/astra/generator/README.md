# ASTRA generator package v0.2

*Random generation for ASTRA, driven by tables, with page references. v0.1 built Nov 25, 2026; v0.2 the same day.*

## What's here

| File | What it is |
|---|---|
| `astra-generators.js` | The engine. Works in a browser or Node, with no dependencies. Seeded, so every result can be reproduced. |
| `tables.json` | 287 tables: **267 book tables** (dice, ranges and page refs, with **empty results**) and **20 original tables** (complete). |
| `import_filled.py` | Fills the book tables' results from the fill-in sheets the owner completes from her own books. |
| `originals-astra.md` | New original tables: anomalous sensor readings, lower-decks duty roster, unknown contact behavior, **exotic stellar objects, astrometric fix interference (v0.2)**. |
| `fillin-sheets-v0.2.md` | **v0.2.** Blank fill-in sheets for the six new book tables (Shackleton Expanse p.305, Utopia Planitia p.235). |
| `test.js` | Tests: reproducibility, star-type distribution, system validity, mission chain, importer follow-through. |
| `test-v02.js` + `fixtures/` | **v0.2** tests: regression against v0.1, phenomenon centres, moon classes, new book tables, exotic layer, quasars, importer. |
| `build_dataset.py` | Rebuilds `tables.json` from the sources. |

## Generators

| Call | Produces | Procedure |
|---|---|---|
| `mission({year, campaign})` | Mission type and its detail; incident and theme; starting Advantage or Complication; encounter type and detail; NPC archetype, goals, outlook and tactics; a published mission seed for the era; an optional Polis Legacy prompt | Captain's Log launch, CL pp.181–184 |
| `lowerDecks()` | Duty assignment, a crisis-bay hiccup, a crewmember's state | Original tables |
| `starSystem()` | Star(s) with spectral class, subdivision and luminosity (e.g., K1V); multiplicity; a notable phenomenon with its STA type and affected ship systems; planets by STA class letter with zone, moons, mass, radius and gravity | Exploration Guide pp.32–46 |
| `sector()` | Whether there's a sector-scale phenomenon, its class, and the affected systems | Expl p.26 |
| `anomaly({starType})` | A sensor reading, plus the phenomenon behind it and how to identify it | Original table + Expl p.36 |
| `contact()` | Behavior and allegiance for a GM drop-in contact | Original tables |
| `systemFor(id, known)` | **The same system every time for a catalogue id**, with no storage needed. Documented stars and bodies override the generated slots; `known.complete` turns generation off (e.g., Sol). Every body is source-tagged | Expl pp.32–46 |
| `shackletonPhenomenon(region)` | **v0.2.** A notable phenomenon for one of the five Shackleton Expanse regions (`data.SE_REGIONS`), plus the book's instruction to generate a system at its centre | SE p.305 (book table; `needsFill` until filled) |
| `hazard(label)` | **v0.2.** The piloting Difficulty and ship effects for a hazard (e.g. `'Pulsar/Black Hole'`, `'Supernova'`) | UP p.235 (book table; `needsFill` until filled) |
| `exotic()` | **v0.2.** One exotic stellar object: magnetar, pulsar, millisecond pulsar, quiet neutron star, black hole (quiet or feeding), Wolf-Rayet star, luminous blue variable, Cepheid, protostar, planetary nebula, supernova remnant, cataclysmic variable, rogue remnant, or unclassifiable. Each has affected systems, an effect, a sensor signature and its UP Hazard Table row | Original table |
| `exoticFor(id, {rate})` | **v0.2.** The deterministic exotic layer: the same catalogue id always gives the same answer. Default rate 1 in 250 generated systems; `null` when the slot holds nothing exotic | Original table, GM-defined rate |
| `quasarField({count, seed, minLatitude})` | **v0.2.** Background quasars for Helm position fixes and stardate calibration: 200 GM-defined references away from the galactic plane, plus the real quasar 3C 273. Directions only, in ASTRA's galactic frame | UP p.34; Core p.16; Tech p.127 |
| `roll(tableId)` | One roll on any table | — |
| `log()` | Every roll made, with its die result and source | — |

## How book tables behave

**Before the owner fills them in:**
- A roll on a book table returns the range rolled, the page reference and `needsFill: true`. It never makes up book text.
- **Chains still work:** when a parent table like Mission Type is unfilled, the engine picks a sub-table uniformly and marks the result `fallback: true`.

**After filling** (`python3 import_filled.py tables.json <sheets>`):
- The same calls return the book's results, at the book's odds.

**The Exploration Guide star and planet procedure is built in** as rules: category labels and numbers only, each with its page. So `starSystem()` works fully now.

## Rules for ASTRA

- **Everything generated is tagged** `STA-generated (procedure, pages)` and the seed. **The GM approves it before it enters the catalogue.** A generated system is never shown as canon.
- **The filled `tables.json` contains text from the owner's books.** Personal use only. Don't commit it to anything shared.

## What changed in v0.2

**Fixes**
- **Phenomenon centres (Expl p.36).** The book re-rolls the star at the centre of a phenomenon, ignoring only a second phenomenon result. v0.1 also threw away every other special result, so A, B and O stars, brown dwarfs, white dwarfs and T-Tauri stars could never sit at a centre. That's why gravity waves and combined radiation/ion storms never appeared. Fixed.
  - **Effect on existing systems:** about 0.2% of `systemFor()` ids change: 10 of the 5,000 in the fixture, 99 of 50,000 in a wider check. Everything else is identical. `fixtures/v01-systemFor-hashes.json` lists the changed ids. If ASTRA has locked or edited any of them, keep the locked version.
- **Moon classes (Expl p.45).** v0.1 rolled moon counts but not classes. The book does give a procedure:
  - Inner gas giants: major moons roll on Inner Worlds, with a Jovian result becoming Class-D.
  - Habitable-zone gas giants: one roll on Primary World, with Class-J becoming Class-K.
  - Outer gas giants: major moons roll on Outer Worlds, with J becoming C and T becoming P.
  - Other worlds: one large Luna-like moon, or several small asteroid-like ones (Class-D).

  Every world now has a `moonList` with a class and source for each moon. It uses its own seeded stream, so **no star, planet or count changes because of it.**

**Additions**
- Book tables (empty until filled from the owner's books):
  - five Shackleton Expanse Notable Spatial Phenomena columns (SE p.305), including the neutron star and rogue planet results
  - the Utopia Planitia Hazard Table (UP p.235), with game effects for asteroid fields, mines, nebulae, storms, novae, supernovae, pulsars/black holes and gravitational waves
- Original tables:
  - Exotic Stellar Object (d20), for objects no STA star table covers
  - Astrometric Fix: What Interferes (d20)
- New calls: `shackletonPhenomenon`, `hazard`, `exotic`, `exoticFor`, `quasarField`.
- Importer: accepts SE and UP sheets, reference tables (`**ref**`) and multi-column rows.

**What's still not in any STA book** (so it's original or GM-defined here):
- magnetars, Wolf-Rayet stars, luminous blue variables, Cepheids, cataclysmic variables
- quasars as map objects (the books use them only as navigation references)

Neutron stars appear only in Shackleton Expanse; pulsars and black holes only as one combined result (Expl p.26; UP p.235).

**Planet classes that never come up.** The Exploration Guide's planet tables don't include every class it describes. Classes such as F, G, Q, R and S are for the GM to place by hand. That's the book's design, not a gap in the generator.
