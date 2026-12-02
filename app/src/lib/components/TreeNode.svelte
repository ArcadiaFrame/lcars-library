<script lang="ts">
  import TreeNode from './TreeNode.svelte';
  import { TYPE_LABELS } from '$lib/types';
  let { node }: { node: any } = $props();
</script>

<li>
  {#if node.children.length}
    <details open>
      <summary><a href="/library/{node.id}">{node.title}</a> <span class="t">{TYPE_LABELS[node.type] ?? node.type}</span>{#if node.gm} <span class="gm-flag">GM</span>{/if}</summary>
      <ul>{#each node.children as c (c.id)}<TreeNode node={c} />{/each}</ul>
    </details>
  {:else}
    <a href="/library/{node.id}">{node.title}</a> <span class="t">{TYPE_LABELS[node.type] ?? node.type}</span>{#if node.gm} <span class="gm-flag">GM</span>{/if}
  {/if}
</li>

<style>
  li { margin: 3px 0; }
  ul { list-style: none; margin: 2px 0 2px 10px; padding-left: 14px; border-left: 4px solid var(--color-frame-3); }
  summary { cursor: pointer; }
  summary::marker { color: var(--color-frame-1); }
  .t { font-family: var(--font-display); text-transform: uppercase; letter-spacing: 0.04em; font-size: 0.75rem; color: var(--color-text-muted); }
</style>
