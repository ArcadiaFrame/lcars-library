# STA Captain's Log: Scrivener template

*Nov 25, 2026. Built for Scrivener 3 on Mac, Windows and iPad.*

## What it is

- **`STA Captain's Log.scriv`:** a blank STA 2e / Captain's Log campaign notebook. Turn it into a template with File › Save As Template.
- **`Polis Legacy - Carrington (STA).scriv`:** the same skeleton, with Polis Legacy (Gen 1) and *Carrington* Ch1–57 nested in.

## Binder

| Folder | Contents |
|---|---|
| Draft › Play Log | Missions in the STA Log script format: Launch, three acts, Debrief |
| Draft › Manuscript | The prose written from play |
| 00 Start Here | Read me, one-time setup, element cheat sheet |
| 01 Bridge | Current state, open threads, due list, session log |
| 02 Campaign Bible | Premise, tracks, timeline, species, house rules |
| 03 Personnel | Character documents |
| 04 Ships & Stations | Ship documents |
| 05 Ledger | Roll log, resource history, advancement, track shifts |
| 06 Rules Reference | The quick reference with errata flags and *Playing it solo* hints, plus Solo GM hints (`sta-template/sta-rules-quick-reference.md`) |
| 07 Roll Tables | **Book tables (fill-in):** 261 random tables from Captain's Log, Core, Tech Manual, Exploration Guide and 23rd Century, with dice ranges and pages; results copied in by hand from your own books. **Original tables:** support ship (`sta-template/original-tables-support-ship.md`); campaign project only: Polis Legacy (`sta-template/original-tables-polis-legacy.md`) |
| Template Sheets | Desktop (script mode), iPad (styles), Sheets, Prose |

## The STA Log script format

- **Fourteen elements:** Scene Heading, Action, Character, Parenthetical, Dialogue, Oracle, Roll, Outcome, Tracks, GM Note, Book Ref, Log Entry, Scene Close, Transition.
- **Desktop:** the user creates the script format once in Script Settings, from the table in *One-time setup*.
- **iPad:** the project ships fourteen paragraph styles with the same names.
- **Template text:** pre-formatted to the same spec, so it matches either way.

## What's built in, and what needs Scrivener

- **Built in:**
  - binder, labels (scene type), statuses, custom metadata (Stardate, Ship Day, Mission, Act, Delta, POV, Book Ref), keywords, section types
  - the 14 styles in `Files/styles.xml`
  - all documents and templates
- **Needs Scrivener once:**
  - the STA Log script format itself (no published file spec)
  - linking the iPad template text to the styles
  - File › Save As Template
- **Next step that removes the manual setup:** if Arcadia sends back the blank project after setup, the stored script format and style links can be read and baked into future builds.

## Rebuilding

- **Source:** `sta-template/tools/build_sta.py` + `sta_spec.py`, with Markdown sources in `src/`.
- **Writer:** reuses `carrington/tools/build_scriv.py`.
- **Command:** `python3 build_sta.py`. It writes both `.scriv` packages to `out/`.

## Rulings recorded here

- **CL Probable odds:** the example on CL p.187 says 1–18; the matrix on p.254 says 1–15. Use the matrix.
- **Treaty of Armens:** canon dates it 2255. Check which year Ch55's day 71 falls in.
