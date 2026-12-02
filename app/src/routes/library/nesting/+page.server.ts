import type { PageServerLoad } from './$types';
import { buildTrees } from '$lib/server/tree';

export const load: PageServerLoad = async ({ locals }) => ({ trees: buildTrees(locals.prefs.view) });
