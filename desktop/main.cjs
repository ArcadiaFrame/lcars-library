// LCARS Library desktop app (spec 09).
// Two ways to run, chosen on first start and changeable from the menu:
//   local  - builds the index with this computer's Python, runs the Library server
//            inside the app (Electron's own Node) on 127.0.0.1, and shows it;
//   remote - shows a Library server elsewhere on the home network (e.g. Docker).
// The window only ever shows the Library; other links open in the normal browser.
const { app, BrowserWindow, Menu, dialog, ipcMain, shell } = require('electron');
const { spawn, spawnSync } = require('node:child_process');
const fs = require('node:fs');
const net = require('node:net');
const path = require('node:path');

const isWin = process.platform === 'win32';
const args = process.argv.slice(1);
const flag = (name) => args.includes(`--${name}`);
const opt = (name) => { const i = args.indexOf(`--${name}`); return i >= 0 ? args[i + 1] : undefined; };
const SMOKE = flag('smoke'); // CI: start locally, check the API answers, quit with 0/1

let win = null;
let server = null;       // child process running the Library server (local mode)
let serverUrl = null;
let reindexTimer = null;
let settings = {};

// ---------------------------------------------------------------- settings
const settingsFile = () => path.join(app.getPath('userData'), 'settings.json');
function loadSettings() {
  try { return JSON.parse(fs.readFileSync(settingsFile(), 'utf8')); } catch { return {}; }
}
function saveSettings(s) {
  fs.mkdirSync(path.dirname(settingsFile()), { recursive: true });
  fs.writeFileSync(settingsFile(), JSON.stringify(s, null, 2));
}

// ---------------------------------------------------------------- helpers
const isRepo = (dir) => !!dir && fs.existsSync(path.join(dir, 'data', 'records')) && fs.existsSync(path.join(dir, 'tools', 'build_index.py'));

/** The packaged app carries the server in resources/server; in development use ../app/build. */
function serverEntry() {
  const packed = path.join(process.resourcesPath || '', 'server', 'build', 'index.js');
  if (app.isPackaged && fs.existsSync(packed)) return packed;
  return path.join(__dirname, '..', 'app', 'build', 'index.js');
}

function findPython() {
  const candidates = isWin ? [['py', ['-3']], ['python', []], ['python3', []]] : [['python3', []], ['python', []]];
  for (const [cmd, pre] of candidates) {
    const r = spawnSync(cmd, [...pre, '-c', 'import yaml, jsonschema; print(1)'], { encoding: 'utf8', windowsHide: true });
    if (r.status === 0) return [cmd, pre];
  }
  return null;
}

function freePort(start) {
  return new Promise((resolve) => {
    const s = net.createServer();
    s.once('error', () => resolve(freePort(start + 1)));
    s.listen(start, '127.0.0.1', () => s.close(() => resolve(start)));
  });
}

async function waitFor(url, ms = 30000) {
  const end = Date.now() + ms;
  while (Date.now() < end) {
    try { const r = await fetch(url); if (r.ok) return await r.json(); } catch {}
    await new Promise((r) => setTimeout(r, 300));
  }
  throw new Error(`No answer from ${url}`);
}

function status(text, kind = 'info') {
  console.log(`[lcars] ${text}`);
  if (win && !win.isDestroyed() && win.webContents.getURL().startsWith('file:')) win.webContents.send('lcars:status', { text, kind });
}

// ---------------------------------------------------------------- local mode
function buildIndex(repo, python) {
  return new Promise((resolve, reject) => {
    const [cmd, pre] = python;
    const p = spawn(cmd, [...pre, path.join(repo, 'tools', 'build_index.py')], { cwd: repo, windowsHide: true });
    let out = '';
    p.stdout.on('data', (d) => (out += d));
    p.stderr.on('data', (d) => (out += d));
    p.on('error', reject);
    p.on('close', (code) => (code === 0 ? resolve(out.trim()) : reject(new Error(out.trim() || `build_index.py exited ${code}`))));
  });
}

