// Research dossier (spec 10, section "Research"): the database-first step of the
// Computer's research pipeline. It answers from the library only: no language model,
// no web. A caller (the MCP server, the Computer, a person) reads the dossier, then
// may reason over it, look further afield, and write results back as Theory/Proposed
// workspace notes. Everything here respects the view, so a players dossier never
// carries GM-only records, facts or text.
import { meta, neighbours, rankedSearch, summaries, titles, type Summary } from './db';
import { loadArticle } from './article';
import type { View } from '$lib/types';

const OPEN_STATUSES = new Set(['theory', 'proposed', 'open']);

export interface DossierFact {
  record: string; fact: string | null; field: string | null; claim: string; status: string;
  continuity: string[]; sources: string[]; supersedes: string | null; visibility: string;
}

export function research(q: string, view: View, lens: string, limit = 8) {
  const m = meta();
  const statusLabel = new Map(m.statuses.map((s) => [s.id, s.label]));
  const contName = new Map(m.continuities.map((c) => [c.id, c.short ?? c.name]));
  const hits = rankedSearch(q, view, limit);

  const records: any[] = [];
  const facts: DossierFact[] = [];
  const sourceUse = new Map<string, number>();
  const neighbourCount = new Map<string, { n: number; via: Set<string> }>();
  const hitIds = new Set(hits.map((h) => h.id));

  for (const h of hits) {
    const a = loadArticle(h.id, view, lens);
    if (!a) continue;
    const recSources = (a.rec.tags?.sources ?? []).map((s: any) => s.source).filter(Boolean);
    recSources.forEach((s: string) => sourceUse.set(s, (sourceUse.get(s) ?? 0) + 1));
    for (const f of a.facts) {
      const srcs = (f.sources ?? []).map((s: any) => s.source).filter(Boolean);
      srcs.forEach((s: string) => sourceUse.set(s, (sourceUse.get(s) ?? 0) + 1));
      facts.push({
        record: h.id, fact: f.id ?? null, field: f.field ?? null, claim: f.claim ?? (f.value != null ? JSON.stringify(f.value) : ''),
        status: f.status, continuity: f.continuity, sources: srcs, supersedes: f.supersedes ?? null, visibility: f.visibility
      });
    }
    for (const nb of neighbours(h.id, view)) {
      if (hitIds.has(nb.id)) continue;
      const e = neighbourCount.get(nb.id) ?? { n: 0, via: new Set<string>() };
      e.n += 1; e.via.add(`${nb.via} ${h.id}`);
      neighbourCount.set(nb.id, e);
    }
    records.push({
      id: h.id, type: h.type, title: h.title, summary: h.summary, status: h.status,
      status_label: statusLabel.get(h.status) ?? h.status, years: [h.year_from, h.year_to],
      snippet: cleanSnippet(h.snippet), infobox: a.infobox, continuity: a.rec.tags?.continuity ?? [],
      sources: recSources, workspace: a.workspace, url: `/library/${h.id}`
    });
  }

  // Related: neighbours shared by several hits rank first.
  const relIds = [...neighbourCount.entries()].sort((x, y) => y[1].n - x[1].n).slice(0, 12).map(([id]) => id);
  const relSum = new Map(summaries(relIds, view).map((s) => [s.id, s]));
  const related = relIds.filter((id) => relSum.has(id) && relSum.get(id)!.type !== 'wiki-import').map((id) => {
    const s = relSum.get(id) as Summary;
    return { id, type: s.type, title: s.title, summary: s.summary, status: s.status, shared_by: neighbourCount.get(id)!.n, via: [...neighbourCount.get(id)!.via].slice(0, 4) };
  });

  // Analytics.
  const count = (xs: string[]) => xs.reduce<Record<string, number>>((o, x) => ((o[x] = (o[x] ?? 0) + 1), o), {});
  const analytics = {
    records_by_type: count(records.map((r) => r.type)),
    records_by_status: count(records.map((r) => r.status)),
    facts_by_status: count(facts.map((f) => f.status)),
    facts_by_continuity: count(facts.flatMap((f) => f.continuity)),
    years: (() => {
      const ys = records.flatMap((r) => r.years).filter((y: any) => typeof y === 'number');
      return ys.length ? { from: Math.min(...ys), to: Math.max(...ys) } : null;
    })()
  };

  // Where continuities differ: a fact that supersedes another, shown side by side.
  const byKey = new Map(facts.map((f) => [`${f.record}#${f.fact}`, f]));
  const differences = facts.filter((f) => f.supersedes).map((f) => ({
    record: f.record, field: f.field,
    base: byKey.get(f.supersedes!) ?? { claim: `(${f.supersedes}, not in this dossier)`, status: '?', continuity: [] },
    override: f
  }));
  const gaps = facts.filter((f) => OPEN_STATUSES.has(f.status));

  // Sources, most used first.
  const srcTitles = titles(sourceUse.keys(), view);
  const citations = [...sourceUse.entries()].filter(([id]) => srcTitles.has(id)).sort((a, b) => b[1] - a[1])
    .map(([id, n]) => ({ id, title: srcTitles.get(id)!.title, uses: n }));

  // A suggested outline for a wiki article or an answer, built from what was found.
  const outline = [
    { heading: 'Overview', from: records.slice(0, 3).map((r) => r.id) },
    ...Object.keys(analytics.records_by_type).map((t) => ({ heading: `By ${t}`, from: records.filter((r) => r.type === t).map((r) => r.id) })),
    ...(differences.length ? [{ heading: 'Where the continuities differ', from: differences.map((d) => d.record) }] : []),
    ...(gaps.length ? [{ heading: 'Open questions and theories', from: [...new Set(gaps.map((g) => g.record))] }] : []),
    { heading: 'Related', from: related.slice(0, 6).map((r) => r.id) },
    { heading: 'Sources', from: citations.slice(0, 8).map((c) => c.id) }
  ];

  const dossier = {
    query: q, view, lens, generated_at: new Date().toISOString(), index_built_at: m.built_at,
    method: 'library only (full-text search, facts, one step of relations and links); no language model, no web',
    next_steps: [
      'Reason over this dossier; keep each claim tied to a record id or source.',
      'Mark anything new as Theory or Proposed (never Canon); only Arcadia rules adopted/adapted.',
      'Look outside the library only if asked, and cite what you used.',
      'Save the result with workspace_note (status theory) for review.'
    ],
    records, facts, related, analytics, differences, gaps, citations, outline
  };
  return { ...dossier, markdown: toMarkdown(dossier, contName, statusLabel) };
}

