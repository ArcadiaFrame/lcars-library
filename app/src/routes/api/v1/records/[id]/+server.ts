import type { RequestHandler } from './$types';
import { getRecord } from '$lib/server/db';
import { loadArticle } from '$lib/server/article';
import { effective } from '$lib/effective';
import { fail, ok } from '$lib/server/api';

export const GET: RequestHandler = async ({ params, locals }) => {
  const { view, lens } = locals.prefs;
  const got = getRecord(params.id, view);
  const a = got && loadArticle(params.id, view, lens);
  // GM-only records answer exactly like missing ones in the players view.
  if (!got || !a) return fail(404, 'No such record.');
  const eff = effective(got.record, lens);
  return ok({
    view,
    lens,
    record: got.record,
    effective: { data: eff.data, applied: eff.applied, varies: [...eff.varies] },
    article: got.article ? { markdown: got.article, html: a.html } : null,
    infobox: a.infobox,
    facts: a.facts,
    relations: { outgoing: got.record.relations ?? [], incoming: a.incoming },
    backlinks: a.backlinks,
    categories: a.categories,
    eras: a.eras,
    tree: { breadcrumb: a.crumbs, parents: a.parents, children: a.children },
    members: a.members,
    cited_by: a.citedBy,
    pending_imports: a.pending,
    titles: a.titles,
    file: a.path
  });
};
