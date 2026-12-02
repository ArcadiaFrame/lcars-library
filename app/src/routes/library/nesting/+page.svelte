<script lang="ts">
  import TreeNode from '$lib/components/TreeNode.svelte';
  import { TYPE_LABELS } from '$lib/types';
  let { data } = $props();
</script>

<svelte:head><title>Library · Nesting</title></svelte:head>

<h1>Nesting</h1>
<p class="muted lede">Places, organizations and categories as trees. A record nests under its parent from its own fields (<code>parent</code>, <code>region</code>, <code>system</code>, <code>located_in</code>, <code>bodies</code>) or a <code>located-in</code> / <code>part-of</code> / <code>subordinate-to</code> relation.</p>

{#each data.trees as tree}
  <div class="bar-heading"><h2>{tree.label} ({tree.total})</h2></div>
  {#if tree.nested.length}
    <ul class="tree">{#each tree.nested as n (n.id)}<TreeNode node={n} />{/each}</ul>
  {/if}
  {#if tree.loose.length}
    <h3>Not placed yet ({tree.loose.length})</h3>
    <p class="muted small">No parent field or relation yet.{tree.key === 'places' ? ' Where the wiki gave a location in words, it is shown so the right parent is easy to add.' : ''}</p>
    <ul class="loose">
      {#each tree.loose as n (n.id)}
        <li><a href="/library/{n.id}">{n.title}</a> <span class="t">{TYPE_LABELS[n.type] ?? n.type}</span>{#if n.gm} <span class="gm-flag">GM</span>{/if}
          {#if n.location}<div class="loc muted">{n.location}</div>{/if}</li>
      {/each}
    </ul>
  {/if}
{/each}

<style>
  .lede { max-width: var(--size-measure); }
  .tree { list-style: none; padding: 0; margin: 0; }
  .loose { columns: 2 320px; padding-left: 1.1em; }
  .loose li { break-inside: avoid; margin-bottom: 6px; }
  .loc { font-size: 0.82rem; line-height: 1.35; }
  .t { font-family: var(--font-display); text-transform: uppercase; letter-spacing: 0.04em; font-size: 0.75rem; color: var(--color-text-muted); }
  .small { font-size: 0.9rem; }
</style>
