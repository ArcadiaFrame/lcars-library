// Smoke test against a RUNNING library (LCARS_URL): lists the tools, runs a search,
// a research query and a note round trip (create, append, delete via the HTTP API).
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';

const env = { ...process.env, LCARS_URL: process.env.LCARS_URL ?? 'http://127.0.0.1:4173' };
const client = new Client({ name: 'lcars-mcp-test', version: '0.0.0' });
await client.connect(new StdioClientTransport({ command: process.execPath, args: ['server.mjs'], env }));
const call = async (name, args) => {
  const r = await client.callTool({ name, arguments: args });
  if (r.isError) throw new Error(`${name}: ${r.content[0].text}`);
  return r.content[0].text;
};
let fails = 0;
const check = (ok, what) => { console.log(`${ok ? 'ok  ' : 'FAIL'} ${what}`); if (!ok) fails++; };

const tools = (await client.listTools()).tools.map((t) => t.name);
check(tools.includes('library_research') && tools.includes('workspace_note'), `tools: ${tools.join(', ')}`);
check(JSON.parse(await call('library_search', { query: 'vulcan', type: ['planet'], limit: 5 })).results.length > 0, 'library_search finds a planet');
check((await call('library_research', { question: 'Gary Mitchell Delta Vega' })).includes('## Findings'), 'library_research returns a dossier');
check(JSON.parse(await call('library_get', { id: 'person.gary-mitchell' })).record.id === 'person.gary-mitchell', 'library_get');

const ws = JSON.parse(await call('workspace_list', {}));
if (ws.can_edit) {
  const made = JSON.parse(await call('workspace_note', { title: 'MCP smoke test note', body: 'About [[person.gary-mitchell|Gary]].', about: ['person.gary-mitchell'] }));
  check(made.ok && made.id === 'note.mcp-smoke-test-note', `workspace_note made ${made.id}`);
  const upd = JSON.parse(await call('workspace_update', { id: made.id, append: '## More\n\nAppended.' }));
  check(upd.ok, 'workspace_update appended');
  let refused = false;
  try { await call('workspace_update', { id: 'person.gary-mitchell', summary: 'changed' }); } catch (e) { refused = /library record/.test(e.message); }
  check(refused, 'library records are refused');
  const del = await fetch(`${env.LCARS_URL}/api/v1/workspace/records/${made.id}`, { method: 'DELETE', headers: { 'content-type': 'application/json', ...(env.LCARS_TOKEN ? { authorization: `Bearer ${env.LCARS_TOKEN}` } : {}) } });
  check(del.ok, 'cleaned up the test note');
} else console.log('skip writes: this connection cannot edit (set LCARS_TOKEN or run the library on localhost)');
await client.close();
process.exit(fails ? 1 : 0);
