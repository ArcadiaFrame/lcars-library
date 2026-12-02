// End-to-end check of the players view against a RUNNING app:
//   npm run dev   (or npm start)   then   npm run check:players
// For every record with GM-only content, fetch its page as a player and fail if
// any GM-only fact claim, GM-only nested text or GM-only record id shows up
// anywhere in the HTML (including the page data SvelteKit embeds), the record API
// or the research dossier for its title.
// build_index.py --selftest checks the database; this checks the app on top of it.
import { DatabaseSync } from 'node:sqlite';
import { join } from 'node:path';

const BASE = process.env.BASE_URL ?? 'http://localhost:5173';
const db = new DatabaseSync(process.env.LIBRARY_DB ?? join(process.cwd(), '..', 'build', 'library.sqlite'), { readOnly: true });
const HIDDEN = new Set(['gm', 'characters']);

function gmStrings(node, inherited, out) {
  if (Array.isArray(node)) node.forEach((n) => gmStrings(n, inherited, out));
  else if (node && typeof node === 'object') {
    const lv = node.tags?.visibility?.level ?? inherited;
    for (const [k, v] of Object.entries(node)) {
      if (k === 'tags') continue;
      if (HIDDEN.has(lv) && typeof v === 'string' && v.length > 25 && !/^[a-z-]+\.[a-z0-9-]+/.test(v)) out.add(v);
      gmStrings(v, lv, out);
    }
  }
}

const gmOnly = db.prepare('SELECT id FROM records WHERE json_players IS NULL').all().map((r) => r.id);
const rows = db.prepare('SELECT id, json_gm, json_players FROM records WHERE has_gm_content = 1 AND json_players IS NOT NULL').all();
const headers = { cookie: 'lcars_view=players' };
let failures = 0;

for (const r of rows) {
  const rec = JSON.parse(r.json_gm);
  const players = r.json_players;
  const secrets = new Set();
  gmStrings(rec, rec.tags.visibility.level, secrets);
  // A string that the players copy legitimately also holds (e.g. repeated text) is not a secret.
  for (const s of [...secrets]) if (players.includes(JSON.stringify(s).slice(1, -1))) secrets.delete(s);
  // The page as a player, and the same record from the API as a player.
  const html = (await (await fetch(`${BASE}/library/${r.id}`, { headers })).text())
    + (await (await fetch(`${BASE}/api/v1/records/${r.id}`, { headers: { 'x-lcars-view': 'players' } })).text())
    // The research dossier for this record's title, as a player (JSON carries the markdown too).
    + (await (await fetch(`${BASE}/api/v1/research?view=players&limit=5&q=${encodeURIComponent(rec.title)}`)).text());
  const plain = html.replace(/\\"/g, '"').replace(/&#39;/g, "'").replace(/&quot;/g, '"').replace(/&amp;/g, '&');
  for (const s of secrets) {
    if (plain.includes(s)) { failures++; console.log(`LEAK ${r.id}: "${s.slice(0, 70)}…"`); }
  }
  for (const id of gmOnly) {
    if (html.includes(`/library/${id}"`) || html.includes(`"${id}"`) || html.includes(`"${id}#`)) { failures++; console.log(`LEAK ${r.id}: names GM-only ${id}`); }
  }
}
for (const id of gmOnly.slice(0, 40)) {
  const res = await fetch(`${BASE}/library/${id}`, { headers });
  if (res.status !== 404) { failures++; console.log(`LEAK ${id}: GM-only record served to players (${res.status})`); }
  const api = await fetch(`${BASE}/api/v1/records/${id}?view=players`);
  if (api.status !== 404) { failures++; console.log(`LEAK ${id}: GM-only record served by the API to players (${api.status})`); }
}
const list = await (await fetch(`${BASE}/library?type=${['ruling', 'theory', 'publication'].join('&type=')}`, { headers })).text()
  + await (await fetch(`${BASE}/api/v1/records?view=players&page_size=200&type=ruling,theory,publication,mission-brief,organization,event,ship,category`)).text()
  + await (await fetch(`${BASE}/api/v1/tree?view=players`)).text();
for (const id of gmOnly) if (list.includes(`/library/${id}"`) || list.includes(`"${id}"`)) { failures++; console.log(`LEAK browse/API lists GM-only ${id}`); }

console.log(`players view: ${rows.length} pages with GM-only content checked, ${Math.min(40, gmOnly.length)} GM-only records probed: ${failures ? failures + ' leaks' : 'no leaks'}`);
process.exit(failures ? 1 : 0);
