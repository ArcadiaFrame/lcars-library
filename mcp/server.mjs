#!/usr/bin/env node
// MCP server for the LCARS library (spec 10). It is a thin client of the library's
// HTTP API, so it sees exactly what that API allows: the players view never gets
// GM-only data, and writes go only to the GM workspace through the same validated
// save path as the GM screen.
//
//   LCARS_URL    library address (default http://127.0.0.1:4173)
//   LCARS_VIEW   gm | players (default gm). A players server ignores gm.
//   LCARS_TOKEN  edit token, when the server sets LCARS_EDIT_TOKEN (not needed on localhost)
//
// Runs over stdio: add it to Claude Desktop, Claude Code or any MCP client.
import { McpServer } from '@modelcontextprotocol/sdk/server/mcp.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import { z } from 'zod';

const BASE = (process.env.LCARS_URL ?? 'http://127.0.0.1:4173').replace(/\/+$/, '');
const VIEW = process.env.LCARS_VIEW === 'players' ? 'players' : 'gm';
const TOKEN = process.env.LCARS_TOKEN ?? '';
// Statuses a writer (often a language model) may give: never Canon/Apocrypha, and
// never a ruling status; only Arcadia rules.
const WRITE_STATUSES = ['theory', 'proposed', 'open', 'carrington'];

async function api(path, { method = 'GET', body, text = false } = {}) {
  const headers = { 'x-lcars-view': VIEW, accept: text ? 'text/markdown' : 'application/json' };
  if (TOKEN) headers.authorization = `Bearer ${TOKEN}`;
  if (body !== undefined) headers['content-type'] = 'application/json';
  let res;
  try {
    res = await fetch(BASE + path, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) });
  } catch (e) {
    throw new Error(`Cannot reach the library at ${BASE} (${e.cause?.code ?? e.message}). Is it running? Set LCARS_URL.`);
  }
  const raw = await res.text();
  if (!res.ok) {
    let msg = raw;
    try { msg = JSON.parse(raw).error?.message ?? raw; } catch {}
    throw new Error(`${res.status}: ${msg}`);
  }
  return text ? raw : JSON.parse(raw);
}

const q = (o) => {
  const p = new URLSearchParams();
  for (const [k, v] of Object.entries(o)) if (v !== undefined && v !== null && v !== '') p.set(k, Array.isArray(v) ? v.join(',') : String(v));
  const s = p.toString();
  return s ? `?${s}` : '';
};
const out = (v) => ({ content: [{ type: 'text', text: typeof v === 'string' ? v : JSON.stringify(v, null, 2) }] });
const wrap = (fn) => async (args) => {
  try { return out(await fn(args)); }
  catch (e) { return { isError: true, content: [{ type: 'text', text: e.message }] }; }
};
const summary = (r) => ({ id: r.id, type: r.type, title: r.title, summary: r.summary, status: r.status, years: [r.year_from, r.year_to].filter((y) => y != null) });

const server = new McpServer({ name: 'lcars-library', version: '0.1.0' }, {
  instructions:
    'The LCARS library computer: Star Trek canon (Memory Alpha), apocrypha (Memory Beta), the Carrington continuity and a GM workspace, ' +
    'with every fact tagged by status, source, continuity, date range and visibility. Answer from the library first: call library_research ' +
    'for any question, then library_get for detail. Cite record ids. Keep continuities apart (a Carrington fact does not change canon). ' +
    'Anything you infer is a theory: save it with workspace_note (status theory or proposed). Never call your own inference canon.'
});

server.registerTool('library_research', {
  title: 'Research a question in the library',
  description: 'Library-first research dossier for a question or topic: matching records with summaries and snippets, their facts with ' +
    'status/continuity/sources, where continuities differ, open questions and theories, related records one step away, analytics, ' +
    'sources and a suggested outline. No language model or web is used. Start here.',
  inputSchema: {
    question: z.string().min(1).describe('Words or a question, e.g. "Gary Mitchell Delta Vega"'),
    limit: z.number().int().min(1).max(25).optional().describe('How many top records to read (default 8)'),
    lens: z.string().optional().describe('Continuity lens: omega-001 (Carrington, default), prime, kelvin, all, ...'),
    format: z.enum(['markdown', 'json']).optional().describe('markdown (default) or the full JSON dossier')
  }
}, wrap(async ({ question, limit, lens, format }) => {
  const path = `/api/v1/research${q({ q: question, limit, lens, format: format === 'json' ? undefined : 'markdown' })}`;
  return format === 'json' ? api(path) : api(path, { text: true });
}));

server.registerTool('library_search', {
  title: 'Search and filter records',
  description: 'Full-text search with filters, like the Library browser. Returns record summaries.',
  inputSchema: {
    query: z.string().optional().describe('Words to find (titles, aliases, summaries, articles)'),
    type: z.array(z.string()).optional().describe('Record types, e.g. person, planet, star-system, ship, event, note, session, quest, site'),
    status: z.array(z.string()).optional().describe('canon, apocrypha, adopted, adapted, not-in-carrington, carrington, theory, proposed, open'),
    continuity: z.array(z.string()).optional().describe('prime, kelvin, omega-001, ...'),
    from: z.number().int().optional().describe('Year from'),
    to: z.number().int().optional().describe('Year to'),
    limit: z.number().int().min(1).max(200).optional()
  }
}, wrap(async ({ query, type, status, continuity, from, to, limit }) => {
  const r = await api(`/api/v1/records${q({ q: query, type, status, continuity, from, to, page_size: limit ?? 25 })}`);
  return { total: r.total, results: r.records.map(summary) };
}));

