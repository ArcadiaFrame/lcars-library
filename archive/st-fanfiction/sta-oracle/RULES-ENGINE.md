# STA GM Oracle: rules engine reference

*For the builder. Each rule is a summary in plain words with its page, checked against the PDFs and the STA 2e Errata (August 2026). The books' own text stays in the books: the app shows these summaries and page references, never book text. Printed pages first, PDF page in brackets. Offsets: Core +4, Captain's Log (CL) +6.*

**Flags:** ⚑ errata changes this · ⚠ the book contradicts itself (ruling given) · ✎ house rule (must be a switch, off by default unless noted).

---

## 0. Modes

The app runs in one of three modes, chosen per campaign and changeable per scene:

| Mode | Rolls | Momentum / Threat | Use for |
|---|---|---|---|
| **2e** (default) | Full 2e task rules (§1) | Group pool cap 6; GM Threat pool (§2–3) | Table play, and solo play wanting full rules |
| **Captain's Log** | CL tasks (§6) | Hold at most 1 Momentum and 1 Threat (§6) | Quick solo scenes |
| **Hybrid ✎** | 2e rolls, CL story tables and tracker | 2e pools, plus "universe's turn" (§8) | The owner's Polis Legacy solo campaign |

---

## 1. Task resolution (2e) — Core pp.253–259 [PDF 257–263]; flowchart p.257

**Inputs:** attribute (7–12), department (0–5), focus applies (yes/no), Difficulty (0–5, set *before* rolling), complication range (1–5), extra dice bought (0–3), assistants.

1. **Target number** = attribute + department.
2. **Dice pool:** 2d20, plus up to 3 bought dice (max 5d20). The 1st extra die costs 1, the 2nd 2 more, the 3rd 3 more (cumulative 1, 3, 6). Pay with Momentum, or by adding the same amount to Threat (pp.255, 260).
3. **Each die ≤ target** = 1 success. **Critical** (2 successes): with a focus, a die ≤ the department rating; without one, only a natural 1.
4. **Complications:** each die in the complication range is a complication. Range 1 = {20}; each step widens it downward, to a maximum of 5 = {16–20} (p.258).
5. **Result:** successes ≥ Difficulty = success. **Momentum generated = successes − Difficulty** (when successful).
6. **Difficulty 0** needs no roll, unless the player wants Momentum.
7. **Buy off a complication:** the GM may let the player add 2 to Threat to cancel it (p.258).
8. **Success at Cost** (p.259): if allowed, a failure becomes a success plus one automatic complication. No Momentum can be spent on it.

**Assistance** (p.255): the first assistant is free; each further one costs 1 Momentum or 1 Threat. Each assistant rolls 1d20 against their own target number (critical on their department with a focus). Their successes count only if the leader scores at least one. **The ship can assist:** Systems + Department.

**Opposed tasks** (p.256): the reactive side rolls first; its successes set the active side's Difficulty. Each factor in someone's favor or against them moves that Difficulty by 1. If the active side fails, the reactive side gains 1 Momentum per success short.

**Traits** (pp.250–252): a trait is a true fact. It can make a task possible or impossible, raise or lower Difficulty, or widen the complication range. Potent traits count more than once. ⚑ Traits are no longer called "negative."

**Display:** show each die with its value, success/critical/complication markers, the totals and the Momentum generated. Keep a roll log (time, character, target, focus, Difficulty, dice, result, spends).

---

## 2. Momentum — Core pp.259–261 [PDF 263–265]

- **Group pool, cap 6** (p.261). Momentum that won't fit is lost unless spent at once. Bonus Momentum can't be saved.
- **Ebb:** at the end of each scene, remove 1 from the pool (p.261). The app does this on "End scene."
- **No Momentum at the start of a mission.**
- **Immediate spends** can be paid in Threat instead, 1 for 1 (p.260).

**Spends** (table p.260), as buttons that deduct the cost:

