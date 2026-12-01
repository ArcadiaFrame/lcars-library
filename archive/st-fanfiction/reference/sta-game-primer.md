# STA Game Primer (Cretean timeline / Alan Rada)

A start-here guide for any new session: what each book is for, how we actually play, and where the campaign state lives. Page references are in `reference/sta-library-index.md`.

## Series title and recaps
The series is **Star Trek: Carrington**. Every "previously on" recap opens with that title, then covers events so far, where things stand (sheet, tracks, open leads, pending rolls), and the questions needed to continue.

## Where the books are
The rulebook PDFs were uploaded to one chat only. **They are not in this project's files**, and other chats cannot open them. The only book in project files is the Quadrant Map. A new session needs either the PDFs added to the project's files in claude.ai, or the relevant book re-uploaded to that chat. Most useful to add first: Core Rulebook, Captain's Log, Player's Guide 1e→2e conversion (cadet rules), Briefs 012 Starfleet Academy, 23rd Century Campaign Guide, 2e Errata.

## What each book is for
| Need | Book |
|---|---|
| Core rules, lifepath, talents, starship creation | Core Rulebook (2e) |
| Solo play: dice, oracle, random tables, log forms | Captain's Log + Supplemental |
| Cadet rules (junior/senior cadets, mentoring) | Player's Guide 1e→2e conversion, pp.8–10 |
| Academy missions 2250–54 | Briefs 012 Starfleet Academy |
| 2250s–2260s setting: Klingon War, Section 31, Pike, Daystrom, Khan | 23rd Century Campaign Guide; Discovery 2256–2258 Campaign Guide |
| Starships and spaceframes | Core ch.5; Utopia Planitia; Technical Manual |
| Department depth (talents, roles) | Command / Operations / Sciences Division + 1e→2e conversions |
| NPCs and adversaries | Allies and Adversaries; Gamemaster's Guide; Quadrant sourcebooks |
| Temporal agencies and jurisdiction | Briefs 201 Department of Temporal Investigations |
| Missions by era | Mission-sources table in the library index |
| Shackleton Expanse and Narendra Station | Shackleton Expanse Campaign Guide |
| TOS crew stats for calibration | Star Trek Player Characters 1e→2e |
| Rules fixes | 2e Errata |

## How we play (hybrid rules, revised after Chapter 17)
**Session loop.** Arcadia opens the scene and makes Alan's choices. Claude rolls in the open, states each result, sets scenes with fixed outs, resolves tasks, updates the trackers, and writes the scene as prose. One chat per term or arc keeps context from drifting.

**Story generation uses Captain's Log. Every task uses the 2e core rules.**
- Target number = Attribute + Department. Roll 2d20 (Momentum can buy up to 3 more dice before rolling).
- Each die at or under the target is a success. At or under the Department rating, with an applicable focus, it's a critical worth 2 successes.
- Difficulty runs 0–5. Extra successes become Momentum (pool cap 6). A 20 is a complication and adds Threat.
- Assists roll 1d20 and only count if the lead character gets at least one success.
- **Succeed at Cost** (core p.259): on a failure, the GM may offer success plus one automatic complication, in addition to any 20s. Use it sparingly.

**Set beats and open beats.** Before rolling, each beat is labeled.
- **Set beat:** Arcadia has already decided the outcome. No roll, or the dice only set the size of the cost.
- **Open beat:** the dice decide. This replaces the habit of rolling dictated outcomes and then patching them with Succeed at Cost.

**Resources, per the 2e core rules.**
- **Stress** recovers with rest: a breather recovers 4, a break recovers 8, and sleep clears it all. Long-term wear is recorded as Injuries or traits (Neural Burn, Regenerator Scarring), not as carried Stress.
- **Momentum** loses 1 at the end of every scene and can't be banked indefinitely. Spending 2 Momentum after a successful task removes 1 Stress.
- **Determination**: each session starts with at least 1. Using or challenging a Value earns more (cap 3). Spending it requires an applicable Value.
- **Threat** starts at 2 each term. At the end of each scene, roll d20. On a result at or under Threat, the universe acts: a parity roll picks Advantage (even) or Complication (odd), then the Captain's Log table (pp.268–269), and Threat drops by 2. Major NPCs (Brandt, the code-string operative) spend Threat to dodge consequences.

**Yes/No oracle** (d20, Yes on or under): Highly Probable 18, Probable 15, Somewhat Probable 12, 50/50 10, Somewhat Improbable 7, Improbable 5, Highly Improbable 2.

**Shift rolls.** A d6 at the start of each shared scene, from the Relationships tab: 1 old grievance, 2 misread, 3 shared crisis, 4 quiet moment, 5 third party pulls (roll the d8 ledger: Spock, the Admiral, Mitchell, Archer, Pike, Daystrom, Kel, Hollis), 6 revelation. Each has fixed outs.

**Book pass.** Before each chapter, pull at least one stat block, rule or spend from the relevant book (core, Allies and Adversaries, 23rd Century, Operations, Briefs) and name it in the rolls section.

**Advancement.**
- Junior cadet totals: 54 attributes, 14 departments, 4 focuses. Senior cadet: 55 / 15 / 5, with one Career Event.
- Once per adventure a mentor can grant +1 attribute (max 11), +1 department (max 4) or a focus.
- Academy briefs end with a new Value and a new focus.
- 2e milestones and character arcs (core ch.7) reward calling back to a Value used in an earlier adventure.
- Graduation makes him an Ensign on normal advancement.

**Sheets.** After each term, both character sheets (2e personnel file and Captain's Log sheet) are refilled and re-sent with the term in the filename.

## Campaign state lives in
- **Carrington chapters:** `carrington/chapters/chNN-*.md` (prose and logs only, no rolls).
- **Carrington craft notes:** `carrington/craft-notes.md`. Arcadia's standing corrections, canon service records, settled decisions. Read before writing.
- **The Hidden Lineages: Series Bible** (Claude Doc): history, genetics, the pattern stages, canon corroboration, artifacts, factions, multiverse. https://claude.ai/artifact/Q8nVH1DLVHdSC3pxiFYwXH
- **Alan Rada: Character Reference** (Claude Doc), with **Tracker** and **Relationships** tabs: build, Academy procedure, Cretean timeline arc, current tracks, contacts, leads and log. https://claude.ai/artifact/TxrxVneGj97BXvSg1xjCq3
- `reference/sta-library-index.md`: page numbers for everything above.

## Cretean timeline in one paragraph
Omega-001, the Cretean timeline, blends Prime, SNW and Kelvin. Alan Rada, a 30-year-old married man from 2026, is struck by a Carrington-class storm and held as a pattern until 2250, when Spock's heuristic repair algorithm rebuilds him at the San Francisco intake pad, biologically 18–19. He enters Kirk's Academy cohort (Kirk is 18 here, born 2232) and rooms with Kirk and McCoy. Both Alan and Kirk carry hidden pre-Surak Vulcan and Progenitor fragments. Graduates go to the Polis-class USS *Crete* (2254). Kirk moves to the *Farragut*; Alan becomes acting captain of the *Crete* in the crisis that destroys her, is confirmed with the Constitution-class USS *Pierce* in 2264, and runs a parallel five-year mission beside Kirk's *Enterprise*. The Kirk–Spock–Alan bond forms around 2267, before "Amok Time". Rada later becomes the admiral offered command of Narendra Station.
