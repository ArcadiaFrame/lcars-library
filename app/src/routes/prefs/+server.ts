import { redirect, type RequestHandler } from '@sveltejs/kit';

const YEAR = 60 * 60 * 24 * 365;

// The bottom-bar switches are plain GET forms, so they work without JavaScript, over
// plain http on the home network (no https origin to check), and in the desktop app.
// They only set display preferences; on a players-locked server the view can't change.
export const GET: RequestHandler = async ({ url, cookies, locals }) => {
  const q = url.searchParams;
  const opts = { path: '/', maxAge: YEAR, httpOnly: false, sameSite: 'lax' as const, secure: false };
  const view = q.get('view');
  if ((view === 'gm' || view === 'players') && !locals.prefs.viewLocked) cookies.set('lcars_view', view, opts);
  const era = q.get('era');
  if (era === 'tng' || era === 'tos') cookies.set('lcars_era', era, opts);
  const lens = q.get('lens');
  if (lens && /^[a-z0-9-]+$/.test(lens)) cookies.set('lcars_lens', lens, opts);
  const back = q.get('back') ?? '/';
  redirect(303, back.startsWith('/') && !back.startsWith('//') ? back : '/');
};
