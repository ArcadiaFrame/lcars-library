<script lang="ts">
  import { TYPE_LABELS } from '$lib/types';
  let { data } = $props();
  const pages = $derived(data.types.filter((t: any) => !['source', 'wiki-import'].includes(t.type)));
  const other = $derived(data.types.filter((t: any) => ['source', 'wiki-import'].includes(t.type)));
  const total = $derived(pages.reduce((n: number, t: any) => n + t.n, 0));
  const statusN = $derived(Object.fromEntries(data.statuses.map((s: any) => [s.status, s.n])));
</script>

<svelte:head><title>Library Computer</title></svelte:head>

<h1>Main library access</h1>
<p class="muted lede">Canon, apocrypha and the Carrington reality, with what is true where. {total} articles on file.</p>

<form class="search" action="/library" method="get" role="search">
  <label class="sr-only" for="q">Search the library</label>
  <input id="q" type="search" name="q" placeholder="Search names, aliases, facts…" autocomplete="off" />
  <button class="pill on">Search</button>
</form>

<div class="bar-heading"><h2>Sections</h2></div>
<ul class="tiles">
  {#each pages as t}
    <li><a href="/library?type={t.type}"><span class="n mono">{t.n}</span><span class="l">{TYPE_LABELS[t.type] ?? t.type}</span></a></li>
  {/each}
</ul>

<div class="bar-heading"><h2>By status</h2></div>
<ul class="statuses">
  {#each data.statusVocab as s}
    <li>
      <a href="/library?status={s.id}"><span class="chip" data-status={s.id}>{s.label}</span></a>
      <span class="mono">{statusN[s.id] ?? 0}</span>
      <span class="muted">{s.meaning}</span>
    </li>
  {/each}
</ul>

<div class="bar-heading"><h2>Records behind the articles</h2></div>
<p>
  {#each other as t, i}{i ? ' · ' : ''}<a href="/library?type={t.type}">{TYPE_LABELS[t.type]} ({t.n})</a>{/each}
</p>

<style>
  .lede { margin-top: 0; }
  .search { display: flex; gap: var(--space-2); max-width: 640px; margin: var(--space-6) 0; }
  .search input { flex: 1; font-size: 1.1rem; }
  .tiles { list-style: none; padding: 0; margin: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(170px, 1fr)); gap: var(--shape-gap); }
  .tiles a {
    display: flex; justify-content: space-between; align-items: flex-end; min-height: 64px; padding: 6px 12px;
    background: var(--color-frame-3); color: var(--color-on-frame); text-decoration: none;
    font-family: var(--font-display); text-transform: uppercase; letter-spacing: 0.04em;
  }
  .tiles li:nth-child(4n + 2) a { background: var(--color-frame-4); }
  .tiles li:nth-child(4n + 3) a { background: var(--color-frame-2); }
  .tiles li:nth-child(4n) a { background: var(--color-accent); }
  .tiles li:first-child a { border-top-left-radius: var(--shape-elbow-inner-radius); }
  .tiles a:hover { filter: brightness(1.15); }
  .tiles .n { font-size: 1.4rem; }
  .tiles .l { font-size: 1.05rem; text-align: right; }
  .statuses { list-style: none; padding: 0; margin: 0; display: grid; grid-template-columns: max-content 3em 1fr; gap: 6px var(--space-3); align-items: center; }
  .statuses li { display: contents; }
  .statuses .mono { text-align: right; }
</style>
