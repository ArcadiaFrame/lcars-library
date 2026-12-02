<script lang="ts">
  // A record id field with title search (datalist). Holds the id; shows titles to pick from.
  let { value = $bindable(''), of = [] as string[], placeholder = 'Search or type an id', id = '' } = $props();
  let options = $state<{ id: string; title: string; type: string }[]>([]);
  let timer: ReturnType<typeof setTimeout>;
  const listId = `refs-${Math.random().toString(36).slice(2)}`;
  function lookup(q: string) {
    clearTimeout(timer);
    if (!q || /^[a-z-]+\.[a-z0-9-]+$/.test(q)) return;
    timer = setTimeout(async () => {
      const r = await fetch(`/api/v1/search?limit=12&q=${encodeURIComponent(q)}`).then((r) => r.json()).catch(() => null);
      options = (r?.results ?? []).filter((x: any) => !of.length || of.includes(x.type));
    }, 200);
  }
</script>

<input {id} list={listId} bind:value {placeholder} spellcheck="false" autocomplete="off" oninput={(e) => lookup((e.currentTarget as HTMLInputElement).value)} />
<datalist id={listId}>
  {#each options as o}<option value={o.id}>{o.title} ({o.type})</option>{/each}
</datalist>

<style>
  input { width: 100%; font: inherit; color: var(--color-text); background: var(--color-bg); border: 2px solid var(--color-frame-3); border-radius: 6px; padding: 4px 10px; font-family: var(--font-mono); font-size: 0.9rem; }
</style>