| Spend | Cost | Notes |
|---|---|---|
| Create Opportunity | 1 / 2 / 3 per extra die | Immediate. Max 5d20 |
| Create a Trait | 2 | Must follow from the task just passed. Can also change, strengthen or remove a trait |
| Keep the Initiative | 2 | Immediate. One side can't do it twice in a row |
| Obtain Information | 1 per question | A true answer, not necessarily a complete one; refunded if there's nothing to learn |
| Reduce Time | 2 | Roughly halves the time; not in action scenes |
| Swift Action | 2 | An extra major action at +1 Difficulty. ⚑ The Quickstart calls it "Extra Major Action"; Core wording unchanged |
| Extra Minor Action | 1 | Each minor action once per turn |
| Extended task: +1 Impact | 2 | §5 |

---

## 3. Threat — Core pp.264–265, 323–328 [PDF 268–269, 327–332]

- **GM pool**, no cap in 2e.
- **Rises from:** players paying for spends with Threat, complications bought off (2 each), NPC actions, threatening circumstances, and the GM's own sources (p.325).
- **Spends** (table p.328): NPC dice, complications, reinforcements, environmental effects and narrative changes (p.326), Keep the Initiative for NPCs.
- The tracker shows the current Threat and a log of each change with its reason.

---

## 4. Determination, values, Stress

**Determination** — Core pp.261–263 [PDF 265–267]
- **Start each mission with 1; cap 3.** Excess is lost.
- **Spend only when a value or Directive supports the action** (p.262):
  - **Moment of Inspiration:** after the roll, reroll any number of d20s.
  - **Perfect Opportunity:** before the roll (after buying dice), one d20 counts as a 1.
  - **Special Technique:** gain one talent you qualify for, for the scene.
- **Gain** (pp.262–263):
  - **Challenge a value:** act against it, cross it out, gain 1. Rewrite it at the end of the mission (p.263; development p.166).
  - **Comply at a cost:** gain 1 and take a complication.
- **Directives** apply to the whole group for one mission. Starfleet's standing Directive is the Prime Directive.

**Stress:** a main character's maximum Stress equals **Fitness** (Core p.93). Species can change this; Vulcans use **Control** (p.113). Stress and fatigue: pp.277–278. ⚑ The character sheet's "Resistance" box is **Protection**.

---

## 5. Challenges and extended tasks

- **Challenges** (Core pp.268–270, 332–333): a problem broken into key tasks, some in order and some in any order. Timed challenges count intervals against a limit (p.333).
- **Extended tasks** (Core pp.271–273, 329–331):
  - **Progress track:** spaces to fill.
  - **Impact per success** = the department rating used. +1 Impact for 2 Momentum; −1 per complication; minus the task's Resistance, minimum 1.
  - **Breakthroughs** at set points on the track (example p.272). Consequences: p.331.
  - **1e conversion:** a 1e extended task becomes a track of 3–5 × Magnitude.

The app needs a track widget: spaces, Resistance, breakthrough markers, a time limit, and a log of each roll's Impact.

---

## 6. Captain's Log mode — CL v1.41, pp.187–197 [PDF 193–203]

- **Roll 2d20 against attribute + discipline** (pp.187–190):
  - **Success:** at least one die ≤ target.
  - **Both dice ≤ target:** success, plus Momentum.
  - **Failure:** both over.
  - **Any 20:** Threat. Two 20s still give only 1 Threat.
- **Difficulty is 1 or 2.** Difficulty 2 needs both dice to succeed (p.194).
- **Succeed at a cost** is allowed; roll Complication (p.269) or Threat Spend (p.278) for the cost.
- **Momentum and Threat are conditions, not pools** (p.192): hold at most 1 of each, starting at 0.
  - **Momentum:** reroll one d20 (you must keep the new result), add a story element or Advantage (matrix p.268), or cancel a Threat.
  - **Threat must be spent:** at once on a complication (or the Threat Spend matrix p.278), or as +1 Difficulty on the next task, after which it clears.
- **Values, Directives, focuses:** pp.195–197.
- **Mission Tracker** (pp.184–186): three acts of normally five scenes each (15 deltas, adjustable). When a scene ends: went well = filled delta; went badly = X. Mission success compares the two counts at the end.
- **Launching a mission** (pp.181–184, 226–230):
  1. Mission Type (p.257), then that type's matrix (pp.257–266).
  2. Incident and Theme (p.267).
  3. A d20: even = starting Advantage (p.268), odd = starting Complication (p.269).
  4. Type of Encounter (p.270), then its sub-matrix.
  5. People and places: Appendices II–IV (pp.281–316).
  6. The opening log.

  The app should offer this as a one-button "Launch mission" that rolls each step and shows the page references.
