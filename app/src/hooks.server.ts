import type { Handle } from '@sveltejs/kit';
import { env } from 'node:process';
import type { Era, View } from '$lib/types';

// No accounts until Phase 8 (spec 09). Until then:
// - LCARS_VIEW=players locks the whole server to the players view: no switch, and
//   nothing a client sends can get GM-only data out of it. Give players this server.
// - Otherwise GM is the default; the web UI switches with a cookie, API clients with
//   ?view=players or the X-LCARS-View header.
const locked = env.LCARS_VIEW === 'players';
const corsOrigins = new Set((env.LCARS_CORS_ORIGINS ?? '').split(',').map((s) => s.trim().replace(/\/$/, '')).filter(Boolean));

function corsHeaders(origin: string | null): Record<string, string> {
  if (!origin || !(corsOrigins.has(origin) || corsOrigins.has('*'))) return {};
  return {
    'access-control-allow-origin': origin,
    'access-control-allow-methods': 'GET, OPTIONS',
    'access-control-allow-headers': 'X-LCARS-View, Authorization, Content-Type',
    'access-control-max-age': '600',
    vary: 'Origin'
  };
}

export const handle: Handle = async ({ event, resolve }) => {
  const c = event.cookies;
  const isApi = event.url.pathname.startsWith('/api/');
  const asked = isApi
    ? event.url.searchParams.get('view') ?? event.request.headers.get('x-lcars-view') ?? c.get('lcars_view')
    : c.get('lcars_view');
  const view: View = locked || asked === 'players' ? 'players' : 'gm';
  const era: Era = c.get('lcars_era') === 'tos' ? 'tos' : 'tng';
  const lens = (isApi && event.url.searchParams.get('lens')) || c.get('lcars_lens') || 'omega-001';
  event.locals.prefs = { view, viewLocked: locked, era, lens };

  if (isApi) {
    const cors = corsHeaders(event.request.headers.get('origin'));
    if (event.request.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors });
    const res = await resolve(event);
    for (const [k, v] of Object.entries(cors)) res.headers.set(k, v);
    res.headers.set('x-lcars-view', view);
    return res;
  }
  return resolve(event, {
    transformPageChunk: ({ html }) => html.replace('%lcars.era%', era)
  });
};
