<script lang="ts">
  // Renders any record value: ids become links (or plain text if the reader can't
  // see the target), dates read naturally, nested objects become small lists, and
  // nested tags show as a status chip (+ GM flag) instead of raw YAML.
  import Value from './Value.svelte';
  import { REF_RE } from '$lib/types';
  let { v, titles, depth = 0 }: { v: unknown; titles: Record<string, { title: string; status: string }>; depth?: number } = $props();

  const isDate = (o: any) => o && typeof o === 'object' && !Array.isArray(o) && typeof o.year === 'number' &&
    Object.keys(o).every((k) => ['year', 'month', 'day', 'approximate', 'stardate', 'note', 'era'].includes(k));
  const fmtDate = (o: any) =>
    `${o.approximate ? 'c. ' : ''}${o.year}${o.month ? `-${String(o.month).padStart(2, '0')}` : ''}${o.day ? `-${String(o.day).padStart(2, '0')}` : ''}${o.stardate ? ` (SD ${o.stardate})` : ''}${o.note ? ` · ${o.note}` : ''}`;
  const isRange = (o: any) => o && typeof o === 'object' && !Array.isArray(o) && Object.keys(o).length > 0 &&
    Object.keys(o).every((k) => k === 'from' || k === 'to') && (isDate(o.from) || isDate(o.to));
  const label = (k: string) => k.replace(/_/g, ' ');
  const entries = (o: any) => Object.entries(o).filter(([k]) => k !== 'tags');
</script>

{#if v == null || v === ''}
  <span class="muted">—</span>
{:else if typeof v === 'string'}
  {#if REF_RE.test(v)}
    {@const id = v.split('#')[0]}
    {#if titles[id]}<a href="/library/{v}">{titles[id].title}</a>{:else}<span class="muted" title={v}>{v}</span>{/if}
  {:else}{v}{/if}
{:else if typeof v === 'number' || typeof v === 'boolean'}
  <span class="mono">{String(v)}</span>
{:else if isDate(v)}
  <span class="mono">{fmtDate(v)}</span>
{:else if isRange(v)}
  {@const r = v as any}
  <span class="mono">{r.from ? fmtDate(r.from) : '?'} – {r.to ? fmtDate(r.to) : 'present'}</span>
{:else if Array.isArray(v)}
  {#if v.every((x) => typeof x !== 'object' || x === null || isDate(x))}
    {#each v as x, i}{i ? ', ' : ''}<Value v={x} {titles} depth={depth + 1} />{/each}
  {:else}
    <ul class="vlist">
      {#each v as x}<li><Value v={x} {titles} depth={depth + 1} /></li>{/each}
    </ul>
  {/if}
{:else if typeof v === 'object'}
  {@const o = v as any}
  {#if o.tags}
    <span class="tagline">
      {#if o.tags.status}<span class="chip small" data-status={o.tags.status}>{o.tags.status}</span>{/if}
      {#if o.tags.visibility && o.tags.visibility.level !== 'players'}<span class="gm-flag">GM</span>{/if}
      {#if o.tags.continuity}<span class="mono muted small">{o.tags.continuity.join(' · ')}</span>{/if}
    </span>
  {/if}
  <dl class="vobj" class:inline={entries(o).length <= 3 && depth > 0}>
    {#each entries(o) as [k, x]}
      <dt>{label(k)}</dt><dd><Value v={x} {titles} depth={depth + 1} /></dd>
    {/each}
  </dl>
{/if}

<style>
  .vlist { margin: 2px 0; padding-left: 1.1em; }
  .vlist li { margin: 2px 0; }
  .vobj { margin: 0; display: grid; grid-template-columns: max-content 1fr; gap: 0 10px; }
  .vobj.inline { display: inline-grid; }
  dt { font-family: var(--font-display); text-transform: uppercase; letter-spacing: 0.04em; color: var(--color-frame-4); font-size: 0.85rem; padding-top: 2px; }
  dd { margin: 0; }
  .tagline { display: inline-flex; gap: 6px; align-items: center; margin-right: 6px; }
  .chip.small { font-size: 0.68rem; padding: 3px 7px 2px; }
  .small { font-size: 0.75rem; }
</style>
