import type { Handle } from '@sveltejs/kit';
import { env } from 'node:process';
import type { Era, View } from '$lib/types';

// No accounts until Phase 8. Until then the GM/players switch is a cookie, and the
// GM view is the default. To serve a players-only copy (e.g. on another port for the
// group), start the server with LCARS_VIEW=players: the switch disappears and GM-only
// content never leaves the server.
const locked = env.LCARS_VIEW === 'players';

export const handle: Handle = async ({ event, resolve }) => {
  const c = event.cookies;
  const view: View = locked ? 'players' : c.get('lcars_view') === 'players' ? 'players' : 'gm';
  const era: Era = c.get('lcars_era') === 'tos' ? 'tos' : 'tng';
  const lens = c.get('lcars_lens') || 'omega-001';
  event.locals.prefs = { view, viewLocked: locked, era, lens };
  return resolve(event, {
    transformPageChunk: ({ html }) => html.replace('%lcars.era%', era)
  });
};
