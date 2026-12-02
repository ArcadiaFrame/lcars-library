import {
  backlinks, categoryMembers, childrenOf, citedBy, getRecord, incomingRelations, meta,
  isWorkspaceRecord, parentsOf, pendingImports, recordFacets, titles
} from './db';
import { renderArticle, type FactInfo } from './markdown';
import { effective, pointer, factContinuity } from '$lib/effective';
import { REF_RE, RELATION_LABELS, type View } from '$lib/types';

function collectRefs(node: unknown, out: Set<string>) {
  if (typeof node === 'string') { if (REF_RE.test(node)) out.add(node.split('#')[0]); }
  else if (Array.isArray(node)) node.forEach((n) => collectRefs(n, out));
  else if (node && typeof node === 'object') Object.values(node).forEach((n) => collectRefs(n, out));
}

const visLevel = (tags: any, inherited: string) => tags?.visibility?.level ?? inherited;

/** Everything an article page (or the API) needs for one record, in one view and continuity lens. null = not visible. */
export function loadArticle(id: string, view: View, lens: string) {
  const got = getRecord(id, view);
  if (!got) return null;
  const { record: rec, summary, article, path } = got;
  const m = meta();
  const eff = effective(rec, lens);
  const recVis = rec.tags.visibility.level;

  // Infobox from data/vocab/views.yaml (spec 06), read over the EFFECTIVE data.
  const spec = (m.views[rec.type]?.infobox ?? []) as any[];
  const infobox: { label: string; values: unknown[]; varies: boolean }[] = [];
  const shownPaths = new Set<string>();
  for (const row of spec) {
    let values: unknown[] = [];
    if (row.path) { values = pointer(eff.data, row.path); shownPaths.add(row.path.split('/')[1]); }
    else if (row.from) {
      const items = pointer(eff.data, `/${row.from}`);
      const pick = row.pick === 'latest' ? items.at(-1) : items[0];
      values = pick?.[row.field] != null ? [pick[row.field]] : [];
    } else if (row.relations) {
      values = (rec.relations ?? []).filter((x: any) => row.relations.includes(x.type)).map((x: any) => x.target);
    }
    if (values.length) infobox.push({ label: row.label, values, varies: !!row.path && eff.varies.has(row.path) });
  }
  // Everything else in data is shown as "Details" (minus STA, which gets a stat block).
  const details = Object.fromEntries(Object.entries(eff.data).filter(([k]) => !shownPaths.has(k) && k !== 'sta'));

  const facts = (rec.facts ?? []).map((f: any) => ({
    ...f,
    status: f.tags?.status ?? rec.tags.status,
    continuity: factContinuity(f, rec),
    visibility: visLevel(f.tags, recVis),
    sources: f.tags?.sources ?? [],
    ruling: f.tags?.ruling ?? null,
    date_range: f.tags?.date_range ?? null,
    reveal_note: f.tags?.visibility?.reveal_note ?? null,
    applies: lens === 'all' || factContinuity(f, rec).includes(lens),
    applied: Object.values(eff.applied).includes(f.id)
  }));
  const factInfo = new Map<string, FactInfo>(facts.map((f: any) => [`${rec.id}#${f.id}`, { status: f.status, continuity: f.continuity, visibility: f.visibility }]));
  const eraNames = new Map(m.eras.map((e) => [e.id, e.name]));
  const html = article ? renderArticle(article, view, factInfo, eraNames, new Map(m.continuities.map((c) => [c.id, c.short ?? c.name]))) : null;

  // Symmetric relations written on both records (friend-of, married...) are shown once.
  const outgoing = new Set((rec.relations ?? []).map((x: any) => `${RELATION_LABELS[x.type]?.[0] ?? x.type}|${x.target}`));
  const incoming = incomingRelations(rec.id, view).filter((x) => !outgoing.has(`${RELATION_LABELS[x.type]?.[1] ?? x.type}|${x.src}`));
  const parents = parentsOf(rec.id, view);
  // Breadcrumb: walk up the first parent (Kanka-style), guarding against loops.
  const crumbs: string[] = [];
  let cur = parents[0]?.parent;
  while (cur && !crumbs.includes(cur) && crumbs.length < 8) {
    crumbs.unshift(cur);
    cur = parentsOf(cur, view)[0]?.parent;
  }

  const refs = new Set<string>();
  collectRefs([eff.data, rec.tags, rec.facts, rec.relations, rec.see_also, rec.categories, crumbs, parents.map((p) => p.parent)], refs);
  const pend = pendingImports(rec.id, view);
  const cats = recordFacets(rec.id, 'category', view);
  [...pend, ...cats].forEach((p) => refs.add(p));

  return {
    id: rec.id,
    summary,
    path,
    workspace: isWorkspaceRecord(rec.id),
    images: (rec.images ?? []) as { file: string; caption?: string; credit?: string; tags?: any }[],
    rec: { title: rec.title, type: rec.type, summary: rec.summary, aliases: rec.aliases ?? [], notes: rec.notes ?? null,
           tags: rec.tags, relations: rec.relations ?? [], see_also: rec.see_also ?? [], placeholder: !!rec.placeholder },
    lens,
    lensName: lens === 'all' ? 'All continuities' : (m.continuities.find((c) => c.id === lens)?.short ?? m.continuities.find((c) => c.id === lens)?.name ?? lens),
    infobox,
    details,
    sta: eff.data.sta ?? null,
    facts,
    html,
    incoming,
    backlinks: backlinks(rec.id, view),
    categories: cats,
    eras: recordFacets(rec.id, 'era', view).map((e) => ({ id: e, name: eraNames.get(e) ?? e })),
    crumbs,
    parents,
    children: childrenOf(rec.id, view),
    members: rec.type === 'category' ? categoryMembers(rec.id, view) : [],
    citedBy: rec.type === 'source' ? citedBy(rec.id, view) : [],
    pending: pend,
    titles: Object.fromEntries(titles(refs, view)),
    continuityNames: Object.fromEntries(m.continuities.map((c) => [c.id, c.short ?? c.name]))
  };
}
