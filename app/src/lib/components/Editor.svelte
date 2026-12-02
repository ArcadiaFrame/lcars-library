<script lang="ts">
  // GM editor (spec 10): Kanka-style form over a workspace record. Saves through the
  // write API, which validates and rebuilds the index; a refused save shows why.
  import { goto } from '$app/navigation';
  import { parse, stringify } from 'yaml';
  import RefInput from './RefInput.svelte';
  import { FIELDS, NEW_LABELS, type Field } from '$lib/gmfields';
  import { RELATION_LABELS, TYPE_LABELS } from '$lib/types';
  import { untrack } from 'svelte';
  let { data: props }: { data: any } = $props();
  // The form is seeded once; the pages key the editor by record so navigation remakes it.
  const data = untrack(() => props);
  const orig = data.record ?? {};
  const type: string = data.type;
  const fields: Field[] = FIELDS[type] ?? [];
  // Field keys may be dotted ('name.given'): they read and write inside a nested object.
  const getPath = (o: any, key: string) => key.split('.').reduce((v, k) => (v == null ? v : v[k]), o);
  const setPath = (o: any, key: string, v: any) => {
    const ks = key.split('.');
    let cur = o;
    for (const k of ks.slice(0, -1)) cur = cur[k] && typeof cur[k] === 'object' ? cur[k] : (cur[k] = {});
    cur[ks[ks.length - 1]] = v;
  };

  // ---- form state
  let title = $state(orig.title ?? '');
  let aliases = $state((orig.aliases ?? []).join(', '));
  let summary = $state(orig.summary ?? '');
  let body = $state(String(data.body ?? '').replace(/^<!--[\s\S]*?-->\s*/, ''));
  const t0 = orig.tags ?? {};
  let status = $state(t0.status ?? 'carrington');
  let continuity = $state<string[]>(t0.continuity ?? data.defaultContinuity ?? ['polis-legacy']);
  let visibility = $state<string>(t0.visibility?.level ?? 'gm');
  let yearFrom = $state<string>(t0.date_range?.from?.year != null ? String(t0.date_range.from.year) : '');
  let yearTo = $state<string>(t0.date_range?.to?.year != null ? String(t0.date_range.to.year) : '');

  const d0 = orig.data ?? {};
  const toForm = (f: Field, v: any): any => {
    if (v == null) return f.kind === 'refs' || f.kind === 'list' ? [] : f.kind === 'bool' ? false : '';
    if (f.kind === 'year') return v?.year != null ? String(v.year) : '';
    if (f.kind === 'int') return String(v);
    return v;
  };
  let values = $state<Record<string, any>>(Object.fromEntries(fields.map((f) => [f.key, toForm(f, getPath(d0, f.key))])));
  // Everything the form doesn't show stays editable as YAML (e.g. name.full, service_record).
  const rest = structuredClone(d0);
  for (const f of fields) {
    const ks = f.key.split('.');
    const parent = getPath(rest, ks.slice(0, -1).join('.')) ?? (ks.length === 1 ? rest : null);
    if (parent && typeof parent === 'object') delete parent[ks[ks.length - 1]];
    if (ks.length > 1 && parent && !Object.keys(parent).length) delete rest[ks[0]];
  }
  let otherYaml = $state(Object.keys(rest).length ? stringify(rest) : '');

  let relations = $state<{ type: string; target: string; note: string; role: string; extra: any }[]>(
    (orig.relations ?? []).map((r: any) => ({ type: r.type, target: r.target, note: r.note ?? '', role: r.role ?? '', extra: r }))
  );
  let images = $state<{ file: string; caption: string; credit: string; level: string; extra: any }[]>(
    (orig.images ?? []).map((i: any) => ({ file: i.file, caption: i.caption ?? '', credit: i.credit ?? '', level: i.tags?.visibility?.level ?? 'inherit', extra: i }))
  );

  let busy = $state(false);
  let msg = $state('');
  let error = $state('');
  let upFile = $state<FileList | null>(null);
  let upCaption = $state('');
  let upCredit = $state('ASTRA screenshot');
  let upVis = $state('gm');

  // ---- build the record
  function fromForm(f: Field, v: any): any {
    if (f.kind === 'refs') return (v as string[]).map((s) => s.trim()).filter(Boolean);
    if (f.kind === 'list') return (typeof v === 'string' ? v.split(',') : v).map((s: string) => s.trim()).filter(Boolean);
    if (f.kind === 'year') return v === '' ? undefined : { year: Number(v) };
    if (f.kind === 'int') return v === '' ? undefined : Number(v);
    if (f.kind === 'bool') return v ? true : undefined;
    return typeof v === 'string' ? (v.trim() || undefined) : v;
  }
  function build() {
    let extra: Record<string, any> = {};
    if (otherYaml.trim()) {
      extra = parse(otherYaml);
      if (!extra || typeof extra !== 'object' || Array.isArray(extra)) throw new Error('Other details must be YAML key: value pairs.');
    }
    const dataOut: Record<string, any> = { ...extra };
    for (const f of fields) {
      const v = fromForm(f, values[f.key]);
      if (v !== undefined && !(Array.isArray(v) && !v.length)) setPath(dataOut, f.key, v);
    }
    const date_range: any = {};
    if (yearFrom) date_range.from = { year: Number(yearFrom) };
    if (yearTo) date_range.to = { year: Number(yearTo) };
    const rec: any = {
      ...orig,
      type, title: title.trim(),
      summary: summary.trim() || undefined,
      aliases: aliases.split(',').map((s: string) => s.trim()).filter(Boolean),
      tags: { ...t0, status, continuity, date_range, visibility: { ...(t0.visibility ?? {}), level: visibility } },
      data: dataOut,
      relations: relations.filter((r) => r.type && r.target.trim()).map((r) => {
        const out: any = { ...r.extra, type: r.type, target: r.target.trim() };
        if (r.note.trim()) out.note = r.note.trim(); else delete out.note;
        if (r.role.trim()) out.role = r.role.trim(); else delete out.role;
        return out;
      }),
      images: images.map((i) => {
        const out: any = { ...i.extra, file: i.file };
        for (const k of ['caption', 'credit'] as const) { if (i[k].trim()) out[k] = i[k].trim(); else delete out[k]; }
        if (i.level === 'inherit') { if (out.tags) { delete out.tags.visibility; if (!Object.keys(out.tags).length) delete out.tags; } }
        else out.tags = { ...(out.tags ?? {}), visibility: { level: i.level } };
        return out;
      })
    };
    for (const k of ['aliases', 'relations', 'images'] as const) if (!rec[k].length) delete rec[k];
    if (!t0.sources) delete rec.tags.sources;   // the server fills the workspace source
    delete rec.article;                          // the body below decides
    if (!data.id) delete rec.id;
    return rec;
  }

  async function save() {
    error = ''; msg = '';
    let rec;
    try { rec = build(); } catch (e) { error = (e as Error).message; return; }
    if (!rec.title) { error = 'A title is needed.'; return; }
    busy = true;
    const r = await fetch(data.id ? `/api/v1/workspace/records/${data.id}` : '/api/v1/workspace/records', {
      method: data.id ? 'PUT' : 'POST', headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ record: rec, body })
    });
    const j = await r.json().catch(() => ({}));
    busy = false;
    if (!r.ok) { error = j.error?.message ?? `Not saved (${r.status}).`; return; }
    await goto(`/library/${j.id}`, { invalidateAll: true });
  }

  async function upload() {
    if (!upFile?.[0] || !data.id) return;
    busy = true; error = '';
    const form = new FormData();
    form.set('file', upFile[0]);
    form.set('caption', upCaption);
    form.set('credit', upCredit);
    form.set('visibility', upVis);
    const r = await fetch(`/api/v1/workspace/records/${data.id}/images`, { method: 'POST', body: form });
    const j = await r.json().catch(() => ({}));
    busy = false;
    if (!r.ok) { error = j.error?.message ?? `Upload failed (${r.status}).`; return; }
    images = [...images, { file: j.image, caption: upCaption, credit: upCredit, level: upVis, extra: { file: j.image } }];
    upCaption = ''; upFile = null;
    msg = `Added ${j.image}.`;
  }

  async function remove() {
    if (!data.id || !confirm(`Delete ${title}? Git keeps the old version.`)) return;
    busy = true;
    const r = await fetch(`/api/v1/workspace/records/${data.id}`, { method: 'DELETE', headers: { 'content-type': 'application/json' } });
    busy = false;
    if (r.ok) await goto('/gm', { invalidateAll: true });
    else error = (await r.json().catch(() => ({}))).error?.message ?? 'Not deleted.';
  }

  const relTypes = Object.keys(RELATION_LABELS);
  const label = (id: string) => data.titles?.[id]?.title;
