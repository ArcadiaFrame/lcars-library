import type { PageServerLoad } from './$types';
import { meta, workspaceRecords } from '$lib/server/db';
import { canEdit, editMode, workspaceSettings } from '$lib/server/workspace';

export const load: PageServerLoad = async (event) => {
  const view = event.locals.prefs.view;
  const s = workspaceSettings();
  return {
    view,
    editMode: editMode(),
    canEdit: view === 'gm' && canEdit(event),
    createTypes: s.createTypes,
    records: view === 'gm' ? workspaceRecords('gm') : [],
    continuities: meta().continuities.map((c) => ({ id: c.id, name: c.short ?? c.name }))
  };
};