function newestMtime(dir) {
  let newest = 0;
  if (!fs.existsSync(dir)) return newest;
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    newest = Math.max(newest, e.isDirectory() ? newestMtime(p) : fs.statSync(p).mtimeMs);
  }
  return newest;
}

async function startLocal(s) {
  if (!isRepo(s.repo)) throw new Error(`Not an lcars-library folder: ${s.repo}`);
  const entry = serverEntry();
  if (!fs.existsSync(entry)) throw new Error(`The Library server is missing (${entry}). In development, run "npm run build" in app/ first.`);
  status('Looking for Python…');
  const python = findPython();
  if (!python) throw new Error('Python 3 with PyYAML and jsonschema is needed to build the index. Install Python, then run: pip install -r requirements.txt');
  status('Building the index from the records…');
  status(await buildIndex(s.repo, python));
  const db = path.join(s.repo, 'build', 'library.sqlite');

  const port = await freePort(Number(s.port) || 3210);
  status('Starting the Library server…');
  server = spawn(process.execPath, [entry], {
    env: {
      ...process.env, ELECTRON_RUN_AS_NODE: '1', NODE_NO_WARNINGS: '1',
      PORT: String(port), HOST: '127.0.0.1', LIBRARY_DB: db, LCARS_ROOT: s.repo,
      // GM screen saves run tools/workspace.py with the same Python (HOST 127.0.0.1 = edit allowed).
      LCARS_PYTHON: [python[0], ...python[1]].join(' '),
      ...(s.players ? { LCARS_VIEW: 'players' } : {})
    },
    windowsHide: true
  });
  server.stdout.on('data', (d) => console.log(`[server] ${String(d).trim()}`));
  server.stderr.on('data', (d) => console.error(`[server] ${String(d).trim()}`));
  server.on('exit', (code) => { if (server) { server = null; if (!app.isQuitting) showSetup(`The Library server stopped (code ${code}).`); } });
  serverUrl = `http://127.0.0.1:${port}`;
  await waitFor(`${serverUrl}/api/v1`);

  // Rebuild after a git pull or an edit; the server reopens the new index by itself.
  clearInterval(reindexTimer);
  reindexTimer = setInterval(async () => {
    try {
      const built = fs.statSync(db).mtimeMs;
      if (Math.max(newestMtime(path.join(s.repo, 'data')), newestMtime(path.join(s.repo, 'campaign'))) > built) await buildIndex(s.repo, python);
    } catch (e) { console.error('[lcars] reindex failed:', e.message); }
  }, 30000);
  return serverUrl;
}

function stopLocal() {
  clearInterval(reindexTimer);
  const p = server;
  server = null;
  if (p && !p.killed) p.kill();
}

// ---------------------------------------------------------------- remote mode
async function startRemote(s) {
  const url = String(s.url || '').trim().replace(/\/+$/, '');
  if (!/^https?:\/\/[^/]+/.test(url)) throw new Error('Give the full address, e.g. http://192.168.1.111:3000');
  status(`Connecting to ${url}…`);
  const info = await waitFor(`${url}/api/v1`, 8000).catch(() => null);
  if (!info || info.name !== 'LCARS Library') throw new Error(`No LCARS Library answered at ${url}.`);
  serverUrl = url;
  return url;
}

// ---------------------------------------------------------------- window
async function connect(s) {
  stopLocal();
  serverUrl = null;
  const url = s.mode === 'remote' ? await startRemote(s) : await startLocal(s);
  settings = { ...s };
  saveSettings(settings);
  buildMenu();
  await win.loadURL(url);
  return url;
}

function showSetup(message) {
  buildMenu();
  win.loadFile(path.join(__dirname, 'ui', 'setup.html'), { query: message ? { message } : {} });
}

