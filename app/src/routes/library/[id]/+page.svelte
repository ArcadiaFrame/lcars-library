<script lang="ts">
  import Value from '$lib/components/Value.svelte';
  import StatBlock from '$lib/components/StatBlock.svelte';
  import { TYPE_LABELS, RELATION_LABELS } from '$lib/types';
  let { data } = $props();
  const r = $derived(data.rec);
  const t = $derived(data.titles);
  const cn = (ids: string[]) => ids.map((c) => data.continuityNames[c] ?? c).join(' · ');
  const title = (id: string) => t[id.split('#')[0]]?.title ?? id;
  const groupedIncoming = $derived.by(() => {
    const g: Record<string, any[]> = {};
    for (const x of data.incoming) (g[RELATION_LABELS[x.type]?.[1] ?? x.type] ??= []).push(x);
    return Object.entries(g);
  });
  const hasDetails = $derived(Object.keys(data.details).length > 0);
</script>

<svelte:head><title>{r.title} · Library</title></svelte:head>

{#if data.crumbs.length}
  <nav class="crumbs" aria-label="Location">
    {#each data.crumbs as c}<a href="/library/{c}">{title(c)}</a><span aria-hidden="true">›</span>{/each}
    <span>{r.title}</span>
  </nav>
{/if}

<header class="head">
  <div class="kind display">{TYPE_LABELS[r.type] ?? r.type}</div>
  <h1>{r.title}</h1>
  <div class="tags">
    <span class="chip" data-status={r.tags.status}>{r.tags.status}</span>
    <span class="mono muted">{cn(r.tags.continuity)}</span>
    {#if r.tags.visibility.level !== 'players'}<span class="gm-flag">GM only</span>{/if}
    {#if r.placeholder}<span class="placeholder-flag">Sample</span>{/if}
    {#if data.workspace}<span class="ws-flag">GM workspace</span>{/if}
    {#if data.canEdit}<a class="pill" href="/gm/edit/{data.id}">Edit</a>{/if}
    {#if data.pending.length}<a class="pending" href="#pending">{data.pending.length} pending wiki {data.pending.length === 1 ? 'import' : 'imports'}</a>{/if}
  </div>
  {#if r.aliases.length}<p class="aliases muted">Also: {r.aliases.join(' · ')}</p>{/if}
</header>

<div class="article">
  <aside class="infobox" aria-label="Infobox">
    <div class="ib-head display">{r.title}</div>
    <div class="lens">Reading as <strong>{data.lensName}</strong></div>
    {#if data.infobox.length}
      <dl>
        {#each data.infobox as row}
          <dt>{row.label}</dt>
          <dd><Value v={row.values.length === 1 ? row.values[0] : row.values} titles={t} />
            {#if row.varies}<div class="varies">Differs by continuity: see facts</div>{/if}</dd>
        {/each}
      </dl>
    {/if}
    {#if data.eras.length}
      <dl><dt>Eras</dt><dd>{data.eras.map((e) => e.name).join(', ')}</dd></dl>
    {/if}
    {#if data.sta}<StatBlock sta={data.sta} />{/if}
  </aside>

  <div class="body">
    {#if r.summary}<p class="summary">{r.summary}</p>{/if}

    {#if data.images.length}
      <div class="gallery">
        {#each data.images as img}
          <figure>
            <a href="/media/{data.id}/{encodeURIComponent(img.file)}" target="_blank" rel="noopener"><img src="/media/{data.id}/{encodeURIComponent(img.file)}" alt={img.caption ?? img.file} loading="lazy" /></a>
            <figcaption>{img.caption ?? ''}{#if img.credit}<span class="muted"> · {img.credit}</span>{/if}{#if img.tags?.visibility && img.tags.visibility.level !== 'players'} <span class="gm-flag">GM</span>{/if}</figcaption>
          </figure>
        {/each}
      </div>
    {/if}

    {#if data.html}
      <div class="prose">{@html data.html}</div>
    {/if}

    {#if data.facts.length}
      <div class="bar-heading"><h2>Facts</h2></div>
      <ol class="facts">
        {#each data.facts as f (f.id)}
          <li id="fact-{f.id}" class:dim={!f.applies}>
            <div class="fact-tags">
              <span class="chip" data-status={f.status}>{f.status}</span>
              <span class="mono muted">{cn(f.continuity)}</span>
              {#if f.visibility !== 'players'}<span class="gm-flag">GM</span>{/if}
              {#if f.applied}<span class="applied">Applied in this reading{f.field ? ` (${f.field})` : ''}</span>{/if}
              {#if !f.applies}<span class="muted small">Not in {data.lensName}</span>{/if}
            </div>
            <p>{f.claim}</p>
            <div class="fact-meta small">
              {#if f.date_range && (f.date_range.from || f.date_range.to)}<span>When: <Value v={f.date_range} titles={t} /></span>{/if}
              {#if f.supersedes}<span>Supersedes <a href="#fact-{f.supersedes.split('#')[1]}">{f.supersedes.split('#')[1]}</a></span>{/if}
              {#if f.ruling}<span>Ruling: <Value v={f.ruling} titles={t} /></span>{/if}
              {#if f.sources.length}<span>Sources: {#each f.sources as s, i}{i ? '; ' : ''}<Value v={s.source} titles={t} />{s.section ? ` §${s.section}` : ''}{s.page ? ` p.${s.page}` : ''}{/each}</span>{/if}
              {#if f.reveal_note}<span class="reveal">Reveal: {f.reveal_note}</span>{/if}
            </div>
          </li>
        {/each}
      </ol>
    {/if}

    {#if hasDetails}
      <div class="bar-heading"><h2>Record</h2></div>
      <div class="details"><Value v={data.details} titles={t} /></div>
    {/if}

    {#if data.members.length}
      <div class="bar-heading"><h2>Members ({data.members.length})</h2></div>
      <ul class="cols">{#each data.members as m}<li><a href="/library/{m.id}">{m.title}</a></li>{/each}</ul>
    {/if}

    {#if data.children.length}
      <div class="bar-heading"><h2>Contains</h2></div>
      <ul class="cols">{#each data.children as c}<li><a href="/library/{c.id}">{c.title}</a> <span class="muted small">{TYPE_LABELS[c.type] ?? c.type}</span></li>{/each}</ul>
    {/if}

    {#if r.relations.length || data.incoming.length}
      <div class="bar-heading"><h2>Relations</h2></div>
      <dl class="rels">
        {#each r.relations as x}
          <dt>{RELATION_LABELS[x.type]?.[0] ?? x.type}</dt>
          <dd><Value v={x.target} titles={t} />{#if x.role}<span class="muted">, {x.role}</span>{/if}{#if x.note}<span class="muted"> · {x.note}</span>{/if}
            {#if x.tags?.status}<span class="chip small" data-status={x.tags.status}>{x.tags.status}</span>{/if}
            {#if x.tags?.visibility && x.tags.visibility.level !== 'players'}<span class="gm-flag">GM</span>{/if}</dd>
        {/each}
        {#each groupedIncoming as [label, xs]}
          <dt>{label}</dt>
          <dd>{#each xs as x, i}{i ? ', ' : ''}<a href="/library/{x.src}">{x.src_title}</a>{#if x.role}<span class="muted"> ({x.role})</span>{/if}{/each}</dd>
        {/each}
      </dl>
    {/if}

    {#if r.notes}
      <div class="bar-heading"><h2>Notes</h2></div>
      <p class="notes">{r.notes}</p>
    {/if}

    {#if r.see_also.length}
      <div class="bar-heading"><h2>See also</h2></div>
      <ul>{#each r.see_also as s}<li><Value v={typeof s === 'string' ? s : s.ref} titles={t} />{#if typeof s !== 'string' && s.note}<span class="muted"> · {s.note}</span>{/if}</li>{/each}</ul>
    {/if}

    {#if data.citedBy.length}
      <div class="bar-heading"><h2>Cited by ({data.citedBy.length})</h2></div>
      <ul class="cols">{#each data.citedBy as c}<li><a href="/library/{c.id}">{c.title}</a></li>{/each}</ul>
    {/if}

    <div class="bar-heading"><h2>What links here ({data.backlinks.length})</h2></div>
    {#if data.backlinks.length}
      <ul class="cols">{#each data.backlinks as b}<li><a href="/library/{b.id}">{b.title}</a> <span class="muted small">{TYPE_LABELS[b.type] ?? b.type}</span></li>{/each}</ul>
    {:else}<p class="muted">Nothing links here yet.</p>{/if}

    {#if r.tags.sources?.length}
      <div class="bar-heading"><h2>Sources</h2></div>
      <ul>{#each r.tags.sources as s}<li><Value v={s.source} titles={t} />{s.section ? ` §${s.section}` : ''}{s.page ? `, p.${s.page}` : ''}{s.revision_id ? ` (rev ${s.revision_id})` : ''}</li>{/each}</ul>
    {/if}

    {#if data.pending.length}
      <div class="bar-heading" id="pending"><h2>Pending wiki imports</h2></div>
      <p class="muted">Candidate facts waiting to be merged or rejected (Adjudication, Phase 3).</p>
      <ul>{#each data.pending as p}<li><Value v={p} titles={t} /></li>{/each}</ul>
    {/if}

    <footer class="catbar">
      {#if data.categories.length}
        <span class="display">Categories</span>
        {#each data.categories as c}<a class="pill quiet" href="/library/{c}">{title(c)}</a>{/each}
      {/if}
      <span class="file mono muted">{data.path}</span>
    </footer>
  </div>
</div>

<style>
  .crumbs { display: flex; flex-wrap: wrap; gap: 6px; font-family: var(--font-display); text-transform: uppercase; letter-spacing: 0.05em; font-size: 0.9rem; margin-bottom: var(--space-2); color: var(--color-text-muted); }
  .kind { color: var(--color-frame-4); text-transform: uppercase; letter-spacing: 0.08em; }
  .tags { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
  .pending { font-family: var(--font-display); text-transform: uppercase; font-size: var(--size-label); letter-spacing: 0.05em; }
  .aliases { margin: var(--space-2) 0 0; font-size: 0.95rem; }
  .article { display: grid; grid-template-columns: minmax(0, 1fr) 320px; gap: var(--space-6); margin-top: var(--space-4); }
  .infobox { grid-column: 2; grid-row: 1; align-self: start; background: var(--color-panel); border-radius: var(--shape-elbow-inner-radius) 0 0 0; overflow: hidden; }
  .body { grid-column: 1; grid-row: 1; min-width: 0; }
  .ib-head { background: var(--color-frame-1); color: var(--color-on-frame); text-transform: uppercase; letter-spacing: 0.05em; font-size: 1.2rem; padding: 8px 14px 6px; text-align: right; }
  .lens { font-size: 0.85rem; padding: 6px 14px; color: var(--color-text-muted); border-bottom: 2px solid var(--color-bg); }
  .lens strong { color: var(--color-frame-4); }
  .infobox dl { display: grid; grid-template-columns: max-content 1fr; gap: 6px 12px; padding: 10px 14px; margin: 0; }
  .infobox dt { font-family: var(--font-display); text-transform: uppercase; letter-spacing: 0.04em; color: var(--color-frame-4); font-size: 0.85rem; padding-top: 3px; }
  .infobox dd { margin: 0; overflow-wrap: anywhere; }
  .infobox :global(.statblock) { margin: 0; }
  .varies { font-size: 0.8rem; color: var(--color-alert-yellow); }
  .summary { font-size: 1.15rem; max-width: var(--size-measure); margin-top: 0; }
  .facts { list-style: none; padding: 0; margin: 0; max-width: var(--size-measure); }
  .facts li { background: var(--color-panel); border-left: var(--shape-gap) solid var(--color-frame-3); padding: 8px 14px; margin-bottom: 6px; }
  .facts li.dim { opacity: 0.6; border-left-color: var(--color-text-muted); }
  .facts li:target { outline: 2px solid var(--color-frame-1); }
  .facts p { margin: 6px 0 4px; }
  .fact-tags { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; font-size: var(--size-label); }
  .applied { font-family: var(--font-display); text-transform: uppercase; letter-spacing: 0.05em; color: var(--color-frame-1); font-size: 0.8rem; }
  .fact-meta { display: flex; flex-wrap: wrap; gap: 4px 16px; color: var(--color-text-muted); }
  .reveal { color: var(--color-alert-yellow); }
  .small { font-size: 0.85rem; }
  .chip.small { font-size: 0.68rem; padding: 3px 7px 2px; margin-left: 4px; }
  .details { max-width: var(--size-measure); }
  .cols { columns: 2 260px; padding-left: 1.1em; margin: 0; }
  .cols li { break-inside: avoid; margin-bottom: 2px; }
  .rels { display: grid; grid-template-columns: max-content 1fr; gap: 4px 16px; max-width: var(--size-measure); }
  .rels dt { font-family: var(--font-display); text-transform: uppercase; letter-spacing: 0.04em; color: var(--color-frame-4); font-size: 0.9rem; padding-top: 2px; }
  .rels dd { margin: 0; }
  .notes { max-width: var(--size-measure); white-space: pre-line; }
  .catbar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-top: var(--space-8); padding-top: var(--space-3); border-top: 4px solid var(--color-frame-4); }
  .catbar .display { color: var(--color-frame-4); text-transform: uppercase; letter-spacing: 0.05em; }
  .file { margin-left: auto; font-size: 0.75rem; }
  .ws-flag { font-family: var(--font-display); text-transform: uppercase; letter-spacing: 0.06em; font-size: 0.75rem; padding: 2px 8px 1px; background: var(--color-frame-2); color: #000; border-radius: 3px; }
  .gallery { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: var(--space-3); margin: var(--space-4) 0; max-width: var(--size-measure); }
  .gallery figure { margin: 0; background: var(--color-panel); border-top: 4px solid var(--color-frame-3); }
  .gallery img { display: block; width: 100%; height: 160px; object-fit: cover; }
  .gallery figcaption { padding: 6px 10px; font-size: 0.85rem; }
  @media (max-width: 1000px) {
    .article { grid-template-columns: minmax(0, 1fr); }
    .infobox, .body { grid-column: 1; grid-row: auto; }
  }
</style>
