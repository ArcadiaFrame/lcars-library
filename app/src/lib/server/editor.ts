import { error, type RequestEvent } from '@sveltejs/kit';
import { getRecord, isWorkspaceRecord, meta, titles } from './db';
import { canEdit } from './workspace';
import { REF_RE } from '$lib/types';

/** Data for the GM editor; `id` null = a new record of `type`. */
export function editorData(event: RequestEvent, id: string | null, type: string | null) {
  if (event.locals.prefs.view !== 'gm' || !canEdit(event)) error(403, 'Editing needs the GM view and edit access (see the GM screen).');
  const m = meta();
  let record: any = null, body = '';
  if (id) {
    const got = getRecord(id, 'gm');
    if (!got) error(404, 'No such record.');
    if (!isWorkspaceRecord(id)) error(403, 'Library records are changed through files and adjudication, not here. Only GM workspace entries can be edited.');
    record = got.record;
    body = got.article ?? '';
  }
  const refs = new Set<string>();
  const walk = (n: unknown) => {
    if (typeof n === 'string') { if (REF_RE.test(n)) refs.add(n.split('#')[0]); }
    else if (Array.isArray(n)) n.forEach(walk);
    else if (n && typeof n === 'object') Object.values(n).forEach(walk);
  };
  walk(record);
  return {
    id, type: record?.type ?? type, record, body,
    titles: Object.fromEntries(titles(refs, 'gm')),
    statuses: m.statuses.map((s) => ({ id: s.id, label: s.label, meaning: s.meaning })),
    continuities: m.continuities.map((c) => ({ id: c.id, name: c.short ?? c.name }))
  };
}
