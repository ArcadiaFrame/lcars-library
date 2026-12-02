import type { RequestHandler } from './$types';
import { resolveTitle } from '$lib/server/db';
import { fail, ok } from '$lib/server/api';

// "[[Vulcan]]" in a Foundry journal -> which record(s)? Titles and aliases, case-insensitive.
export const GET: RequestHandler = async ({ url, locals }) => {
  const title = url.searchParams.get('title')?.trim();
  if (!title) return fail(400, 'Give ?title=');
  return ok({ view: locals.prefs.view, title, ...resolveTitle(title, locals.prefs.view) });
};
