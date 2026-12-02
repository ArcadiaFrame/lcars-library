import { redirect, type RequestHandler } from '@sveltejs/kit';

const YEAR = 60 * 60 * 24 * 365;

// Plain form POST, so the switches work without JavaScript too.
export const POST: RequestHandler = async ({ request, cookies, url, locals }) => {
  const form = await request.formData();
  const opts = { path: '/', maxAge: YEAR, httpOnly: false, sameSite: 'lax' as const, secure: false };
  const view = form.get('view');
  if ((view === 'gm' || view === 'players') && !locals.prefs.viewLocked) cookies.set('lcars_view', view, opts);
  const era = form.get('era');
  if (era === 'tng' || era === 'tos') cookies.set('lcars_era', era, opts);
  const lens = form.get('lens');
  if (typeof lens === 'string' && /^[a-z0-9-]+$/.test(lens)) cookies.set('lcars_lens', lens, opts);
  const back = String(form.get('back') ?? '/');
  redirect(303, back.startsWith('/') && !back.startsWith('//') ? back : '/');
};
