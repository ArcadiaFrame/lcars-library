<script lang="ts">
  import { page } from '$app/state';
</script>
<svelte:head><title>{page.status} · Library</title></svelte:head>
<h1>Unable to comply</h1>
<p class="display" style="color: var(--color-alert-red); font-size: 1.4rem">Error {page.status}</p>
<p>{page.error?.message}</p>
<p><a class="pill" href="/library">Return to Library</a></p>
