import type { LayoutServerLoad } from './$types';
import { meta } from '$lib/server/db';

export const load: LayoutServerLoad = async ({ locals }) => {
  const m = meta();
  return {
    prefs: locals.prefs,
    built_at: m.built_at,
    commit: m.commit,
    continuities: m.continuities.map((c) => ({ id: c.id, name: c.short ?? c.name }))
  };
};