</script>

<nav class="crumbs"><a href="/gm">GM screen</a> › {data.id ? 'Edit' : 'New'} {NEW_LABELS[type] ?? TYPE_LABELS[type] ?? type}</nav>
<h1>{title || `New ${(NEW_LABELS[type] ?? type).toLowerCase()}`}</h1>

<form class="ed" onsubmit={(e) => { e.preventDefault(); save(); }}>
  <section class="main">
    <label class="row"><span>Title</span><input bind:value={title} required /></label>
    <label class="row"><span>Also known as</span><input bind:value={aliases} placeholder="comma-separated" /></label>
    <label class="row"><span>Summary</span><input bind:value={summary} placeholder="One or two sentences for cards and search" /></label>

    {#if fields.length}
      <div class="bar-heading"><h2>Details</h2></div>
      {#each fields as f}
        <div class="row">
          <span>{f.label}{#if f.hint}<small class="muted"> {f.hint}</small>{/if}</span>
          {#if f.kind === 'ref'}
            <div><RefInput bind:value={values[f.key]} of={f.of ?? []} />{#if label(values[f.key])}<small class="muted">{label(values[f.key])}</small>{/if}</div>
          {:else if f.kind === 'refs'}
            <div class="multi">
              {#each values[f.key] as _, i}
                <div class="mrow"><RefInput bind:value={values[f.key][i]} of={f.of ?? []} /><button type="button" class="x" aria-label="Remove" onclick={() => values[f.key].splice(i, 1)}>×</button></div>
              {/each}
              <button type="button" class="pill quiet" onclick={() => values[f.key].push('')}>Add</button>
            </div>
          {:else if f.kind === 'enum'}
            <select bind:value={values[f.key]}><option value="">—</option>{#each f.options ?? [] as o}<option value={o}>{o}</option>{/each}</select>
          {:else if f.kind === 'bool'}
            <input type="checkbox" bind:checked={values[f.key]} />
          {:else if f.kind === 'longtext'}
            <textarea rows="3" bind:value={values[f.key]}></textarea>
          {:else if f.kind === 'list'}
            <input value={(Array.isArray(values[f.key]) ? values[f.key] : []).join(', ')} oninput={(e) => (values[f.key] = (e.currentTarget as HTMLInputElement).value.split(','))} />
          {:else}
            <input type={f.kind === 'date' ? 'date' : f.kind === 'year' || f.kind === 'int' ? 'number' : 'text'} bind:value={values[f.key]} />
          {/if}
        </div>
      {/each}
    {/if}

    <div class="bar-heading"><h2>Article</h2></div>
    <textarea class="body" rows="14" bind:value={body} placeholder="## In-universe&#10;&#10;Markdown. Link with [[person.spock|Spock]]. Put spoilers in a ::: gm ... ::: block."></textarea>

    <div class="bar-heading"><h2>Relations</h2></div>
    {#each relations as r, i}
      <div class="rel">
        <select bind:value={r.type}>{#each relTypes as t}<option value={t}>{RELATION_LABELS[t][0]}</option>{/each}</select>
        <RefInput bind:value={r.target} />
        <input bind:value={r.role} placeholder="role" />
        <input bind:value={r.note} placeholder="note" />
        <button type="button" class="x" aria-label="Remove relation" onclick={() => relations.splice(i, 1)}>×</button>
      </div>
    {/each}
    <button type="button" class="pill quiet" onclick={() => relations.push({ type: 'related-to', target: '', note: '', role: '', extra: {} })}>Add relation</button>

    <div class="bar-heading"><h2>Pictures</h2></div>
    {#if images.length}
      <div class="imgs">
        {#each images as img, i}
          <figure>
            {#if data.id}<img src="/media/{data.id}/{encodeURIComponent(img.file)}" alt={img.caption || img.file} />{/if}
            <input bind:value={img.caption} placeholder="caption" />
            <input bind:value={img.credit} placeholder="credit" />
            <select bind:value={img.level}>
              <option value="inherit">Same as entry</option><option value="gm">GM only</option><option value="players">Players see it</option>
            </select>
            <button type="button" class="pill quiet" onclick={() => images.splice(i, 1)}>Remove from entry</button>
          </figure>
        {/each}
      </div>
    {/if}
    {#if data.id}
      <div class="upload">
        <input type="file" accept="image/png,image/jpeg,image/webp,image/gif" bind:files={upFile} />
        <input bind:value={upCaption} placeholder="caption" />
        <input bind:value={upCredit} placeholder="credit" />
        <select bind:value={upVis}><option value="gm">GM only</option><option value="players">Players see it</option></select>
        <button type="button" class="pill" disabled={busy || !upFile?.length} onclick={upload}>Add picture</button>
      </div>
      <p class="muted small">ASTRA screenshots of a system or planet go here. Pictures added are saved right away; other changes need Save.</p>
    {:else}
      <p class="muted small">Save the entry first, then add pictures.</p>
    {/if}

    <details class="other">
      <summary class="display">Other details (YAML)</summary>
      <p class="muted small">Any other field the {type} schema allows (e.g. service record, STA stats).</p>
      <textarea class="mono" rows="8" bind:value={otherYaml} spellcheck="false"></textarea>
    </details>
  </section>

  <aside class="side">
    <div class="box">
      <div class="display boxhead">Who can see it</div>
      <label><input type="radio" bind:group={visibility} value="gm" /> GM only</label>
      <label><input type="radio" bind:group={visibility} value="players" /> Players (revealed)</label>
    </div>
    <div class="box">
      <div class="display boxhead">Status</div>
      <select bind:value={status}>{#each data.statuses as s}<option value={s.id} title={s.meaning}>{s.label}</option>{/each}</select>
      {#if ['adopted', 'adapted', 'not-in-carrington'].includes(status)}<p class="muted small">This status needs a ruling (only you rule): set <code>ruling</code> under Other details or pick another.</p>{/if}
    </div>
    <div class="box">
      <div class="display boxhead">Continuity</div>
      {#each data.continuities as c}
        <label><input type="checkbox" bind:group={continuity} value={c.id} /> {c.name}</label>
      {/each}
    </div>
    <div class="box">
      <div class="display boxhead">When (years)</div>
      <div class="yrs"><input type="number" bind:value={yearFrom} placeholder="from" /> – <input type="number" bind:value={yearTo} placeholder="to" /></div>
    </div>
    <div class="actions">
      <button class="pill on" disabled={busy}>{busy ? 'Saving…' : 'Save'}</button>
      <a class="pill quiet" href={data.id ? `/library/${data.id}` : '/gm'}>Cancel</a>
      {#if data.id}<button type="button" class="pill delete" disabled={busy} onclick={remove}>Delete</button>{/if}
    </div>
    {#if error}<pre class="err" role="alert">{error}</pre>{/if}
    {#if msg}<p class="ok" role="status">{msg}</p>{/if}
  </aside>
</form>

<style>
  .crumbs { font-family: var(--font-display); text-transform: uppercase; letter-spacing: 0.05em; color: var(--color-text-muted); margin-bottom: var(--space-2); }
  .ed { display: grid; grid-template-columns: minmax(0, 1fr) 280px; gap: var(--space-6); align-items: start; }
  .main { min-width: 0; max-width: 860px; }
  .row { display: grid; grid-template-columns: 170px minmax(0, 1fr); gap: var(--space-3); align-items: start; margin-bottom: var(--space-2); }
  .row > span { font-family: var(--font-display); text-transform: uppercase; letter-spacing: 0.04em; color: var(--color-frame-4); padding-top: 6px; }
  .row small { text-transform: none; letter-spacing: 0; font-family: var(--font-body); display: block; }
  input:not([type='checkbox']):not([type='radio']):not([type='file']), textarea, select {
    width: 100%; font: inherit; color: var(--color-text); background: var(--color-bg); border: 2px solid var(--color-frame-3); border-radius: 6px; padding: 4px 10px;
  }
  textarea.body { font-family: var(--font-mono); font-size: 0.92rem; line-height: 1.5; }
  .multi { display: flex; flex-direction: column; gap: 4px; align-items: flex-start; }
  .mrow { display: flex; gap: 4px; width: 100%; }
  .x { background: var(--color-alert-red); color: #000; border: 0; border-radius: 999px; width: 28px; cursor: pointer; font-size: 1.1rem; flex: none; }
  .rel { display: grid; grid-template-columns: 150px minmax(0, 1.3fr) 0.7fr 1fr 28px; gap: 4px; margin-bottom: 4px; }
  .imgs { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: var(--space-3); }
  .imgs figure { margin: 0; display: flex; flex-direction: column; gap: 4px; background: var(--color-panel); padding: 6px; }
  .imgs img { width: 100%; height: 120px; object-fit: cover; }
  .upload { display: grid; grid-template-columns: 1.3fr 1fr 1fr 130px auto; gap: 4px; align-items: center; margin-top: var(--space-2); }
  .other { margin-top: var(--space-6); }
  .other summary { cursor: pointer; color: var(--color-frame-2); text-transform: uppercase; letter-spacing: 0.05em; }
  .side { position: sticky; top: var(--space-2); display: flex; flex-direction: column; gap: var(--space-3); }
  .box { background: var(--color-panel); border-left: var(--shape-gap) solid var(--color-frame-2); padding: 8px 12px; display: flex; flex-direction: column; gap: 4px; }
  .boxhead { color: var(--color-frame-2); text-transform: uppercase; letter-spacing: 0.05em; }
  .yrs { display: flex; gap: 6px; align-items: center; }
  .actions { display: flex; flex-wrap: wrap; gap: 6px; }
  .pill.delete { background: var(--color-alert-red); }
  .err { color: var(--color-alert-red); white-space: pre-wrap; font-size: 0.85rem; background: var(--color-panel); padding: 8px; margin: 0; }
  .ok { color: var(--color-frame-4); font-family: var(--font-mono); font-size: 0.85rem; }
  .small { font-size: 0.85rem; }
  @media (max-width: 1000px) { .ed { grid-template-columns: minmax(0, 1fr); } .side { position: static; } .rel, .upload { grid-template-columns: 1fr; } .row { grid-template-columns: 1fr; } }
</style>
