<script lang="ts">
  import { invalidateAll, goto } from '$app/navigation';
  import { TYPE_LABELS } from '$lib/types';
  import { NEW_LABELS } from '$lib/gmfields';
  let { data } = $props();

  let note = $state('');
  let token = $state('');
  let msg = $state('');
  let busy = $state(false);
  const groups = $derived.by(() => {
    const g: Record<string, any[]> = {};
    for (const r of data.records) (g[r.type] ??= []).push(r);
    return Object.entries(g);
  });

  async function call(url: string, method: string, body: unknown) {
    busy = true; msg = '';
    const r = await fetch(url, { method, headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) });
    const j = await r.json().catch(() => ({}));
    busy = false;
    if (!r.ok) { msg = j.error?.message ?? `Failed (${r.status})`; return null; }
    return j;
  }
  async function quickNote() {
    const text = note.trim();
    if (!text) return;
    const title = text.split('\n')[0].slice(0, 70);
    const today = new Date().toISOString().slice(0, 10);
    const j = await call('/api/v1/workspace/records', 'POST', { record: { type: 'note', title, data: { kind: 'note', written: today } }, body: text });
    if (j) { note = ''; msg = `Saved ${j.id}.`; await invalidateAll(); }
  }
  async function reveal(id: string, level: 'gm' | 'players') {
    if (await call(`/api/v1/workspace/records/${id}`, 'PATCH', { visibility: level })) await invalidateAll();
  }
  async function unlock() {
    if (await call('/api/v1/workspace/unlock', 'POST', { token })) { token = ''; await invalidateAll(); }
  }
</script>

<svelte:head><title>GM screen</title></svelte:head>

<h1>GM screen</h1>
<p class="muted lede">Your campaign workspace (Kanka mode): personnel, places, sessions, quests and notes that you make and change here. New entries are GM-only until you reveal them to players. Everything is saved as files in <code>campaign/</code> and appears in the Library, linked both ways.</p>

{#if data.view !== 'gm'}
  <p class="panel">Switch the view to <strong>GM</strong> (bottom bar) to use the GM screen.</p>
{:else if data.editMode === 'off'}
  <p class="panel">Editing is off on this server. It is on in the desktop app's own server, or set <code>LCARS_EDIT_TOKEN</code> on a network server (see app/README.md). You can still read the workspace below.</p>
{:else if !data.canEdit}
  <form class="panel unlock" onsubmit={(e) => { e.preventDefault(); unlock(); }}>
    <label for="tok" class="display">Edit token</label>
    <input id="tok" type="password" bind:value={token} autocomplete="current-password" />
    <button class="pill on" disabled={busy}>Unlock editing</button>
  </form>
{/if}

{#if data.canEdit}
  <div class="bar-heading"><h2>Quick note</h2></div>
  <form class="quick" onsubmit={(e) => { e.preventDefault(); quickNote(); }}>
    <textarea bind:value={note} rows="3" placeholder="A line about tonight's session, an idea, a name to remember… First line becomes the title. [[person.spock|Spock]] links work."></textarea>
    <button class="pill on" disabled={busy || !note.trim()}>Save note</button>
  </form>

  <div class="bar-heading"><h2>New entry</h2></div>
  <div class="newrow">
    {#each data.createTypes as t}<a class="pill" href="/gm/new?type={t}">{NEW_LABELS[t] ?? TYPE_LABELS[t] ?? t}</a>{/each}
  </div>
{/if}
{#if msg}<p class="msg" role="status">{msg}</p>{/if}

{#if data.view === 'gm'}
  <div class="bar-heading"><h2>Workspace ({data.records.length})</h2></div>
  {#if !data.records.length}<p class="muted">Nothing here yet. Make a note or a new entry above.</p>{/if}
  {#each groups as [type, rows]}
    <h3>{TYPE_LABELS[type] ?? type}</h3>
    <table class="list">
      <tbody>
        {#each rows as r (r.id)}
          <tr>
            <td class="title"><a href="/library/{r.id}">{r.title}</a>{#if r.summary}<div class="muted sum">{r.summary}</div>{/if}</td>
            <td><span class="chip" data-status={r.status}>{r.status}</span></td>
            <td class="vis">
              {#if r.visibility === 'players'}<span class="shown">Players see it</span>{:else}<span class="gm-flag">GM only</span>{/if}
            </td>
            <td class="acts">
              {#if data.canEdit}
                <a class="pill quiet" href="/gm/edit/{r.id}">Edit</a>
                {#if r.visibility === 'players'}
                  <button class="pill quiet" disabled={busy} onclick={() => reveal(r.id, 'gm')}>Hide</button>
                {:else}
                  <button class="pill" disabled={busy} onclick={() => reveal(r.id, 'players')}>Reveal</button>
                {/if}
              {/if}
            </td>
          </tr>
        {/each}
      </tbody>
    </table>
  {/each}
{/if}

<style>
  .lede { max-width: var(--size-measure); }
  .quick { display: flex; gap: var(--space-2); align-items: flex-end; max-width: 900px; }
  textarea { flex: 1; font: inherit; color: var(--color-text); background: var(--color-panel); border: 2px solid var(--color-frame-3); border-radius: 8px; padding: 8px 12px; }
  .newrow { display: flex; flex-wrap: wrap; gap: 6px; }
  .unlock { display: flex; gap: var(--space-2); align-items: center; max-width: 600px; }
  .unlock input { flex: 1; font: inherit; color: var(--color-text); background: var(--color-bg); border: 2px solid var(--color-frame-3); border-radius: 999px; padding: 4px 12px; }
  .msg { color: var(--color-frame-4); font-family: var(--font-mono); font-size: 0.9rem; white-space: pre-wrap; }
  .sum { font-size: 0.88rem; }
  .vis, .acts { white-space: nowrap; }
  .acts { text-align: right; }
  .shown { font-family: var(--font-display); text-transform: uppercase; font-size: 0.75rem; letter-spacing: 0.06em; color: var(--status-adopted); }
</style>
