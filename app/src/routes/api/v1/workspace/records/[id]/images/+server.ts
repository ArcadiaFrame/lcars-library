import type { RequestHandler } from './$types';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fail, ok } from '$lib/server/api';
import { writeGuard } from '$lib/server/guard';
import { runTool } from '$lib/server/workspace';

const MAX = 20 * 1024 * 1024;

// Upload a picture (e.g. an ASTRA screenshot): multipart form with "file", optional
// "caption", "credit" and "visibility" (gm | players; default gm until revealed).
export const POST: RequestHandler = async (event) => {
  const denied = writeGuard(event);
  if (denied) return denied;
  const form = await event.request.formData().catch(() => null);
  const file = form?.get('file');
  if (!(file instanceof File) || !file.size) return fail(400, 'Send the picture as the "file" field.');
  if (file.size > MAX) return fail(413, 'Pictures up to 20 MB.');
  const dir = mkdtempSync(join(tmpdir(), 'lcars-upload-'));
  try {
    const name = file.name.replace(/[^A-Za-z0-9._ -]/g, '-') || 'image.png';
    const path = join(dir, name);
    writeFileSync(path, Buffer.from(await file.arrayBuffer()));
    const r = await runTool('attach', {
      id: event.params.id, file: path, name,
      caption: String(form!.get('caption') ?? '') || undefined,
      credit: String(form!.get('credit') ?? '') || undefined,
      visibility: form!.get('visibility') === 'players' ? 'players' : 'gm'
    });
    return r.ok ? ok(r) : fail(422, [r.error, ...(r.problems ?? [])].filter(Boolean).join('\n'));
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
};
