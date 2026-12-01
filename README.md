# lcars-library

Private LCARS library computer for Star Trek Adventures and *Star Trek: Carrington*. It holds canon (Memory Alpha), licensed apocrypha (Memory Beta) and Carrington's own continuity, and records what is true **in the Carrington reality**.

**Private.** For Arcadia and her TTRPG group only. Homelab only, never public. Book content and Carrington spoilers stay in this repo.

## Phase 0: Spec (this commit)

Done when the schemas validate the sample records.

```sh
pip install -r requirements.txt
python tools/validate.py --selftest   # 24 sample records valid, 13 bad records rejected
python tools/build_tokens.py          # design/tokens.css + contrast checks
```

| Read | What |
|---|---|
| [docs/spec/01-fact-model.md](docs/spec/01-fact-model.md) | Record shape, the five tags and how they inherit, facts, relations, the 11 types, source handling, validator rules |
| [docs/spec/02-status-and-adjudication.md](docs/spec/02-status-and-adjudication.md) | Status values and tag rules, continuity branches, the adjudication queue |
| [docs/spec/03-design-system.md](docs/spec/03-design-system.md) | LCARS tokens, free fonts, TNG/TOS eras, contrast |
| [docs/spec/04-stack-recommendation.md](docs/spec/04-stack-recommendation.md) | Framework/DB recommendation **for Arcadia's decision** |

## Layout

```
schema/common/      shared schemas: tags, status, source ref, date range, visibility, fact, relation, STA blocks
schema/entities/    one schema per type: person, species, ship, star-system, event, mission-brief,
                    theory, publication, award, source, ruling
data/vocab/         continuities.yaml, statuses.yaml
data/records/       the library itself: <type>/<id>.yaml (+ optional <id>.md article)
tests/invalid/      records that must fail validation
design/             tokens.json (source), tokens.css (built), preview.html
tools/              validate.py, build_tokens.py
```

## Sample records

Real canon samples: Gary Mitchell, James T. Kirk, Human, Vulcan, USS Enterprise, Sol system, the 2265 barrier crossing, the Starfleet Citation for Conspicuous Gallantry, and their sources.

Shape-only samples, marked `placeholder: true`: the Carrington divergence and ruling for Gary Mitchell, a mission brief, a theory and a publication. They show the structure; the real content migrates from the Star Trek Fanfiction project in Phase 1.

Values marked **[Guess]** in the files (STA attribute bonuses and ship scale from memory, licence names, the ruling date) must be checked before anything relies on them.

## Open questions

- **Memory Alpha licence**: the outline says CC BY-NC 4.0; confirm on its copyright page, then set `verified: true` on the wiki sources.
- **Memory Beta licence**: check before any import (Phase 3).
- **Stack**: see doc 04.
- Carrington's earliest divergence point from Prime.
- One LCARS era style or several; TOS palette.
- Whether `apocrypha-general` should be split into per-line branches.
- Hosting machine; import scope; Kanka alongside.

## Licences and attribution

Memory Alpha and Memory Beta content is used non-commercially with attribution (site name + page link on every imported fact, revision ids kept). STA book content is page references and our own summaries only. Fonts are SIL OFL. No franchise logos. Star Trek and related marks belong to their owners; this is a private, non-commercial fan reference.
