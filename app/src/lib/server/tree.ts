import { recordsOfTypes, treeEdges } from './db';
import type { View } from '$lib/types';

export interface Node { id: string; title: string; type: string; status: string; gm: boolean; location: string | null; via?: string; children: Node[] }

// Kanka-style trees. Places nest quadrant › region › system › planet; organisations by parent.
export const TREES = [
  { key: 'places', label: 'Places', types: ['region', 'star-system', 'planet', 'site', 'phenomenon'] },
  { key: 'organizations', label: 'Organizations', types: ['organization'] },
  { key: 'quests', label: 'Quests', types: ['quest'] },
  { key: 'categories', label: 'Categories', types: ['category'] }
];

export function buildTrees(view: View, only?: string) {
  const edges = treeEdges(view);
  return TREES.filter((t) => !only || t.key === only).map((t) => {
      const recs = recordsOfTypes(t.types, view);
      const byId = new Map(recs.map((r) => [r.id, r]));
      const kids = new Map<string, { id: string; via: string }[]>();
      const hasParent = new Set<string>();
      for (const e of edges) {
        if (!byId.has(e.child) || !byId.has(e.parent)) continue;
        (kids.get(e.parent) ?? kids.set(e.parent, []).get(e.parent)!).push({ id: e.child, via: e.via });
        hasParent.add(e.child);
      }
      const build = (id: string, via: string | undefined, seen: Set<string>): Node => {
        const r = byId.get(id)!;
        const next = new Set(seen).add(id);
        return {
          id, title: r.title, type: r.type, status: r.status, gm: r.visibility !== 'players', location: r.location, via,
          children: (kids.get(id) ?? []).filter((k) => !next.has(k.id)).map((k) => build(k.id, k.via, next))
            .sort((a, b) => a.title.localeCompare(b.title))
        };
      };
      const roots = recs.filter((r) => !hasParent.has(r.id)).map((r) => build(r.id, undefined, new Set()));
      return {
        ...t,
        nested: roots.filter((n) => n.children.length),
        loose: roots.filter((n) => !n.children.length),
        total: recs.length
      };
    });
}
