# Working in lcars-library

- This repo is **private**. Never make it, or anything from it, public. Don't paste book text; page refs and our own summaries only.
- Files are the source of truth. Any DB or index is built from them and is git-ignored.
- Before committing, run `python tools/validate.py --selftest` and `python tools/build_tokens.py --check`. Both must pass.
- New record: `data/records/<type>/<id>.yaml`, file name = id. Record `tags` need all five tags; nested `tags` only what differs.
- Never change a canon fact to say what Carrington says. Add an `omega-001` fact with its own status and `supersedes`.
- adopted / adapted / not-in-carrington need a `ruling.*` record, and only Arcadia rules. Draft rulings as `placeholder: true` with a `suggestion`.
- Mark guesses `[Guess]` in notes and set `placeholder: true` on sample content.
- Edit `design/tokens.json`, then rebuild `design/tokens.css`; never hand-edit the CSS.
- Arcadia uses she/her.
- `archive/st-fanfiction/` is Arcadia's source material, verbatim: never edit it. Cite it through `source.doc-*` records (with a `section`).
- Visibility rule (Arcadia, Dec 1): on the page in written chapters = players; plans for unwritten chapters = gm.
- After adding records, run `python tools/build_catalog.py`.
- Wiki imports (`tools/import_wiki.py`) write only `data/wiki/`, `source.*` and `import.*` files; never let them edit entity records. Merge candidates by hand or in Phase 3. No full-wiki import without asking Arcadia. Never download wiki images.
- Wrong wiki match? Fix `data/vocab/wiki-titles.yaml`, not the import file.
- New records from wiki proposals come only from `tools/create_from_imports.py`, and only once Arcadia approves. Run `--refresh` after re-importing.
