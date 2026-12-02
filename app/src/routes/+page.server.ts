import type { PageServerLoad } from './$types';
import { statusCounts, typeCounts, meta } from '$lib/server/db';

export const load: PageServerLoad = async ({ locals }) => {
  const view = locals.prefs.view;
  return { types: typeCounts(view), statuses: statusCounts(view), statusVocab: meta().statuses };
};
