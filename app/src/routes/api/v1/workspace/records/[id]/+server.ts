import type { RequestHandler } from './$types';
import { getRecord } from '$lib/server/db';
import { fail, ok } from '$lib/server/api';
import { writeGuard } from '$lib/server/guard';
import { runTool } from '$lib/server/workspace';

function current(id: string) {
  const got = getRecord(id, 'gm');
  return got ? { record: got.record, body: got.article } : null;
}

// Replace: { record: {...}, body?: markdown|null }. Send a new record.id to rename.
export const PUT: RequestHandler = async (event) => {
  const denied = writeGuard(event);
  if (denied) return denied;
  const p = await event.request.json().catch(() => null);
  if (!p?.record) return fail(400, 'Send { "record": {...}, "body": "..." }');
  const r = await runTool('save', { record: { ...p.record, id: p.record.id ?? event.params.id }, body: p.body ?? null, replace: event.params.id });
  return r.ok ? ok(r) : fail(r.error?.includes('library record') ? 403 : 422, [r.error, ...(r.problems ?? [])].filter(Boolean).join('\n'));
};

// Small changes: { append?: markdown, add_relations?: [...], visibility?: "gm"|"players", summary?, title? }
export const PATCH: RequestHandler = async (event) => {
  const denied = writeGuard(event);
  if (denied) return denied;
  const cur = current(event.params.id);
  if (!cur) return fail(404, 'No such record.');
  const p = await event.request.json().catch(() => ({}));
  const rec = structuredClone(cur.record);
  if (p.title) rec.title = p.title;
  if (p.summary !== undefined) rec.summary = p.summary;
  if (p.visibility === 'gm' || p.visibility === 'players') rec.tags = { ...rec.tags, visibility: { level: p.visibility } };
  if (Array.isArray(p.add_relations)) rec.relations = [...(rec.relations ?? []), ...p.add_relations];
  const body = typeof p.append === 'string' && p.append.trim()
    ? `${(cur.body ?? '').replace(/^<!--[\s\S]*?-->\s*/, '').trimEnd()}\n\n${p.append.trim()}\n`.trimStart() : null;
  const r = await runTool('save', { record: rec, body, replace: event.params.id });
  return r.ok ? ok(r) : fail(r.error?.includes('library record') ? 403 : 422, [r.error, ...(r.problems ?? [])].filter(Boolean).join('\n'));
};

export const DELETE: RequestHandler = async (event) => {
  const denied = writeGuard(event);
  if (denied) return denied;
  const r = await runTool('delete', { id: event.params.id });
  return r.ok ? ok(r) : fail(r.error?.includes('library record') ? 403 : 404, r.error ?? 'Not deleted.');
};