// The index body carries record data as JSON; make a snippet read as words.
function cleanSnippet(s: string): string {
  return s.replace(/"([a-z_]+)":\s*/g, '$1 ').replace(/[{}\[\]"]/g, '').replace(/\s*,\s*/g, ', ').replace(/\s+/g, ' ').trim();
}

function toMarkdown(d: any, contName: Map<string, string>, statusLabel: Map<string, string>): string {
  const st = (s: string) => statusLabel.get(s) ?? s;
  const cs = (c: string[]) => c.map((x) => contName.get(x) ?? x).join(', ');
  const L: string[] = [];
  L.push(`# Research: ${d.query}`, '', `_${d.method}. View: ${d.view}. Lens: ${d.lens}. Index built ${d.index_built_at}._`, '');
  if (!d.records.length) { L.push('Nothing in the library matches. Try other words, or this is a gap worth a note.'); return L.join('\n'); }
  L.push('## Findings', '');
  for (const r of d.records) {
    L.push(`### [[${r.id}|${r.title}]] (${r.type}, ${st(r.status)})`);
    if (r.summary) L.push(r.summary);
    if (r.snippet) L.push(`> ${r.snippet.replace(/\s+/g, ' ')}`);
    const rf = d.facts.filter((f: any) => f.record === r.id).slice(0, 6);
    for (const f of rf) L.push(`- ${f.claim} — ${st(f.status)}; ${cs(f.continuity)}${f.sources.length ? `; ${f.sources.join(', ')}` : ''}`);
    L.push('');
  }
  if (d.differences.length) {
    L.push('## Where the continuities differ', '');
    for (const x of d.differences) L.push(`- **${x.record}** ${x.field ?? ''}: ${cs(x.base.continuity)} says "${x.base.claim}" (${st(x.base.status)}); ${cs(x.override.continuity)} says "${x.override.claim}" (${st(x.override.status)})`);
    L.push('');
  }
  if (d.gaps.length) {
    L.push('## Open questions and theories', '');
    for (const g of d.gaps) L.push(`- ${g.claim} (${st(g.status)}, ${g.record})`);
    L.push('');
  }
  if (d.related.length) {
    L.push('## Related', '');
    for (const r of d.related) L.push(`- [[${r.id}|${r.title}]] (${r.type})${r.summary ? `: ${r.summary}` : ''}`);
    L.push('');
  }
  L.push('## Analytics', '', '```json', JSON.stringify(d.analytics, null, 2), '```', '');
  if (d.citations.length) { L.push('## Sources', ''); for (const c of d.citations) L.push(`- ${c.title} (${c.id}) × ${c.uses}`); L.push(''); }
  L.push('## Suggested outline', '');
  for (const o of d.outline) L.push(`- ${o.heading}${o.from.length ? `: ${o.from.join(', ')}` : ''}`);
  return L.join('\n');
}
