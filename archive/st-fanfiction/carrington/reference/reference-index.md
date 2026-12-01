# Carrington reference index: what to read, and which file wins

*Nov 19, 2026. One page to settle conflicts between the project docs. If two docs disagree, the one **higher** in §1 wins. If a doc lower down says something different, treat it as stale and flag it here (§5).*

---

## 1. Precedence (highest first)

| Rank | Source | Covers |
|---|---|---|
| 1 | **Arcadia's direct instructions in chat**, and the project memory `preferences.md` | Everything. Always wins. |
| 2 | **`writing-rules.md`** | House rules: chapter length, header, the lowercase log, banned refrains, Vulcan contractions, the Kirk test, *kon* = "It is named." |
| 3 | **The chapters themselves** (`chapters/chNN-*.md`), latest version | What happened. If a reference doc says a chapter did X and the chapter says Y, the chapter wins. Fix the reference doc. |
| 4 | **`retcons.md`** and **`re-edit-carry-forward.md`** | What changed and when (e.g., the mother → hypervigilance; Galtha → Halkans; no on-page "open to both" in Ch51). |
| 5 | **`ledger-ch55-onward.md`** + **`threads-and-contacts.md`** | Rolls, results and game state (Stress, Determination, Threat, Momentum). The ledger wins on anything from Ch55 on. |
| 6 | **Case studies** (`reference/kirk-case-study.md`, `spock-case-study.md`, `mccoy-case-study.md`) | Who the leads *are* and how they decide. These beat the profile and audits on characterization. |
| 7 | **`reference/canon-scene-studies.md`** and **`reference/body-language-guide.md`** | Scene rhythm and physical tells. The body guide's reserved tells ("goes still" = Spock; "jaw" = Jim in command or Spock in rage) win over older docs. |
| 8 | **`reference/crete-crew-case-studies.md`** | Supporting cast voice and body. Wins over `supporting-cast-audit-and-crew-cards.md` Part 1 and over the bios in `crete-manifest.md`. |
| 9 | **`crete-manifest.md`** | Ship stats, crew stats (STA 2e), command structure. Wins on *numbers* and *who holds what post*. |
| 10 | **`reference/character-profiles-kirk-spock-mccoy.md`** | The id/ego/superego layering (§0) and facts at 2254. Superseded on characterization by rank 6 where they disagree. |
| 11 | **`reference/dialogue-bank-kirk-spock-mccoy.md`** | Lines and budgets. Part F budgets stand unless `writing-rules.md` or the body guide says otherwise. Check the usage log before using a line. |
| 12 | **Audits** (`alan-characterization-audit.md`, `kirk-spock-characterization-audit.md`, `bones-characterization-audit.md`, `relationship-pacing-audit.md`, `repetition-audit.md`, `reference/supporting-cast-audit-and-crew-cards.md`) | **Snapshots** of the drift as it was on Nov 18–19. Their *rules* (§9 checklists) still apply; their *facts about chapters* may be out of date after the re-edit (e.g., the pacing audit still mentions "open to both"). |
| 13 | **`roadmap-2254-2266.md`**, **`next-chapters-plan.md`** | Plans. Not facts until written. |
| 14 | **`craft-notes.md`** (Carrington) | Background craft decisions. Most are folded into ranks 2 and 6–12. |
| 15 | **Species and biology** (`reference/vulcanoid-biology.md`, `reference/vulcanoid-species-bible.md`, `reference/vulcan-character-profiles.md`, `alan-abilities.md`, the xenology ledgers) | Lore. The xenology ledger dated latest wins over older ones. `alan-abilities.md` wins on what Alan can and can't do (no technopathy, no psychometry). |
| 16 | **`vulcan-conlang/`** | The language. **Inside Carrington, the *kon* gloss is "It is named,"** not the conlang docs' "Noted" (pending Arcadia's call on updating the conlang style guide). |
| 17 | **`polis-legacy/`**, **`reference/sta-*`** | Campaign bible and STA 2e rules. Rules win on mechanics; Carrington's chapters win on story. |
| — | **`alan-rada/`** (the Oct 25–29 folder) and the stray root `ch04-signal-to-noise.md` | **Legacy: the earlier Kelvin-timeline draft.** Superseded by Carrington (Prime/SNW, Omega-001). **Exceptions still in force:** `alan-rada/voice-guide-arcadia-alan.md` (Alan's cadence) and Arcadia's statements quoted from these files in newer docs. Don't take facts, ranks or cast roles from the rest (e.g., `kelvin-cast-and-academy.md` makes Spock a Kelvin commander-instructor, which Carrington doesn't use). |

---

## 2. Read before drafting a chapter (in this order)

1. `next-chapters-plan.md`: the current brief.
2. The last chapter in full, and the Ch-entry in `re-edit-carry-forward.md` and the ledger.
3. `writing-rules.md`.
4. **For each lead on the page:** their case study §pre-writing test, plus the body-language guide section.
5. **For the supporting cast on the page:** their card in `crete-crew-case-studies.md`.
6. **If a canon beat or rhythm is wanted:** the matching study in `canon-scene-studies.md`.
7. The dialogue bank's usage log, before taking a Part C line.

