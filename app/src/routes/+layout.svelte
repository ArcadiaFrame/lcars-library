<script lang="ts">
  import '@fontsource/antonio/400.css';
  import '@fontsource/antonio/600.css';
  import '@fontsource/atkinson-hyperlegible/400.css';
  import '@fontsource/atkinson-hyperlegible/700.css';
  import '@fontsource/jetbrains-mono/400.css';
  import '../../../design/tokens.css';
  import '$lib/styles/lcars.css';
  import { page } from '$app/state';

  let { data, children } = $props();

  // Modules from the roadmap; later ones show their phase. The GM screen shows in GM view only.
  const modules = [
    { href: '/library', label: 'Library', code: '01', phase: 0 },
    { href: '/library/nesting', label: 'Nesting', code: '01-2', phase: 0, sub: true },
    { href: '/gm', label: 'GM screen', code: '00', phase: 0, gm: true },
    { href: null, label: 'Adjudication', code: '02', phase: 3 },
    { href: null, label: 'Compendium', code: '03', phase: 4 },
    { href: null, label: 'Chronometrics', code: '04', phase: 5 },
    { href: null, label: 'Astrometrics', code: '05', phase: 6 },
    { href: null, label: 'Operations', code: '06', phase: 6 },
    { href: null, label: 'Computer', code: '07', phase: 7 }
  ];
  const active = (href: string) =>
    href === '/library'
      ? page.url.pathname === '/library' || (page.url.pathname.startsWith('/library/') && !page.url.pathname.startsWith('/library/nesting'))
      : page.url.pathname.startsWith(href);
  const back = $derived(page.url.pathname + page.url.search);
  const prefs = $derived(data.prefs);
  const stamp = $derived(data.built_at?.replace('T', ' ').replace('Z', ' UTC'));
</script>