function createWindow() {
  win = new BrowserWindow({
    width: 1400, height: 900, minWidth: 380, minHeight: 500,
    backgroundColor: '#000000', title: 'LCARS Library', autoHideMenuBar: true,
    webPreferences: { preload: path.join(__dirname, 'preload.cjs'), contextIsolation: true, nodeIntegration: false, sandbox: true }
  });
  // Stay on the Library: anything else opens in the normal browser.
  const sameOrigin = (u) => { try { return serverUrl && new URL(u).origin === new URL(serverUrl).origin; } catch { return false; } };
  win.webContents.setWindowOpenHandler(({ url }) => { if (/^https?:/.test(url)) shell.openExternal(url); return { action: 'deny' }; });
  win.webContents.on('will-navigate', (e, url) => {
    if (url.startsWith('file:') || sameOrigin(url)) return;
    e.preventDefault();
    if (/^https?:/.test(url)) shell.openExternal(url);
  });
}

function buildMenu() {
  const local = settings.mode !== 'remote';
  Menu.setApplicationMenu(Menu.buildFromTemplate([
    { label: 'Library', submenu: [
      { label: 'Change connection…', click: () => { stopLocal(); serverUrl = null; showSetup(); } },
      { label: 'Players view only', type: 'checkbox', checked: !!settings.players, enabled: local && !!settings.mode,
        click: (item) => connect({ ...settings, players: item.checked }).catch((e) => showSetup(e.message)) },
      { label: 'Open in browser', enabled: !!serverUrl, click: () => shell.openExternal(serverUrl) },
      { type: 'separator' },
      { role: 'quit' }
    ] },
    { label: 'View', submenu: [
      { role: 'reload' }, { role: 'togglefullscreen' }, { type: 'separator' },
      { role: 'zoomIn' }, { role: 'zoomOut' }, { role: 'resetZoom' }, { type: 'separator' }, { role: 'toggleDevTools' }
    ] }
  ]));
}

// ---------------------------------------------------------------- setup page bridge
ipcMain.handle('lcars:get-settings', () => ({ ...settings, defaults: { repo: guessRepo() } }));
ipcMain.handle('lcars:choose-folder', async () => {
  const r = await dialog.showOpenDialog(win, { title: 'Choose your lcars-library folder', properties: ['openDirectory'] });
  if (r.canceled || !r.filePaths[0]) return null;
  return { path: r.filePaths[0], ok: isRepo(r.filePaths[0]) };
});
ipcMain.handle('lcars:connect', async (_e, s) => {
  try { await connect(s); return { ok: true }; } catch (e) { status(e.message, 'error'); return { ok: false, error: e.message }; }
});

function guessRepo() {
  // Running from inside a checkout (development, or the app folder copied into the repo).
  for (let d = path.resolve(__dirname, '..'); ; d = path.dirname(d)) {
    if (isRepo(d)) return d;
    if (path.dirname(d) === d) return '';
  }
}

// ---------------------------------------------------------------- lifecycle
if (!SMOKE && !app.requestSingleInstanceLock()) app.quit();
app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });
app.on('before-quit', () => { app.isQuitting = true; stopLocal(); });
app.on('window-all-closed', () => app.quit());

app.whenReady().then(async () => {
  settings = loadSettings();
  createWindow();
  if (SMOKE) {
    try {
      const url = await connect({ mode: 'local', repo: opt('repo') || guessRepo(), players: flag('players') });
      const info = await waitFor(`${url}/api/v1`);
      const page = await fetch(`${url}/library/person.gary-mitchell`);
      console.log(`[smoke] ok: view=${info.view}, ${Object.values(info.counts).reduce((a, b) => a + b, 0)} records, article ${page.status}, window ${win.webContents.getURL()}`);
      app.isQuitting = true; stopLocal(); app.exit(page.ok ? 0 : 1);
    } catch (e) { console.error('[smoke] failed:', e.message); app.isQuitting = true; stopLocal(); app.exit(1); }
    return;
  }
  if (settings.mode) connect(settings).catch((e) => showSetup(e.message));
  else showSetup();
});