## 3. Which doc answers which question

| Question | Go to |
|---|---|
| Would Jim really do this? | `kirk-case-study.md` (decision engine, pre-writing test) |
| How does Spock show he's moved? | `spock-case-study.md`, body guide §2 (ear tips, recitation failing) |
| How does Bones say he cares? | `mccoy-case-study.md`, body guide §3 |
| What did canon Kirk/Spock/McCoy do in scene X? | `canon-scene-studies.md` |
| Is this physical tell overused? | Body guide §0 |
| What does Vance/Mensah/Kel/etc. want? | `crete-crew-case-studies.md` |
| Who's on the *Crete* and what are their stats? | `crete-manifest.md` |
| What's Alan's mess this chapter? | `alan-characterization-audit.md` §5 |
| What's in Alan's allergy list? | `writing-rules.md` / `bones-casebook.md` |
| Can Alan sense this? | `alan-abilities.md` |
| What's a Vulcan word for this? | `vulcan-conlang/docs/dictionary-*` (then render *kon* as "It is named") |
| What did the dice say? | `ledger-ch55-onward.md`, `threads-and-contacts.md` |
| What changed in the re-edit? | `retcons.md`, `re-edit-carry-forward.md` |
| How do Starfleet ranks address each other? | `reference/starfleet-speech-registers.md` |

---

## 4. Maintenance snippets

**Bank-line usage scan** (run in the working directory after each chapter; prints Part C lines that have six-word matches in any chapter):

```python
import re,glob
def norm(s): return " ".join(re.sub(r"[^a-z' ]"," ",s.lower().replace("’","'")).split())
chs={int(re.match(r"ch0?(\d+)",f).group(1)):norm(open(f).read().replace("*","")) for f in glob.glob("ch[0-9]*.md")}
for l in open("dialogue-bank-kirk-spock-mccoy.md"):
    m=re.match(r"^(\d+)\. (.*)",l)
    if not m: continue
    hit={}
    for q in re.findall(r'"([^"]+)"',l):
        w=norm(q).split()
        for k in range(len(w)-5):
            f=" ".join(w[k:k+6])
            for n,t in chs.items():
                if f in t: hit.setdefault(n,f)
    if hit: print(m.group(1),hit)
```

**Vulcan contractions:** `python3 analysis/vulcan_contractions.py ch*.md` (regex on quote plus speaker tag; check each hit by hand; it has false positives when a human speaks right after a Vulcan).

**Tell counts:** see the table in body guide §0; recount with `grep -ciE` across `ch*.md`.

---

## 5. Known conflicts and open questions (Nov 19)

| # | Conflict | Status |
|---|---|---|
| 1 | Conlang style guide glosses *kon* as "Noted"; Carrington uses "It is named." | **Settled by roll (13): keep both.** The conlang docs keep "Noted"; inside Carrington it's always "It is named." |
| 2 | Romulans and contractions. | **Settled by roll (18): Romulans contract freely.** |
| 3 | **Captain Sorel** (Ch5–13, Ch32; Section 31-adjacent) has a Vulcan name, Vulcan posture and a "smooth, trained" mind, but he uses contractions ("I'd ask you to reconsider," "You'll find…"). His species is never stated. | **Settled by roll (16): Vulcan.** Ch5 now says so; Ch5 and Ch7 contractions removed (`retcons.md`). |
| 4 | Canon Spock contracts in a few Part A bank lines. | Marked ⚠ in the bank (Nov 19). Carrington's Spock never contracts. |
| 5 | Profile said Jim confessed plainly in Ch54. | **Fixed Nov 19:** the confession is sideways, to the port, and the rain check is open. |
| 6 | `relationship-pacing-audit.md` mentions Spock's Ch51 "open to both." | **Historical.** It was removed from Ch51 in the re-edit (carry-forward, Ch52–55 checklist). Don't cite it. |
| 7 | Bank lines and the Alan audit said "Galtha." | **Fixed Nov 19:** now Halkans, or generalized where the dinner is past. |
| 8 | Ch55's log paraphrased Spock with a contraction ("i won't answer"). | **Fixed Nov 19:** "i will not answer." |
| 9 | Gary Mitchell's canon relationship to Kirk (student/instructor) differs from Carrington (same-cohort ensigns). | **Established fic divergence.** Keep. |
| 10 | Does Alan know TOS episode-level fates (Gary, Kelso, Piper)? His Trek memory is "fog only, never recall." | **Fog only** (profile §5). Dramatic irony is the reader's, not Alan's. |
| 11 | Does Alan ever sense Gary's esper potential? | **Settled by roll (13): once, faint, misread and filed.** He never connects it. |
| 12 | What does Alan owe Kel? | **Settled by roll (6): an Andorian word,** due in Ch58. Build it from canon roots; flag invented parts [Fic]. |
