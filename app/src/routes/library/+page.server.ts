import type { PageServerLoad } from './$types';
import { browse, meta, titles, type Filters } from '$lib/server/db';

const int = (v: string | null) => (v && /^-?\d{1,5}$/.test(v) ? Number(v) : undefined);

export const load: PageServerLoad = async ({ url, locals }) => {
  const view = locals.prefs.view;
  const sp = url.searchParams;
  const list = (k: string) => sp.getAll(k).flatMap((v) => v.split(',')).filter(Boolean);
  const f: Filters = {
    q: sp.get('q') ?? undefined,
    type: list('type'), status: list('status'), continuity: list('continuity'),
    source_kind: list('source_kind'), era: list('era'), category: list('category'),
    from: int(sp.get('from')), to: int(sp.get('to')),
    sort: (['title', 'year', 'type'] as const).find((s) => s === sp.get('sort')) ?? 'title',
    page: int(sp.get('page')) ?? 1
  };
  const result = browse(f, view);
  const m = meta();
  const catTitles = titles(Object.keys(result.counts.category ?? {}), view);
  return {
    filters: f,
    result,
    vocab: {
      statuses: m.statuses.map((s) => ({ id: s.id, label: s.label })),
      continuities: m.continuities.map((c) => ({ id: c.id, label: c.short ?? c.name })),
      eras: m.eras.map((e) => ({ id: e.id, label: e.name, decade: !!e.decade, from: e.from, to: e.to })),
      categories: [...catTitles].map(([id, t]) => ({ id, label: t.title })).sort((a, b) => a.label.localeCompare(b.label))
    }
  };
};
