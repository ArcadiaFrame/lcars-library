// The write side (spec 10). Saves go through tools/workspace.py, which validates the
// entry, writes only inside the workspace and rebuilds the index, so the files stay
// the source of truth and Python stays the only thing that writes records.
import { spawn, spawnSync } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { env } from 'node:process';
import type { RequestEvent } from '@sveltejs/kit';
import { repoRoot } from './db';

let python: string[] | null = null;
function findPython(): string[] {
  if (python) return python;
  const candidates = env.LCARS_PYTHON ? [env.LCARS_PYTHON.split(' ')]
    : process.platform === 'win32' ? [['py', '-3'], ['python'], ['python3']] : [['python3'], ['python']];
  for (const c of candidates) {
    const r = spawnSync(c[0], [...c.slice(1), '-c', 'import yaml, jsonschema'], { windowsHide: true });
    if (r.status === 0) return (python = c);
  }
  throw new Error('Python 3 with PyYAML and jsonschema is needed to save (pip install -r requirements.txt), or set LCARS_PYTHON.');
}

// One save at a time: each rebuilds the index.
let queue: Promise<unknown> = Promise.resolve();

export interface ToolResult { ok: boolean; id?: string; error?: string; problems?: string[]; image?: string; file?: string }

export function runTool(command: 'save' | 'delete' | 'attach', payload: unknown): Promise<ToolResult> {
  const job = queue.then(() => new Promise<ToolResult>((resolve) => {
    let py: string[];
    try { py = findPython(); } catch (e) { return resolve({ ok: false, error: (e as Error).message }); }
    const root = repoRoot();
    const p = spawn(py[0], [...py.slice(1), join(root, 'tools', 'workspace.py'), command], {
      cwd: root, windowsHide: true, env: { ...process.env, PYTHONIOENCODING: 'utf-8' }
    });
    let out = '', err = '';
    p.stdout.on('data', (d) => (out += d));
    p.stderr.on('data', (d) => (err += d));
    p.on('error', (e) => resolve({ ok: false, error: e.message }));
    p.on('close', () => {
      try { resolve(JSON.parse(out.trim().split('\n').at(-1) ?? '')); }
      catch { resolve({ ok: false, error: (err || out || 'workspace.py gave no answer').trim().slice(-2000) }); }
    });
    p.stdin.end(JSON.stringify(payload));
  }));
  queue = job.catch(() => undefined);
  return job;
}

export function workspaceSettings() {
  const dir = env.LCARS_WORKSPACE || join(repoRoot(), 'campaign');
  const f = join(dir, 'workspace.yaml');
  // Tiny reader for the two lists we need; the full file is read by Python.
  const text = existsSync(f) ? readFileSync(f, 'utf8') : '';
  const list = (key: string) => (text.match(new RegExp(`^\\s*${key}:\\s*\\[([^\\]]*)\\]`, 'm'))?.[1] ?? '')
    .split(',').map((s) => s.trim()).filter(Boolean);
  return { dir, createTypes: list('create_types'), defaultContinuity: list('continuity') };
}

// ---------------------------------------------------------------- who may edit
// Pre-Phase 8 rule (spec 10): never on a players-locked server; otherwise either the
// server only listens on this machine (the desktop app's own server, or HOST=127.0.0.1),
// or the client has LCARS_EDIT_TOKEN (Bearer header, or the cookie the GM screen sets).
const localOnly = ['127.0.0.1', 'localhost', '::1'].includes(env.HOST ?? '');

export function editMode(): 'local' | 'token' | 'off' {
  if (env.LCARS_VIEW === 'players') return 'off';
  if (env.LCARS_EDIT_TOKEN) return 'token';
  return localOnly ? 'local' : 'off';
}

export function canEdit(event: RequestEvent): boolean {
  const mode = editMode();
  if (mode === 'off') return false;
  if (mode === 'local') return true;
  const token = env.LCARS_EDIT_TOKEN!;
  const bearer = event.request.headers.get('authorization')?.replace(/^Bearer\s+/i, '');
  return bearer === token || event.cookies.get('lcars_edit') === token;
}

/** Writes must be JSON (so a plain cross-site form can't send one) from this site or a non-browser client. */
export function sameSiteWrite(event: RequestEvent): boolean {
  const ct = event.request.headers.get('content-type') ?? '';
  const origin = event.request.headers.get('origin');
  const host = event.request.headers.get('host');
  const originOk = !origin || (host != null && (origin === `http://${host}` || origin === `https://${host}`));
  return originOk && (ct.startsWith('application/json') || ct.startsWith('multipart/form-data'));
}
