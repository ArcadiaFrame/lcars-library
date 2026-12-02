import type { RequestHandler } from './$types';
import { quickFind } from '$lib/server/db';
import { intParam, ok } from '$lib/server/api';

export const GET: RequestHandler = async ({ url, locals }) => {
  const limit = Math.min(50, Math.max(1, intParam(url.searchParams, 'limit') ?? 10));
  return ok({ view: locals.prefs.view, results: quickFind(url.searchParams.get('q') ?? '', locals.prefs.view, limit) });
};
