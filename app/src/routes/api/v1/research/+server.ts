import type { RequestHandler } from './$types';
import { fail, intParam, ok } from '$lib/server/api';
import { research } from '$lib/server/research';

// Library-first research dossier (spec 10). ?q=words&limit=8&format=json|markdown
// The lens (?lens= or the cookie) decides which continuity's facts count as applied.
export const GET: RequestHandler = async ({ url, locals }) => {
  const q = (url.searchParams.get('q') ?? '').trim();
  if (!q) return fail(400, 'Ask something: ?q=words');
  const limit = Math.min(25, Math.max(1, intParam(url.searchParams, 'limit') ?? 8));
  const lens = url.searchParams.get('lens') ?? locals.prefs.lens;
  const d = research(q, locals.prefs.view, lens, limit);
  if (url.searchParams.get('format') === 'markdown')
    return new Response(d.markdown, { headers: { 'content-type': 'text/markdown; charset=utf-8' } });
  return ok(d);
};
