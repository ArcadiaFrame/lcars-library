import type { RequestEvent } from '@sveltejs/kit';
import { fail } from './api';
import { canEdit, editMode, sameSiteWrite } from './workspace';

/** null when the write may go ahead, else the error response. */
export function writeGuard(event: RequestEvent): Response | null {
  if (!sameSiteWrite(event)) return fail(415, 'Writes must be JSON (or a file upload) from this site.');
  if (editMode() === 'off') return fail(403, 'Editing is off on this server (players server, or no LCARS_EDIT_TOKEN set).');
  if (!canEdit(event)) return fail(401, 'Editing needs the edit token (Authorization: Bearer <token>).');
  if (event.locals.prefs.view !== 'gm') return fail(403, 'Switch to the GM view to edit.');
  return null;
}