- **Converting between CL and 2e characters:** CL p.137.

---

## 7. The oracle — Yes/No Probability Matrix, CL p.254 [PDF 260]

Ask a question, pick the odds, roll a d20. **Yes** if the roll is at or under the threshold:

| Odds | Yes on |
|---|---|
| Highly Probable | 1–18 |
| Probable | 1–15 |
| Somewhat Probable | 1–12 |
| 50/50 | 1–10 |
| Somewhat Improbable | 1–7 |
| Improbable | 1–5 |
| Highly Improbable | 1–2 |

⚠ The example on CL p.187 gives Probable as 1–18; the matrix gives 1–15. **Use the matrix.**

✎ **Margin reading** (switch, on by default in solo): a yes on a 1 = "Yes, and…"; a yes within 2 of the line = "Yes, but…"; a no within 2 of the line = "No, but…"; a no on a 20 = "No, and…".

✎ **Oracle answers bind** (hybrid): no re-asking until the situation changes, except by spending Determination.

---

## 8. Hybrid house rules ✎ (switches)

- Every task uses 2e rules and Difficulty 0–5. Story generation, tables and the tracker come from Captain's Log.
- **Universe's turn:**
  - Each episode starts with 2 Threat.
  - At the end of every scene, roll a d20. If it's ≤ current Threat, the universe acts: a twist from the tables, and Threat drops by 2.
  - At Threat 10, roll on the Interventions table at once.
- Momentum cap 6, Determination cap 3; Determination is the only reroll for a failure or an oracle answer.
- Ship Power, torpedoes, shuttles, injuries and hull damage carry over until a repair or rest scene.
- **Difficulty when dropping to pure CL scenes:** 2e 0–2 → CL 1; 3+ → CL 2.

---

## 9. 1e material in 2e

- **Use the official Modiphius 1e-to-2e conversion document for each 1e book where one exists.** The owner has conversions for the Player's Guide, Gamemaster's Guide, the Division books and the Quadrant books. The app links each 1e table to its book's conversion.
- **Damage:** 1e uses challenge dice (d6: 1 = 1, 2 = 2, 3–4 = 0, 5–6 = 1 plus an Effect); 2e Core uses no challenge dice. A 1e result that deals challenge-dice damage needs the conversion's 2e value. **The dice roller offers d6 challenge dice only in a "1e reference" panel**, not in 2e tasks.
- **Extended tasks:** 1e → a 2e progress track of 3–5 × Magnitude.
- **Story results** (plot components, goals, menus, holodeck stories) work unchanged.
- Each 1e table carries `edition: "1e"` and a note; the app shows a small "1e" badge.

---

## 10. Errata

- **Rules-affecting errata** (August 2026) are in `errata.json`, one entry per change, with book, page, type and summary. The app shows a ⚑ marker on any rule, table or character field an entry touches, and the summary on hover.
- **Table-level errata are already in the dataset** (`errata` field):
  - Tech p.114: Torpedo Complications replaced in full.
  - Tech p.62 and p.63: result 20 replaced.
- The owner may add later errata to `errata.json` and the table set. The app must reload them without code changes.

---

## 11. Rolling on tables

- **`roll(tableId)`:** roll the table's die. Find the row whose range holds the result. Return the result, or `needsFill` with the page reference if the cell is still empty. **Never invent text for an empty cell.**
- **Multi-column tables** (`columns` set): roll once per column unless the table's note says otherwise. Results are stored as `"col1 | col2"`.
- **Reference tables** (`die: "ref"`, e.g. UP p.235 Hazard Table): look up by row label; don't roll.
- **Chains:** when a result names another table (e.g. a Mission Type naming its matrix), offer that table as the next roll.
- **The generator package** (ASTRA v0.2, `astra-generators.js`) already implements `roll`, `mission`, `starSystem`, `sector`, `anomaly`, `contact`, `hazard`, `exotic` and the oracle-free tables against this same table format. Reuse it.
