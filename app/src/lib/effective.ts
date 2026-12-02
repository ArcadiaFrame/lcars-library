// Effective data (spec 01): a record's data overlaid with the facts that apply
// to the continuity being read. Runs on whatever the view already allows, so a
// GM-only fact can never be applied in the players view (it isn't there).

export interface Fact {
  id: string; claim: string; field?: string; value?: unknown; supersedes?: string;
  tags?: Record<string, any>;
}

export function factContinuity(fact: Fact, rec: any): string[] {
  return fact.tags?.continuity ?? rec.tags?.continuity ?? [];
}

function setPointer(obj: any, ptr: string, value: unknown) {
  const parts = ptr.replace(/^\//, '').split('/').filter(Boolean);
  let cur = obj;
  for (const p of parts.slice(0, -1)) {
    if (cur[p] == null || typeof cur[p] !== 'object') cur[p] = {};
    cur = cur[p];
  }
  const last = parts.at(-1);
  if (last === undefined) return;
  if (value === null) delete cur[last];
  else cur[last] = value;
}

export interface Effective {
  data: Record<string, any>;
  /** fact ids applied, by field */
  applied: Record<string, string>;
  /** fields whose value differs between continuities (has a fact that excludes the lens) */
  varies: Set<string>;
}

export function effective(rec: any, lens: string): Effective {
  const data = structuredClone(rec.data ?? {});
  const applied: Record<string, string> = {};
  const varies = new Set<string>();
  if (lens === 'all') return { data, applied, varies };
  const facts: Fact[] = (rec.facts ?? []).filter((f: Fact) => f.field);
  const superseded = new Set(
    facts.filter((f) => f.supersedes && factContinuity(f, rec).includes(lens))
      .map((f) => f.supersedes!.split('#')[1])
  );
  // Plain facts first, then the ones that supersede something, so the more specific one wins.
  const ordered = [...facts].sort((a, b) => Number(!!a.supersedes) - Number(!!b.supersedes));
  for (const f of ordered) {
    const conts = factContinuity(f, rec);
    if (!conts.includes(lens)) { varies.add(f.field!); continue; }
    if (superseded.has(f.id)) continue;
    setPointer(data, f.field!, f.value ?? null);
    applied[f.field!] = f.id;
  }
  for (const k of Object.keys(applied)) varies.delete(k);
  return { data, applied, varies };
}

/** Values at a JSON Pointer (with * over arrays), flattened. */
export function pointer(data: any, ptr: string): any[] {
  let cur: any[] = [data];
  for (const part of ptr.replace(/^\//, '').split('/')) {
    const next: any[] = [];
    for (const c of cur) {
      if (part === '*' && Array.isArray(c)) next.push(...c);
      else if (c && typeof c === 'object' && part in c) next.push(c[part]);
    }
    cur = next;
  }
  return cur.flatMap((c) => (Array.isArray(c) ? c : [c])).filter((c) => c !== undefined && c !== null);
}
