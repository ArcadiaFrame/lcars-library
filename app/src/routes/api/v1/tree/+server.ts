import type { RequestHandler } from './$types';
import { buildTrees, TREES } from '$lib/server/tree';
import { fail, ok } from '$lib/server/api';

export const GET: RequestHandler = async ({ url, locals }) => {
  const kind = url.searchParams.get('kind') ?? undefined;
  if (kind && !TREES.some((t) => t.key === kind)) return fail(400, `kind must be one of ${TREES.map((t) => t.key).join(', ')}`);
  return ok({ view: locals.prefs.view, trees: buildTrees(locals.prefs.view, kind) });
};
