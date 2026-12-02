<script lang="ts">
  import { TYPE_LABELS, SOURCE_KIND_LABELS } from '$lib/types';
  import { page } from '$app/state';
  let { data } = $props();
  const f = $derived(data.filters);
  const r = $derived(data.result);
  const contLabel = $derived(Object.fromEntries(data.vocab.continuities.map((c: any) => [c.id, c.label])));

  type Opt = { id: string; label: string };
  const groups = $derived([
    { key: 'type', label: 'Type', opts: Object.keys({ ...TYPE_LABELS }).map((id) => ({ id, label: TYPE_LABELS[id] })) },
    { key: 'status', label: 'Status', opts: data.vocab.statuses, chips: true },
    { key: 'continuity', label: 'Continuity', opts: data.vocab.continuities },
    { key: 'source_kind', label: 'Source', opts: Object.keys(SOURCE_KIND_LABELS).map((id) => ({ id, label: SOURCE_KIND_LABELS[id] })) },
    { key: 'era', label: 'Era', opts: data.vocab.eras.filter((e: any) => !e.decade) },
    { key: 'era', label: 'Decade', opts: data.vocab.eras.filter((e: any) => e.decade) },
    { key: 'category', label: 'Category', opts: data.vocab.categories }
  ] as { key: keyof typeof f; label: string; opts: Opt[]; chips?: boolean }[]);

  const selected = (key: string, id: string) => ((f as any)[key] ?? []).includes(id);
  const count = (key: string, id: string) => r.counts[key]?.[id] ?? 0;
  const active = $derived(groups.flatMap((g) => ((f as any)[g.key] ?? []).length).reduce((a, b) => a + b, 0) + (f.from != null ? 1 : 0) + (f.to != null ? 1 : 0));

  function pageHref(n: number) {
    const u = new URL(page.url);
    u.searchParams.set('page', String(n));
    return u.pathname + u.search;
  }
  const submit = (e: Event) => (e.currentTarget as HTMLElement).closest('form')?.requestSubmit();
  const pages = $derived(Math.max(1, Math.ceil(r.total / r.pageSize)));
  const years = (row: any) => row.year_from == null ? '' : row.year_from === row.year_to ? `${row.year_from}` : `${row.year_from}–${row.year_to}`;
</script>

<svelte:head><title>Library · Browse</title></svelte:head>

<h1>Library</h1>

