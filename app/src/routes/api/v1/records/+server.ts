import type { RequestHandler } from './$types';
import { browse } from '$lib/server/db';
import { intParam, listParam, ok } from '$lib/server/api';

export const GET: RequestHandler = async ({ url, locals }) => {
  const sp = url.searchParams;
  const pageSize = Math.min(200, Math.max(1, intParam(sp, 'page_size') ?? 60));
  const r = browse({
    q: sp.get('q') ?? undefined,
    type: listParam(sp, 'type'), status: listParam(sp, 'status'), continuity: listParam(sp, 'continuity'),
    source_kind: listParam(sp, 'source_kind'), era: listParam(sp, 'era'), category: listParam(sp, 'category'),
    from: intParam(sp, 'from'), to: intParam(sp, 'to'),
    sort: (['title', 'year', 'type'] as const).find((s) => s === sp.get('sort')) ?? 'title',
    page: intParam(sp, 'page') ?? 1
  }, locals.prefs.view, pageSize);
  return ok({ view: locals.prefs.view, total: r.total, page: r.page, page_size: r.pageSize, records: r.rows, facets: r.counts, years: r.years });
};
