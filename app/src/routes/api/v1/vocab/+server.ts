import type { RequestHandler } from './$types';
import { meta } from '$lib/server/db';
import { ok } from '$lib/server/api';
import { TYPE_LABELS, SOURCE_KIND_LABELS, RELATION_LABELS } from '$lib/types';

export const GET: RequestHandler = async () => {
  const m = meta();
  return ok({
    statuses: m.statuses,
    continuities: m.continuities,
    eras: m.eras,
    types: Object.entries(TYPE_LABELS).map(([id, label]) => ({ id, label })),
    source_kinds: m.source_kinds.map((id) => ({ id, label: SOURCE_KIND_LABELS[id] ?? id })),
    relations: Object.entries(RELATION_LABELS).map(([id, [forward, reverse]]) => ({ id, forward, reverse }))
  });
};
