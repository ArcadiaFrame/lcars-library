// Read-only access to build/library.sqlite (built by tools/build_index.py).
// Uses node:sqlite, built into Node 22.13+, so there is nothing native to compile
// on Windows. Every query takes the view ("gm" | "players") and only ever reads
// the players columns/rows in the players view: that is where visibility is enforced.
import { DatabaseSync } from 'node:sqlite';
import { existsSync, statSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { env } from 'node:process';
import type { View } from '$lib/types';

export function repoRoot(): string {
  if (env.LCARS_ROOT) return resolve(env.LCARS_ROOT);
  let dir = process.cwd();
  for (let i = 0; i < 6; i++) {
    if (existsSync(join(dir, 'data', 'records'))) return dir;
    dir = dirname(dir);
  }
  throw new Error('Could not find the repo root (a folder with data/records). Set LCARS_ROOT.');
}

const dbPath = () => (env.LIBRARY_DB ? resolve(env.LIBRARY_DB) : join(repoRoot(), 'build', 'library.sqlite'));

let cached: { db: DatabaseSync; mtime: number; path: string } | null = null;

/** The open database; reopened automatically after tools/build_index.py replaces the file. */
export function db(): DatabaseSync {
  const path = dbPath();
  if (!existsSync(path)) {
    throw new Error(`No index at ${path}. Run "npm run index" (or python tools/build_index.py) first.`);
  }
  const mtime = statSync(path).mtimeMs;
  if (!cached || cached.mtime !== mtime || cached.path !== path) {
    cached?.db.close();
    cached = { db: new DatabaseSync(path, { readOnly: true }), mtime, path };
    metaCache = null;
  }
  return cached.db;
}

type Row = Record<string, any>;
const all = (sql: string, ...p: any[]) => db().prepare(sql).all(...p) as Row[];
const one = (sql: string, ...p: any[]) => db().prepare(sql).get(...p) as Row | undefined;
const pl = (view: View) => (view === 'players' ? 1 : 0);

// ---------------------------------------------------------------- vocab / meta
export interface Meta {
  statuses: { id: string; label: string; meaning: string }[];
  continuities: { id: string; name: string; short?: string; description?: string; is_home?: boolean }[];
  eras: { id: string; name: string; from: number; to: number; decade?: boolean; lcars_style?: string }[];
  views: Record<string, any>;
  disambiguation: Record<string, string>;
  source_kinds: string[];
  built_at: string;
  commit: string;
}
let metaCache: Meta | null = null;
export function meta(): Meta {
  db();
  if (metaCache) return metaCache;
  const m: Row = {};
  for (const r of all('SELECT key, value FROM meta')) m[r.key] = r.value;
  const j = (k: string) => JSON.parse(m[k] ?? 'null');
  metaCache = {
    statuses: j('statuses'), continuities: j('continuities'), eras: j('eras'), views: j('views'),
    disambiguation: j('disambiguation'), source_kinds: j('source_kinds'),
    built_at: m.built_at, commit: m.commit
  };
  return metaCache;
}

// ---------------------------------------------------------------- records
export interface Summary {
  id: string; type: string; title: string; summary: string | null; status: string;
  visibility: string; placeholder: boolean; year_from: number | null; year_to: number | null;
  has_gm_content: boolean;
}
const SUMMARY_COLS = 'r.id, r.type, r.title, r.summary, r.status, r.visibility, r.placeholder, r.year_from, r.year_to, r.has_gm_content';
// Pick fields explicitly: a row may also carry json_gm / article_gm, which must never reach a page by accident.
const toSummary = (r: Row): Summary => ({
  id: r.id, type: r.type, title: r.title, summary: r.summary, status: r.status, visibility: r.visibility,
  placeholder: !!r.placeholder, year_from: r.year_from, year_to: r.year_to, has_gm_content: !!r.has_gm_content
});
const visibleClause = (view: View, alias = 'r') => (view === 'players' ? `${alias}.json_players IS NOT NULL` : '1');

export function getRecord(id: string, view: View) {
  const r = one(`SELECT ${SUMMARY_COLS}, r.path, r.json_gm, r.json_players, r.article_gm, r.article_players
                 FROM records r WHERE r.id = ?`, id);
  if (!r) return null;
  const json = view === 'players' ? r.json_players : r.json_gm;
  if (json == null) return null; // GM-only record: in the players view it does not exist
  return {
    summary: toSummary(r),
    path: r.path as string,
    record: JSON.parse(json),
    article: (view === 'players' ? r.article_players : r.article_gm) as string | null
  };
}

/** id -> {title, type, status} for the ids the view may see; hidden ids are simply missing. */
export function titles(ids: Iterable<string>, view: View): Map<string, { title: string; type: string; status: string }> {
  const list = [...new Set(ids)];
  const out = new Map();
  for (let i = 0; i < list.length; i += 400) {
    const chunk = list.slice(i, i + 400);
    const rows = all(`SELECT id, title, type, status FROM records r WHERE ${visibleClause(view)} AND id IN (${chunk.map(() => '?').join(',')})`, ...chunk);
    for (const r of rows) out.set(r.id, { title: r.title, type: r.type, status: r.status });
  }
  return out;
}

export function backlinks(id: string, view: View): Summary[] {
  return all(`SELECT ${SUMMARY_COLS} FROM links l JOIN records r ON r.id = l.src
              WHERE l.dst = ? AND (l.players = 1 OR ? = 0) AND ${visibleClause(view)}
              ORDER BY r.type, r.sort_title`, id, pl(view)).map(toSummary);
}

export function incomingRelations(id: string, view: View) {
  return all(`SELECT rel.src, rel.type, rel.role, rel.note, rel.status, r.title AS src_title, r.type AS src_type
              FROM relations rel JOIN records r ON r.id = rel.src
              WHERE rel.dst = ? AND (rel.players = 1 OR ? = 0) AND ${visibleClause(view)}
              ORDER BY rel.type, r.sort_title`, id, pl(view));
}

export function pendingImports(id: string, view: View): string[] {
  return all(`SELECT p.import_id FROM pending_imports p JOIN records r ON r.id = p.import_id
              WHERE p.record_id = ? AND ${visibleClause(view)}`, id).map((r) => r.import_id);
}

export function categoryMembers(id: string, view: View): Summary[] {
  return all(`SELECT ${SUMMARY_COLS} FROM facet f JOIN records r ON r.id = f.record_id
              WHERE f.kind = 'category' AND f.value = ? AND (f.players = 1 OR ? = 0) AND ${visibleClause(view)}
              ORDER BY r.sort_title`, id, pl(view)).map(toSummary);
}

export function recordFacets(id: string, kind: string, view: View): string[] {
  return all(`SELECT value FROM facet WHERE record_id = ? AND kind = ? AND (players = 1 OR ? = 0) ORDER BY value`,
    id, kind, pl(view)).map((r) => r.value);
}

// ---------------------------------------------------------------- nesting (Kanka)
export interface TreeEdge { child: string; parent: string; via: string }
export function treeEdges(view: View): TreeEdge[] {
  return all(`SELECT t.child, t.parent, t.via FROM tree t
              JOIN records c ON c.id = t.child JOIN records p ON p.id = t.parent
              WHERE (t.players = 1 OR ? = 0) AND ${visibleClause(view, 'c')} AND ${visibleClause(view, 'p')}`, pl(view)) as TreeEdge[];
}
export function parentsOf(id: string, view: View) {
  return treeEdges(view).filter((e) => e.child === id);
}
export function childrenOf(id: string, view: View): Summary[] {
  const kids = treeEdges(view).filter((e) => e.parent === id).map((e) => e.child);
  if (!kids.length) return [];
  return all(`SELECT ${SUMMARY_COLS} FROM records r WHERE id IN (${kids.map(() => '?').join(',')}) ORDER BY r.type, r.sort_title`, ...kids).map(toSummary);
}
export function recordsOfTypes(types: string[], view: View): (Summary & { location: string | null })[] {
  return all(`SELECT ${SUMMARY_COLS}, json_extract(${view === 'players' ? 'r.json_players' : 'r.json_gm'}, '$.data.location') AS location
              FROM records r WHERE r.type IN (${types.map(() => '?').join(',')}) AND ${visibleClause(view)}
              ORDER BY r.sort_title`, ...types).map((r) => ({ ...toSummary(r), location: r.location ?? null }));
}

// ---------------------------------------------------------------- browse + filter (5e.tools)
export interface Filters {
  q?: string;
  type?: string[]; status?: string[]; continuity?: string[]; source_kind?: string[];
  era?: string[]; category?: string[];
  from?: number; to?: number;
  sort?: 'title' | 'year' | 'type';
  page?: number;
}
export const FACET_KINDS = ['type', 'status', 'continuity', 'source_kind', 'era', 'category'] as const;
export const DEFAULT_HIDDEN_TYPES = ['source', 'wiki-import'];
export const PAGE_SIZE = 60;

/** Builds WHERE for all filters except `skip` (so facet counts show what each option would add). */
function where(f: Filters, view: View, skip?: string) {
  const clauses: string[] = [visibleClause(view)];
  const params: any[] = [];
  const types = f.type?.length ? f.type : null;
  if (skip !== 'type') {
    if (types) { clauses.push(`r.type IN (${types.map(() => '?').join(',')})`); params.push(...types); }
    else { clauses.push(`r.type NOT IN (${DEFAULT_HIDDEN_TYPES.map(() => '?').join(',')})`); params.push(...DEFAULT_HIDDEN_TYPES); }
  }
  for (const kind of ['status', 'continuity', 'source_kind', 'era', 'category'] as const) {
    const vals = f[kind];
    if (!vals?.length || kind === skip) continue;
    // Within one facet: any of the ticked values (OR). Across facets: all (AND). Like 5e.tools.
    clauses.push(`r.id IN (SELECT record_id FROM facet WHERE kind = ? AND value IN (${vals.map(() => '?').join(',')}) AND (players = 1 OR ? = 0))`);
    params.push(kind, ...vals, pl(view));
  }
  if (skip !== 'years') {
    if (f.from != null) { clauses.push('r.year_to >= ?'); params.push(f.from); }
    if (f.to != null) { clauses.push('r.year_from <= ?'); params.push(f.to); }
  }
  if (f.q?.trim()) {
    const cols = view === 'players' ? '{title aliases summary body_players}' : '{title aliases summary body_gm}';
    clauses.push(`r.id IN (SELECT id FROM search WHERE search MATCH ?)`);
    params.push(`${cols}: ${ftsQuery(f.q)}`);
  }
  return { sql: clauses.join(' AND '), params };
}

/** User text -> safe FTS5 query: every word must match, last word as a prefix. */
export function ftsQuery(q: string): string {
  const words = q.normalize('NFKC').match(/[\p{L}\p{N}]+/gu) ?? [];
  if (!words.length) return '""';
  return words.map((w, i) => `"${w}"${i === words.length - 1 ? '*' : ''}`).join(' ');
}

export function browse(f: Filters, view: View, pageSize = PAGE_SIZE) {
  const w = where(f, view);
  const order = f.sort === 'year' ? 'r.year_from IS NULL, r.year_from, r.sort_title'
    : f.sort === 'type' ? 'r.type, r.sort_title' : 'r.sort_title';
  const total = one(`SELECT count(*) AS n FROM records r WHERE ${w.sql}`, ...w.params)!.n as number;
  const page = Math.max(1, f.page ?? 1);
  const rows = all(`SELECT ${SUMMARY_COLS} FROM records r WHERE ${w.sql} ORDER BY ${order} LIMIT ? OFFSET ?`,
    ...w.params, pageSize, (page - 1) * pageSize).map(toSummary);

  // Per-row chips: every continuity and status the record carries (in this view).
  const ids = rows.map((r) => r.id);
  const chips = new Map<string, { status: string[]; continuity: string[] }>();
  if (ids.length) {
    for (const r of all(`SELECT record_id, kind, value FROM facet WHERE kind IN ('status','continuity')
                         AND (players = 1 OR ? = 0) AND record_id IN (${ids.map(() => '?').join(',')})`, pl(view), ...ids)) {
      const c = chips.get(r.record_id) ?? { status: [], continuity: [] };
      (c as any)[r.kind].push(r.value);
      chips.set(r.record_id, c);
    }
  }

  // Facet counts.
  const counts: Record<string, Record<string, number>> = {};
  for (const kind of FACET_KINDS) {
    const w2 = where(f, view, kind);
    counts[kind] = {};
    const rows2 = kind === 'type'
      ? all(`SELECT r.type AS value, count(*) AS n FROM records r WHERE ${w2.sql} GROUP BY r.type`, ...w2.params)
      : all(`SELECT f.value, count(DISTINCT r.id) AS n FROM records r JOIN facet f ON f.record_id = r.id
             WHERE f.kind = ? AND (f.players = 1 OR ? = 0) AND ${w2.sql} GROUP BY f.value`, kind, pl(view), ...w2.params);
    for (const r of rows2) counts[kind][r.value] = r.n;
  }
  const yr = one(`SELECT min(year_from) AS lo, max(year_to) AS hi FROM records r WHERE ${visibleClause(view)}`)!;
  return {
    total, page, pageSize, counts, years: { lo: yr.lo as number, hi: yr.hi as number },
    rows: rows.map((r) => ({ ...r, chips: chips.get(r.id) ?? { status: [r.status], continuity: [] } }))
  };
}

/** Quick lookup for the search box and [[link]] resolution: titles and aliases first. */
export function quickFind(q: string, view: View, limit = 8): Summary[] {
  if (!q.trim()) return [];
  return all(`SELECT ${SUMMARY_COLS} FROM search s JOIN records r ON r.id = s.id
              WHERE search MATCH ? AND ${visibleClause(view)} AND r.type NOT IN ('wiki-import')
              ORDER BY bm25(search, 0, 10, 6, 2, 1, 1), r.sort_title LIMIT ?`,
    `{title aliases} : ${ftsQuery(q)}`, limit).map(toSummary);
}

export function typeCounts(view: View) {
  return all(`SELECT type, count(*) AS n FROM records r WHERE ${visibleClause(view)} GROUP BY type ORDER BY n DESC`);
}

export function statusCounts(view: View) {
  return all(`SELECT status, count(*) AS n FROM records r WHERE ${visibleClause(view)} AND r.type NOT IN ('source','wiki-import') GROUP BY status`);
}

/** Records that cite a source (any tags block, in this view). */
export function citedBy(sourceId: string, view: View): Summary[] {
  return all(`SELECT ${SUMMARY_COLS} FROM facet f JOIN records r ON r.id = f.record_id
              WHERE f.kind = 'source' AND f.value = ? AND (f.players = 1 OR ? = 0) AND ${visibleClause(view)}
                AND r.id != ? AND r.type != 'source'
              ORDER BY r.type, r.sort_title`, sourceId, pl(view), sourceId).map(toSummary);
}

/** Does the record exist at all (used to tell "hidden" from "missing" in the GM view only). */
export function exists(id: string): boolean {
  return !!one('SELECT 1 AS x FROM records WHERE id = ?', id);
}

/** Title or alias -> visible records, plus the disambiguation page if the term has one. */
export function resolveTitle(title: string, view: View) {
  const key = title.normalize('NFKC').toLocaleLowerCase();
  const matches = all(`SELECT DISTINCT ${SUMMARY_COLS} FROM aliases a JOIN records r ON r.id = a.record_id
                       WHERE a.alias = ? AND ${visibleClause(view)} ORDER BY r.sort_title`, key).map(toSummary);
  const dis = meta().disambiguation[key];
  const disambiguation = dis && titles([dis], view).has(dis) ? dis : null;
  return { matches, disambiguation };
}

export function isWorkspaceRecord(id: string): boolean {
  return !!one('SELECT workspace FROM records WHERE id = ?', id)?.workspace;
}

/** Recent workspace records, newest file first is not tracked, so by type then title. */
export function workspaceRecords(view: View): (Summary & { path: string })[] {
  return all(`SELECT ${SUMMARY_COLS}, r.path FROM records r WHERE r.workspace = 1 AND r.type != 'source' AND ${visibleClause(view)}
              ORDER BY r.type, r.sort_title`).map((r) => ({ ...toSummary(r), path: r.path }));
}

// ---------------------------------------------------------------- research (spec 10)
/** Full-text hits ranked by relevance, with a short snippet. Every word first; any word if that finds little. */
export function rankedSearch(q: string, view: View, limit = 8): (Summary & { snippet: string; rank: number })[] {
  const words = q.normalize('NFKC').match(/[\p{L}\p{N}]+/gu) ?? [];
  if (!words.length) return [];
  const body = view === 'players' ? 4 : 5;
  const cols = view === 'players' ? '{title aliases summary body_players}' : '{title aliases summary body_gm}';
  const run = (expr: string) => all(
    `SELECT ${SUMMARY_COLS}, snippet(search, ${body}, '«', '»', ' … ', 24) AS snip,
            bm25(search, 0, 10, 6, 3, 1, 1) AS rank
       FROM search s JOIN records r ON r.id = s.id
      WHERE search MATCH ? AND ${visibleClause(view)} AND r.type NOT IN ('wiki-import', 'source')
      ORDER BY rank LIMIT ?`, `${cols}: ${expr}`, limit);
  let rows = run(ftsQuery(q));
  if (rows.length < Math.min(3, limit) && words.length > 1) {
    const seen = new Set(rows.map((r) => r.id));
    const stop = new Set(['the', 'a', 'an', 'of', 'and', 'or', 'in', 'on', 'to', 'is', 'was', 'what', 'who', 'why', 'how', 'did', 'does', 'with', 'for']);
    const any = words.filter((w) => !stop.has(w.toLowerCase())).map((w) => `"${w}"*`).join(' OR ');
    if (any) rows = [...rows, ...run(any).filter((r) => !seen.has(r.id))].slice(0, limit);
  }
  return rows.map((r) => ({ ...toSummary(r), snippet: String(r.snip ?? ''), rank: Number(r.rank) }));
}

/** Records one step away from `id` (relations both ways and article links both ways), as the view may see them. */
export function neighbours(id: string, view: View): { id: string; via: string }[] {
  return all(
    `SELECT dst AS id, 'relation:' || type AS via FROM relations WHERE src = ? AND (players = 1 OR ? = 0)
     UNION SELECT src, 'relation-in:' || type FROM relations WHERE dst = ? AND (players = 1 OR ? = 0)
     UNION SELECT dst, 'link' FROM links WHERE src = ? AND (players = 1 OR ? = 0)
     UNION SELECT src, 'linked-from' FROM links WHERE dst = ? AND (players = 1 OR ? = 0)`,
    id, pl(view), id, pl(view), id, pl(view), id, pl(view)) as any;
}

export function summaries(ids: string[], view: View): Summary[] {
  if (!ids.length) return [];
  return all(`SELECT ${SUMMARY_COLS} FROM records r WHERE ${visibleClause(view)} AND r.id IN (${ids.map(() => '?').join(',')})`, ...ids).map(toSummary);
}