<form method="get" class="browse" data-sveltekit-keepfocus data-sveltekit-noscroll>
  <aside class="filters" id="filters" aria-label="Filters">
    <div class="fhead">
      <span class="display">Filters{active ? ` (${active})` : ''}</span>
      {#if active || f.q}<a class="pill quiet" href="/library">Reset</a>{/if}
    </div>
    <fieldset class="years">
      <legend class="display">Years</legend>
      <input type="number" name="from" value={f.from ?? ''} placeholder={String(r.years.lo ?? '')} aria-label="From year" onchange={submit} />
      –
      <input type="number" name="to" value={f.to ?? ''} placeholder={String(r.years.hi ?? '')} aria-label="To year" onchange={submit} />
    </fieldset>
    {#each groups as g}
      {@const opts = g.opts.filter((o) => count(g.key, o.id) || selected(g.key, o.id))}
      {#if opts.length}
        <details open={g.key !== 'category' && g.label !== 'Decade' || opts.some((o) => selected(g.key, o.id))}>
          <summary class="display">{g.label}</summary>
          <ul>
            {#each opts as o}
              <li>
                <label>
                  <input type="checkbox" name={g.key} value={o.id} checked={selected(g.key, o.id)} onchange={submit} />
                  {#if g.chips}<span class="chip" data-status={o.id}>{o.label}</span>{:else}<span>{o.label}</span>{/if}
                  <span class="n mono">{count(g.key, o.id)}</span>
                </label>
              </li>
            {/each}
          </ul>
        </details>
      {/if}
    {/each}
    <noscript><button class="pill on">Apply</button></noscript>
    <p class="muted hint">Within a group, any ticked value matches; across groups, all must. Status and continuity match facts inside a record too.</p>
  </aside>

  <section class="results">
    <div class="searchrow">
      <label class="sr-only" for="q">Search</label>
      <input id="q" type="search" name="q" value={f.q ?? ''} placeholder="Search names, aliases, facts…" />
      <label class="sort"><span class="display">Sort</span>
        <select name="sort" onchange={submit}>
          <option value="title" selected={f.sort === 'title'}>Title</option>
          <option value="year" selected={f.sort === 'year'}>Year</option>
          <option value="type" selected={f.sort === 'type'}>Type</option>
        </select>
      </label>
      <button class="pill on">Search</button>
    </div>
    <a class="jump pill quiet" href="#filters">Filters{active ? ` (${active})` : ''}</a>
    <p class="muted count">{r.total} {r.total === 1 ? 'record' : 'records'}{f.type?.length ? '' : ' (sources and wiki imports hidden unless picked under Type)'}</p>

    <table class="list">
      <thead><tr><th>Title</th><th>Type</th><th>Status</th><th class="hide-s">Continuity</th><th class="hide-s">Years</th></tr></thead>
      <tbody>
        {#each r.rows as row (row.id)}
          <tr>
            <td class="title">
              <a href="/library/{row.id}">{row.title}</a>
              {#if row.visibility !== 'players'}<span class="gm-flag" title="GM-only record">GM</span>{/if}
              {#if row.placeholder}<span class="placeholder-flag" title="Sample or placeholder content">Sample</span>{/if}
              {#if row.summary}<div class="sum muted">{row.summary}</div>{/if}
            </td>
            <td class="type">{TYPE_LABELS[row.type] ?? row.type}</td>
            <td class="st">
              <span class="chip" data-status={row.status}>{row.status}</span>
              {#each row.chips.status.filter((s: string) => s !== row.status) as s}<span class="chip small" data-status={s} title="Some facts are {s}">{s}</span>{/each}
            </td>
            <td class="hide-s mono small">{row.chips.continuity.map((c: string) => contLabel[c] ?? c).join(', ')}</td>
            <td class="hide-s mono">{years(row)}</td>
          </tr>
        {:else}
          <tr><td colspan="5" class="muted">No records match.</td></tr>
        {/each}
      </tbody>
    </table>

    {#if pages > 1}
      <nav class="pager" aria-label="Pages">
        {#if r.page > 1}<a class="pill" href={pageHref(r.page - 1)}>Previous</a>{/if}
        <span class="mono">Page {r.page} of {pages}</span>
        {#if r.page < pages}<a class="pill" href={pageHref(r.page + 1)}>Next</a>{/if}
      </nav>
    {/if}
  </section>
</form>

<style>
  .browse { display: grid; grid-template-columns: 250px minmax(0, 1fr); gap: var(--space-6); align-items: start; }
  .filters { position: sticky; top: var(--space-2); max-height: calc(100vh - 16px); overflow-y: auto; padding-right: 4px; }
  .fhead { display: flex; justify-content: space-between; align-items: center; margin-bottom: var(--space-2); }
  .fhead .display { color: var(--color-frame-1); font-size: 1.3rem; }
  details, fieldset { margin: 0 0 var(--space-2); border: 0; padding: 0; }
  summary, legend {
    cursor: pointer; background: var(--color-frame-4); color: var(--color-on-frame); padding: 2px 12px;
    border-radius: var(--shape-pill-radius) 0 0 var(--shape-pill-radius); letter-spacing: 0.05em; list-style: none;
  }
  legend { width: 100%; margin-bottom: 6px; }
  summary::-webkit-details-marker { display: none; }
  details[open] summary { background: var(--color-frame-2); }
  details ul { list-style: none; margin: 6px 0 0; padding: 0 0 0 4px; }
  details li label { display: flex; align-items: center; gap: 8px; padding: 2px 0; cursor: pointer; font-size: 0.95rem; }
  details li .n { margin-left: auto; color: var(--color-text-muted); font-size: 0.8rem; }
  input[type='checkbox'] { accent-color: var(--color-frame-1); width: 16px; height: 16px; }
  .years { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
  .hint { font-size: 0.85rem; }
  .searchrow { display: flex; gap: var(--space-2); flex-wrap: wrap; align-items: center; }
  .searchrow input[type='search'] { flex: 1; min-width: 200px; }
  .sort { display: flex; align-items: center; gap: 6px; color: var(--color-frame-4); }
  .count { margin: var(--space-2) 0; }
  .jump { display: none; margin-top: var(--space-2); }
  .sum { font-size: 0.9rem; font-weight: 400; margin-top: 2px; display: -webkit-box; -webkit-line-clamp: 2; line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
  td.type { white-space: nowrap; font-family: var(--font-display); text-transform: uppercase; letter-spacing: 0.04em; color: var(--color-frame-4); }
  td.st { white-space: nowrap; }
  .chip.small { font-size: 0.7rem; padding: 3px 7px 2px; margin-left: 3px; }
  .small { font-size: 0.8rem; }
  .pager { display: flex; gap: var(--space-3); align-items: center; margin-top: var(--space-4); }
  @media (max-width: 900px) {
    .browse { grid-template-columns: minmax(0, 1fr); }
    .filters { position: static; max-height: none; }
    .results { order: -1; } /* results first on iPad portrait / phone; filters follow */
    .jump { display: inline-block; }
    .hide-s { display: none; }
  }
</style>