<div class="frame" class:players={prefs.view === 'players'}>
  <a class="skip" href="#main">Skip to content</a>

  <div class="elbow top" aria-hidden="true"></div>
  <header class="topbar">
    <div class="segs" aria-hidden="true"><span class="s1"></span><span class="s2"></span><span class="s3"></span></div>
    <a class="title display" href="/">Library Computer</a>
  </header>

  <nav class="sidebar" aria-label="Modules">
    {#each modules.filter((m) => !m.gm || prefs.view === 'gm') as m}
      {#if m.href}
        <a class="mod" class:sub={m.sub} class:active={active(m.href)} href={m.href} aria-current={active(m.href) ? 'page' : undefined}>
          <span class="code">{m.code}</span><span class="lbl">{m.label}</span>
        </a>
      {:else}
        <span class="mod off" title="Arrives in Phase {m.phase}">
          <span class="code">P{m.phase}</span><span class="lbl">{m.label}</span>
        </span>
      {/if}
    {/each}
    <span class="mod filler" aria-hidden="true"></span>
  </nav>

  <main id="main" class="content">
    {#if prefs.view === 'players'}
      <div class="viewbanner" role="status">Players view: GM-only records and facts are hidden{prefs.viewLocked ? '' : ' (switch below)'}.</div>
    {/if}
    {@render children()}
  </main>

  <div class="elbow bottom" aria-hidden="true"></div>
  <footer class="bottombar">
    {#if !prefs.viewLocked}
      <form method="get" action="/prefs" data-sveltekit-reload class="ctl">
        <input type="hidden" name="back" value={back} />
        <span class="ctl-label">View</span>
        <button class="pill" name="view" value="gm" aria-pressed={prefs.view === 'gm'}>GM</button>
        <button class="pill" name="view" value="players" aria-pressed={prefs.view === 'players'}>Players</button>
      </form>
    {/if}
    <form method="get" action="/prefs" data-sveltekit-reload class="ctl">
      <input type="hidden" name="back" value={back} />
      <span class="ctl-label">Style</span>
      <button class="pill" name="era" value="tng" aria-pressed={prefs.era === 'tng'}>TNG</button>
      <button class="pill" name="era" value="tos" aria-pressed={prefs.era === 'tos'}>TOS</button>
    </form>
    <form method="get" action="/prefs" data-sveltekit-reload class="ctl lens">
      <input type="hidden" name="back" value={back} />
      <label class="ctl-label" for="lens">Read as</label>
      <select id="lens" name="lens" onchange={(e) => (e.currentTarget as HTMLSelectElement).form?.requestSubmit()}>
        {#each data.continuities as c}
          <option value={c.id} selected={prefs.lens === c.id}>{c.name}</option>
        {/each}
        <option value="all" selected={prefs.lens === 'all'}>All (raw record)</option>
      </select>
      <noscript><button class="pill">Set</button></noscript>
    </form>
    <span class="stamp mono" title="Index build time and git commit">IDX {stamp} · {data.commit}</span>
  </footer>
</div>

<style>
  .frame {
    --R: var(--shape-elbow-radius);
    --r: var(--shape-elbow-inner-radius);
    --bar: var(--shape-frame-bar);
    --side: var(--shape-sidebar);
    --gap: var(--shape-gap);
    display: grid;
    grid-template-columns: var(--side) minmax(0, 1fr);
    grid-template-rows: auto 1fr auto;
    min-height: 100vh;
    padding: var(--space-2);
    column-gap: 0;
  }
  .skip { position: absolute; left: -999px; }
  .skip:focus { left: var(--space-4); top: var(--space-4); z-index: 10; background: var(--color-bg); padding: 4px 8px; }

  /* Elbows: the outer curve is a border radius; the inner curve is a radial
     gradient on a square sitting in the corner next to the bar. TOS tokens set
     both radii to 0, which turns them into plain square corners. */
  .elbow { background: var(--color-frame-1); position: relative; min-height: calc(var(--bar) + var(--r) + 20px); }
  .elbow.top { border-top-left-radius: var(--R); grid-column: 1; grid-row: 1; margin-bottom: var(--gap); }
  .elbow.bottom { border-bottom-left-radius: var(--R); grid-column: 1; grid-row: 3; margin-top: var(--gap); background: var(--color-frame-2); }
  .elbow::after { content: ''; position: absolute; left: 100%; width: var(--r); height: var(--r); }
  .elbow.top::after { top: var(--bar); background: radial-gradient(circle at 100% 100%, transparent calc(var(--r) - 0.5px), var(--color-frame-1) var(--r)); }
  .elbow.bottom::after { bottom: var(--bar); background: radial-gradient(circle at 100% 0%, transparent calc(var(--r) - 0.5px), var(--color-frame-2) var(--r)); }

  .topbar { grid-column: 2; grid-row: 1; display: flex; align-items: flex-start; gap: var(--gap); }
  .segs { flex: 1; display: flex; gap: var(--gap); height: var(--bar); }
  .segs span { height: var(--bar); }
  .segs .s1 { flex: 5; background: var(--color-frame-1); }
  .segs .s2 { flex: 1; background: var(--color-frame-4); }
  .segs .s3 { flex: 2; background: var(--color-frame-3); }
  .title {
    font-size: clamp(1.6rem, 4vw, 2.6rem); line-height: 1; color: var(--color-frame-1); text-decoration: none;
    margin-top: -4px; padding: 0 var(--space-2); white-space: nowrap;
  }
  .title::after { content: ''; display: inline-block; width: 28px; height: var(--bar); margin-left: var(--gap);
    background: var(--color-frame-1); border-radius: 0 var(--shape-pill-radius) var(--shape-pill-radius) 0; vertical-align: top; margin-top: 4px; }

  .sidebar { grid-column: 1; grid-row: 2; display: flex; flex-direction: column; gap: var(--gap); }
  .mod {
    display: flex; flex-direction: column; justify-content: flex-end; align-items: flex-end;
    min-height: 58px; padding: 4px 10px 4px 8px;
    background: var(--color-frame-3); color: var(--color-on-frame);
    font-family: var(--font-display); text-transform: uppercase; letter-spacing: 0.05em; text-decoration: none;
    line-height: 1.1;
  }
  .mod .code { font-size: 0.72rem; opacity: 0.8; }
  .mod .lbl { font-size: 1.05rem; }
  .mod:nth-child(3n + 2) { background: var(--color-frame-4); }
  .mod:nth-child(3n) { background: var(--color-frame-2); }
  .mod.sub { min-height: 40px; margin-left: 22px; background: var(--color-frame-4); }
  .mod.active { background: var(--color-frame-1); }
  a.mod:hover { filter: brightness(1.15); color: var(--color-on-frame); }
  .mod.off { opacity: 0.45; cursor: not-allowed; }
  .mod.filler { flex: 1; min-height: 20px; background: var(--color-frame-2); }

  .content { grid-column: 2; grid-row: 2; padding: calc(var(--r) + var(--space-2)) var(--space-6) var(--space-8) calc(var(--r) + var(--space-2)); min-width: 0; }
  .viewbanner {
    font-family: var(--font-display); text-transform: uppercase; letter-spacing: 0.05em;
    background: var(--color-alert-yellow); color: #000; padding: 4px 12px; margin-bottom: var(--space-4);
    border-radius: var(--shape-pill-radius); display: inline-block;
  }

  .bottombar {
    grid-column: 2; grid-row: 3; display: flex; flex-wrap: wrap; align-items: flex-end; gap: var(--space-2) var(--space-4);
    border-bottom: var(--bar) solid var(--color-frame-2); padding: var(--space-2) 0 var(--space-2) var(--space-4);
  }
  .ctl { display: flex; align-items: center; gap: 4px; }
  .ctl-label { font-family: var(--font-display); text-transform: uppercase; letter-spacing: 0.06em; font-size: var(--size-label); color: var(--color-frame-4); margin-right: 4px; }
  .stamp { margin-left: auto; font-size: 0.75rem; color: var(--color-text-muted); padding-right: var(--space-2); }

  /* iPad portrait / phone: the frame folds into a top strip. */
  @media (max-width: 700px) {
    .frame { grid-template-columns: minmax(0, 1fr); grid-template-rows: auto auto 1fr auto; padding: var(--space-2); }
    .elbow { display: none; }
    .topbar { grid-column: 1; grid-row: 1; }
    .title { font-size: 1.5rem; }
    .sidebar { grid-column: 1; grid-row: 2; flex-direction: row; overflow-x: auto; margin: var(--gap) 0; }
    .mod { min-height: 44px; min-width: 96px; }
    .mod.sub { margin-left: 0; min-height: 44px; }
    .mod.off, .mod.filler { display: none; }
    .content { grid-column: 1; grid-row: 3; padding: var(--space-4) var(--space-4) var(--space-6); }
    .bottombar { grid-column: 1; grid-row: 4; padding-left: 0; }
    .stamp { margin-left: 0; }
  }
</style>