server.registerTool('library_find', {
  title: 'Find records by title',
  description: 'Quick title/alias lookup (for turning a name into a record id).',
  inputSchema: { name: z.string().min(1), limit: z.number().int().min(1).max(50).optional() }
}, wrap(async ({ name, limit }) => (await api(`/api/v1/search${q({ q: name, limit })}`)).results.map(summary)));

server.registerTool('library_resolve', {
  title: 'Resolve an exact title',
  description: 'Which record(s) an exact title or alias names, as a [[wiki link]] would.',
  inputSchema: { title: z.string().min(1) }
}, wrap(({ title }) => api(`/api/v1/resolve${q({ title })}`)));

server.registerTool('library_get', {
  title: 'Read one record',
  description: 'One record in full: data, facts (with status, continuity and sources), relations, article markdown, backlinks.',
  inputSchema: {
    id: z.string().min(1).describe('Record id, e.g. person.gary-mitchell'),
    lens: z.string().optional().describe('Continuity lens for the effective data (default the server cookie, omega-001)')
  }
}, wrap(async ({ id, lens }) => {
  const r = await api(`/api/v1/records/${encodeURIComponent(id)}${q({ lens })}`);
  return {
    record: r.record, effective: r.effective, article: r.article?.markdown ?? null,
    relations: r.relations, backlinks: (r.backlinks ?? []).map(summary), categories: r.categories, tree: r.tree
  };
}));

server.registerTool('library_tree', {
  title: 'Nesting tree',
  description: 'Kanka-style nesting: places (region > system > planet > site), organizations, quests, categories.',
  inputSchema: { kind: z.enum(['places', 'organizations', 'quests', 'categories']).optional() }
}, wrap(({ kind }) => api(`/api/v1/tree${q({ kind })}`)));

server.registerTool('workspace_list', {
  title: 'List GM workspace entries',
  description: 'The GM workspace: notes, sessions, quests, sites and other entries made at the table, and whether this connection may edit.',
  inputSchema: {}
}, wrap(() => api('/api/v1/workspace')));

server.registerTool('workspace_note', {
  title: 'Save a note',
  description: 'Write a GM workspace note: research results, a theory, a writing idea, a session prep. Theory by default, GM only by ' +
    'default. Link records with [[id|text]] in the body and list them in about.',
  inputSchema: {
    title: z.string().min(1),
    body: z.string().describe('Markdown. Cite record ids; put spoilers in a "::: gm" block.'),
    summary: z.string().optional(),
    about: z.array(z.string()).optional().describe('Record ids this note is about'),
    kind: z.enum(['note', 'journal', 'idea', 'todo', 'handout']).optional(),
    status: z.enum(WRITE_STATUSES).optional().describe('theory (default), proposed, open or carrington'),
    continuity: z.array(z.string()).optional().describe('Default: the workspace default (the campaign)'),
    visibility: z.enum(['gm', 'players']).optional().describe('gm (default); players reveals it')
  }
}, wrap(async ({ title, body, summary: sum, about, kind, status, continuity, visibility }) => {
  const tags = { status: status ?? 'theory', visibility: { level: visibility ?? 'gm' } };
  if (continuity?.length) tags.continuity = continuity;
  const data = { kind: kind ?? 'note', written: new Date().toISOString().slice(0, 10) };
  if (about?.length) data.about = about;
  return api('/api/v1/workspace/records', { method: 'POST', body: { record: { type: 'note', title, summary: sum, tags, data }, body } });
}));

server.registerTool('workspace_create', {
  title: 'Create a workspace entry',
  description: 'Create any workspace entry (person, site, quest, session, planet, star-system, ship, organization, ...). The record ' +
    'is validated against the schema; a refusal lists what to fix.',
  inputSchema: {
    type: z.string().describe('Record type, e.g. person, site, quest, session, planet, star-system'),
    title: z.string().min(1),
    summary: z.string().optional(),
    data: z.record(z.string(), z.any()).optional().describe('Type-specific fields, e.g. {"located_in": "planet.vulcan", "kind": "starbase"}'),
    relations: z.array(z.object({ type: z.string(), target: z.string(), note: z.string().optional(), role: z.string().optional() })).optional(),
    body: z.string().optional().describe('Article markdown'),
    status: z.enum(WRITE_STATUSES).optional().describe('Default: the workspace default'),
    continuity: z.array(z.string()).optional(),
    visibility: z.enum(['gm', 'players']).optional()
  }
}, wrap(({ type, title, summary: sum, data, relations, body, status, continuity, visibility }) => {
  const tags = {};
  if (status) tags.status = status;
  if (continuity?.length) tags.continuity = continuity;
  if (visibility) tags.visibility = { level: visibility };
  return api('/api/v1/workspace/records', { method: 'POST', body: { record: { type, title, summary: sum, data: data ?? {}, relations, tags }, body: body ?? null } });
}));

server.registerTool('workspace_update', {
  title: 'Update a workspace entry',
  description: 'Small changes to a workspace entry: append to its article, add relations, change title/summary, or reveal/hide it. ' +
    'Library records cannot be changed here.',
  inputSchema: {
    id: z.string().min(1),
    append: z.string().optional().describe('Markdown added to the end of the article'),
    add_relations: z.array(z.object({ type: z.string(), target: z.string(), note: z.string().optional() })).optional(),
    title: z.string().optional(),
    summary: z.string().optional(),
    visibility: z.enum(['gm', 'players']).optional().describe('players = reveal to the players')
  }
}, wrap(({ id, ...patch }) => api(`/api/v1/workspace/records/${encodeURIComponent(id)}`, { method: 'PATCH', body: patch })));

await server.connect(new StdioServerTransport());
