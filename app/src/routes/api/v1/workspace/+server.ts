import type { RequestHandler } from './$types';
import { ok } from '$lib/server/api';
import { workspaceRecords } from '$lib/server/db';
import { canEdit, editMode, workspaceSettings } from '$lib/server/workspace';

// Workspace info, and its entries as the view may see them (players see revealed ones only).
export const GET: RequestHandler = async (event) => {
  const s = workspaceSettings();
  const view = event.locals.prefs.view;
  return ok({
    view,
    can_edit: canEdit(event) && view === 'gm',
    edit_mode: editMode(),           // local | token | off
    create_types: s.createTypes,
    default_continuity: s.defaultContinuity,
    records: workspaceRecords(view).map(({ path: _p, ...r }) => r)
  });
};
