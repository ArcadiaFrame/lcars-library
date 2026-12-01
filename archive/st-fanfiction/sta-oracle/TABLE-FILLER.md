# STA Table Filler (v1.1, 2026-11-26)

Fills every book table in the STA GM Oracle (oracle-tables.json) from Arcadia's own PDFs, locally. It also builds the species name lists for the crew manifest.

**Package:** STA-Table-Filler-v1.1.zip
- fill_tables.py, scan_tables.py, extract_species.py, check_fill.py
- oracle-tables.json v1.1: definitions only, no book text
- human-names.json: original data
- crew-manifest-spec.md
- launchers
- CHATGPT-BRIEF.md for Oracle v0.4.2

## Tested on her 54 PDFs (Poppler)
- 352 of 352 roll tables complete, 4,387 of 4,387 rows, including errata replacements (Tech p.62 and p.63 row 20, Torpedo Complications p.114).
- 62 species with sample names.
- 2 species-by-era tables: AQ p.80 and BQ p.79, with Enterprise, TOS and TNG columns.

## How it reads
- **Word positions** (pdftotext -bbox-layout, or PyMuPDF):
  - multi-line cells go to the number they're centred on
  - side-by-side tables, run-ons, headerless runs and right-hand halves are handled
  - stored `column_x` edges for multi-column tables
- **Paragraph tables** (`source.format: prose-entries`, e.g. DSC p.200 "ROLL OF 1 OR 2.").
- **Errata PDF:** "Result N … should read '…'" and "Change the '…' to the following" tables.
- **scan_tables.py** finds die tables in newly added books. Offsets come from printed page numbers, or from the contents page versus the bookmarks.
- **extract_species.py:**
  - name lists by label (Feminine/Masculine/Female names/Family/Clan/Surnames/Examples/Sample Names …)
  - attributed by "<SPECIES> NAMES:" or the species' defining "TRAIT: X." line

## Definitions
- **v1.0:** 340 original IDs kept; 3 retired with replaced_by; 7 added.
- **v1.1:**
  - 29 more tables: A&A, Ops and Sciences Division, CL p.294, CLS p.15, Expl p.69, SE p.18, DSC p.200
  - columns for Core p.267 and CL p.296
  - 54 books registered

## Still to do (see NEXT-SESSION-PLAN.md)
- Form-field maps for the 2e sheets: character, starship, Support File, Captain's Log forms.
- Character, ship and station builder.
- Glossary and index; SQLite library.
