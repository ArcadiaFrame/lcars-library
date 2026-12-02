import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vite';

export default defineConfig({
  plugins: [sveltekit()],
  // node:sqlite is built into Node 22.13+; never bundle it.
  ssr: { external: ['node:sqlite'] },
  server: { fs: { allow: ['..'] }, port: 5173 },
  preview: { port: 4173 }
});
