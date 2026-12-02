<script lang="ts">
  // STA stat block (5e.tools-style card). Shows what the record holds; values
  // marked [Guess] in the files stay marked.
  let { sta }: { sta: any } = $props();
  const blocks = $derived(Array.isArray(sta) ? sta : [sta]);
  const list = (x: any) => (Array.isArray(x) ? x.join(', ') : x);
</script>

{#each blocks as s}
  <section class="statblock" aria-label="Star Trek Adventures stats">
    <header class="display">STA {s.edition ?? ''} {s.character_type ?? s.kind ?? ''}</header>
    {#each [['attributes', 'Attributes'], ['attribute_bonuses', 'Attribute bonuses'], ['disciplines', 'Disciplines'], ['systems', 'Systems'], ['departments', 'Departments']] as [key, label]}
      {#if s[key] && typeof s[key] === 'object'}
        <div class="grid-label display">{label}</div>
        <div class="grid">
          {#each Object.entries(s[key]) as [k, v]}
            <div class="cell"><span class="k">{k}</span><span class="v mono">{v}</span></div>
          {/each}
        </div>
      {/if}
    {/each}
    <dl>
      {#each Object.entries(s).filter(([k, v]) => !['edition', 'character_type', 'kind', 'attributes', 'attribute_bonuses', 'disciplines', 'systems', 'departments', 'source'].includes(k) && v != null && typeof v !== 'object' || Array.isArray(v) && v.every((x) => typeof x !== 'object')) as [k, v]}
        <dt>{k.replace(/_/g, ' ')}</dt><dd>{list(v)}</dd>
      {/each}
    </dl>
  </section>
{/each}

<style>
  .statblock { background: var(--color-panel); border-top: 6px solid var(--color-frame-1); border-bottom: 6px solid var(--color-frame-1); padding: var(--space-3) var(--space-4); margin: var(--space-4) 0; }
  header { color: var(--color-frame-1); font-size: 1.2rem; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 6px; }
  .grid-label { color: var(--color-frame-4); text-transform: uppercase; font-size: 0.85rem; letter-spacing: 0.05em; margin-top: 6px; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(110px, 1fr)); gap: 4px; }
  .cell { display: flex; justify-content: space-between; background: var(--color-bg); padding: 2px 8px; border-left: 3px solid var(--color-frame-3); }
  .k { text-transform: capitalize; }
  dl { display: grid; grid-template-columns: max-content 1fr; gap: 2px 12px; margin: 8px 0 0; }
  dt { font-family: var(--font-display); text-transform: uppercase; letter-spacing: 0.04em; color: var(--color-frame-4); font-size: 0.85rem; padding-top: 2px; }
  dd { margin: 0; }
</style>
