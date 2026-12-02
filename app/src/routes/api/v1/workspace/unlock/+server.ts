import type { RequestHandler } from './$types';
import { env } from 'node:process';
import { fail, ok } from '$lib/server/api';
import { sameSiteWrite } from '$lib/server/workspace';

// The GM screen asks for the edit token once and keeps it in a cookie (strict, http-only).
export const POST: RequestHandler = async (event) => {
  if (!sameSiteWrite(event)) return fail(415, 'JSON only.');
  const { token } = await event.request.json().catch(() => ({}));
  if (!env.LCARS_EDIT_TOKEN || token !== env.LCARS_EDIT_TOKEN) return fail(401, 'Wrong token.');
  event.cookies.set('lcars_edit', token, { path: '/', httpOnly: true, sameSite: 'strict', secure: false, maxAge: 60 * 60 * 24 * 30 });
  return ok({ ok: true });
};
