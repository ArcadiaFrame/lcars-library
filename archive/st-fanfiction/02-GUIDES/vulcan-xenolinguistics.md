# Guide: Vulcan xenolinguistics (the conlang)

*The `vulcan-conlang/` folder is the master copy from `github.com/ArcadiaFrame/UTP` (commit `284bb43`, Nov 18, 2026): 3,800 entries, 0 checker errors. Start with `vulcan-conlang/README.md`.*

## 1. What the language is

A historically layered family built from canon: **Proto-Vulcan (Tribal) → Classical and Ceremonial → Unified → Federation Standard Vulcan**, with **Romulan** splitting away at the Sundering (~4th century CE). Sound laws derive every form; a checker refuses duplicates, sound-alikes, bad shapes and era errors; every sentence in the docs renders from the dictionary.

## 2. Files and what they're for

| Need | File |
|---|---|
| Overview, grammar card, rules for AI assistants | `README.md` |
| Which words fit which era | `docs/timeline.md` |
| Spelling, punctuation, script and its direction | `docs/orthography.md` |
| Every ending, prefix and particle; hyphen vs. fusion | `docs/morphology.md` |
| How words are derived | `docs/word-building.md` |
| Full grammar | `docs/grammar.md` |
| Pronunciation | `docs/pronunciation.md` |
| Vulcan → English / English → Vulcan | `docs/dictionary-vulcan-english.md`, `docs/dictionary-english-vulcan.md` |
| Romulan-only words (every Vulcan entry also lists its Romulan form) | `docs/dictionary-romulan.md` |
| Ready-made lines in 29 scenes | `docs/phrasebook.md` |
| Melds and touch telepathy (channels, grades, acts, lost words) | `docs/telepathy.md` |
| Feeling in the grammar, and what Surak did to it | `docs/emotive.md` |
| Body, sex, insults, slang by register and era | `docs/registers.md` |
| Body, physiology, clinical medicine, pon farr, the healer's link | `docs/anatomy.md` |
| Hospitality, bonds, desert survival, Houses, martial schools | `docs/social-life.md` |
| Contemplative culture, Surakian sayings, the surveillance years | `docs/after-surak.md` |
| Story form and three tales | `docs/tales.md` |
| Voice by character, glossing, untranslatables | `docs/style-guide.md` |
| Lessons with answers | `docs/lessons.md` |
| Canon / novel / VLD / fandom audit | `analysis/audit-canon-fandom.md`, `analysis/respelled.csv` |
| Phase 1 analysis | `analysis/report.md` |
| **Structured data** | `lexicon/lexicon.csv` (built lexicon), `lexicon/meanings.csv` (build input), `lexicon/derivations.csv` (why compounds are built), `lexicon/changelog.md` |

Online companions (private claude.ai artifacts, listed in the README): the Design Bible (full grammar, culture, Romulan grammar), the Vuhlkansu Lab (glosser), the Vuhlkansu Course.

## 3. Grammar on one card

- **SOV**, evidential last: *Shelek tanfi sarlah-un ho.* "The ship came here (I saw it)."
- Question words first; yes/no by fronting the auxiliary or *kuth*.
- No "to be" in descriptions; *wim* for identity.
- Nouns: *-k'oo* plural, *-wizh* object (on the phrase's last word), *-fi* toward. Verbs: *-pil* ongoing, *-un* past, *ki'-* completed, *dungi* future.
- **Evidentials:** *ho* seen, *aukh* inferred, *k'en* reported, *tekh* known by touch. Standard requires one to state another's feeling.
- **Speech levels:** *-mush* honorific, *-fum* humble, *ihk-veh* "you (honored)", *suh* formal; none between t'hy'la.
- **Feeling by era:** Classical *Nash-veh skukh!* "I rage!" → Standard *Sik tok nash-veh kon.* "There is anger in me. Noted." (*kon* = "It is named," a fixed Carrington phrase.)
- **Romulan:** *-'nra* (up), *-ha* (down), copula *aihr-*, no evidentials; *hwil* = "not to be repeated."

## 4. Rules that carry into LCARS

- **The dictionary wins** over any guide; the repository wins over the project copy.
- **Never invent a word silently:** propose, label "proposed," and add through `meanings.csv`/`derivations.csv` + rebuild.
- **Screen spellings** for on-screen words (*kroykah*, *Kolinahr*, *sahrafel*, *-veh*); fandom words (VLD, Lorrah: *ashayam*, *k'diwa*, *taluhk*, *adun*) are variants with era and register.
- **Pending approval:** the sweet-rite forms in `reference/vulcanoid-species-bible.md` §14a; batch 24's eight proposed roots.
- **LANG-01 (Nov 18):** target ~12,000 entries, keeping derivation logic; anatomy and medicine complete.

## 5. In the story

- Alan's xenolinguistics: end-of-Term-5 focus; replacement talent at graduation (homebrewed, backup comms officer); the VSA seminar on words Surak tried to retire (*tviokh*, *zchliak*/*chekh*, *uhf-mok*) (`carrington/threads-and-contacts.md`).
- Speech registers in English dialogue: `carrington/reference/starfleet-speech-registers.md` (Vulcan contraction rules, Starfleet registers).
- Uhura as the one person who keeps up with him linguistically: `carrington/reference/rada-uhura-correspondence.md`.
- Language-as-protocol: the Iconian network and the Forge records are translation problems (`reference/iconian-gateway-network.md`; cosmology §3.7).

## 6. Import notes for the Linguistics add-on

`lexicon.csv` columns: `id, key, proto, vulcan, ceremonial, romulan, ipa, gloss, pos, field, kind, era, register, parts, attested_vulcan, attested_ceremonial, attested_romulan, source, status, exception, notes`. One row → one Lexeme record with forms per branch; map `source`/`status` to the LCARS status values (canon → Canon; novel/VLD/fandom → Apocrypha/Adopted; built/designed → Carrington), `era` to the Era records, and `parts` to typed "derived-from" relations. The UTP engine (rest of the repository) is the Universal Translator add-on.
