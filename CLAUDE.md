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
