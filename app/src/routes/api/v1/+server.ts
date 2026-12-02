import type { RequestHandler } from './$types';
import { meta, typeCounts } from '$lib/server/db';
import { API_VERSION, ok } from '$lib/server/api';
import pkg from '../../../../package.json';

export const GET: RequestHandler = async ({ locals }) => {
  const m = meta();
  return ok({
    name: 'LCARS Library',
    api_version: API_VERSION,
    server_version: pkg.version,
    view: locals.prefs.view,
    view_locked: locals.prefs.viewLocked,
    index: { built_at: m.built_at, commit: m.commit },
    counts: Object.fromEntries(typeCounts(locals.prefs.view).map((r: any) => [r.type, r.n])),
    endpoints: {
      vocab: '/api/v1/vocab',
      records: '/api/v1/records?q=&type=&status=&continuity=&source_kind=&era=&category=&from=&to=&sort=&page=&page_size=',
      record: '/api/v1/records/{id}?lens=omega-001',
      search: '/api/v1/search?q=',
      resolve: '/api/v1/resolve?title=',
      tree: '/api/v1/tree?kind=places|organizations|categories'
    },
    docs: 'docs/spec/09-api-and-clients.md'
  });
};
