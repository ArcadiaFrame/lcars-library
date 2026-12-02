import type { RequestHandler } from './$types';
import { fail, ok } from '$lib/server/api';
import { writeGuard } from '$lib/server/guard';
import { runTool } from '$lib/server/workspace';

// Create: { record: {type, title, summary?, data?, tags?, relations?, ...}, body?: markdown }
export const POST: RequestHandler = async (event) => {
  const denied = writeGuard(event);
  if (denied) return denied;
  const p = await event.request.json().catch(() => null);
  if (!p?.record) return fail(400, 'Send { "record": { "type": ..., "title": ... }, "body": "..." }');
  const { id: _ignored, ...record } = p.record;
  const r = await runTool('save', { record: p.id ? { ...record, id: p.id } : record, body: p.body ?? null });
  return r.ok ? ok(r) : fail(422, [r.error, ...(r.problems ?? [])].filter(Boolean).join('\n'));
};
