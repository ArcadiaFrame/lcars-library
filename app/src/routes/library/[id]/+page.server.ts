import { error } from '@sveltejs/kit';
import type { PageServerLoad } from './$types';
import { loadArticle } from '$lib/server/article';
import { canEdit } from '$lib/server/workspace';

export const load: PageServerLoad = async (event) => {
  const { params, locals } = event;
  const { view, lens } = locals.prefs;
  const a = loadArticle(params.id, view, lens);
  if (!a) error(404, view === 'players' ? 'No such record, or it is GM-only.' : 'No such record.');
  return { ...a, canEdit: a.workspace && locals.prefs.view === 'gm' && canEdit(event) };
};
