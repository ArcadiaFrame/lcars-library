<script lang="ts">
  import Editor from '$lib/components/Editor.svelte';
  let { data } = $props();
</script>
<svelte:head><title>Edit · {data.record?.title}</title></svelte:head>
{#key data.id ?? data.type}<Editor {data} />{/key}
