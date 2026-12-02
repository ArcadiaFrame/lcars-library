import adapter from '@sveltejs/adapter-node';
import { vitePreprocess } from '@sveltejs/vite-plugin-svelte';

/** @type {import('@sveltejs/kit').Config} */
export default {
  preprocess: vitePreprocess(),
  kit: {
    adapter: adapter({ out: 'build' }),
    // Behind plain http on a LAN, adapter-node guesses an https origin and Kit's own check
    // refuses every upload. Writes go through writeGuard instead, which compares Origin
    // with Host and only takes JSON or multipart; there are no form actions.
    csrf: { trustedOrigins: ['*'] }
  }
};
