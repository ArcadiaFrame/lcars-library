# LCARS Library desktop app

An Electron app (Windows first). Double-click, and it either:

* **runs the Library on this computer** from your lcars-library folder: it builds the index with your Python, runs the Library server inside the app on `127.0.0.1` (only this computer can reach it) and rebuilds the index when records change; or
* **opens a Library server on your network**, such as the Docker one (`http://<server>:3000`, or `:3001` for the players copy).

The first start asks which; change it later with **Library › Change connection…**. **Library › Players view only** restarts the local server locked to the players view. F11 is full screen, for a PADD-style tablet or a second screen. Links to other websites open in your normal browser.

## Getting the .exe

Built on GitHub's Windows machines, so nothing needs building on the Surface: **Actions › desktop › Run workflow** (it also runs when `desktop/` changes or on a `desktop-v*` tag). When it finishes, download **lcars-library-windows** from the run: `LCARS Library Setup <version>.exe` (installer) and `LCARS-Library-<version>-portable.exe` (no install). Each run uses GitHub Actions minutes; Windows minutes count double on private repos.

Windows will warn that the app is from an unknown publisher (it isn't code-signed): **More info › Run anyway**.

"This computer" mode needs Python 3 with the library's packages: `pip install -r requirements.txt` in the lcars-library folder.

## Building it yourself

```sh
cd desktop
npm install
npm start              # development: uses ../app/build (run "npm run build" in app/ first)
npm run dist:win       # builds app/ and the Windows installer + portable exe into desktop/dist
npm run smoke -- --repo ..   # starts locally, checks the API, quits 0/1 (used by CI)
```
