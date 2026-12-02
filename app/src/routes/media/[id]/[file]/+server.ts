import type { RequestHandler } from './$types';
import { error } from '@sveltejs/kit';
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { env } from 'node:process';
import { getRecord, isWorkspaceRecord, repoRoot } from '$lib/server/db';

const TYPES: Record<string, string> = { png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp', gif: 'image/gif' };

// A picture is served only if the record AND that picture are visible in this view
// (the players copy of a record has GM-only pictures removed at build time).
export const GET: RequestHandler = async ({ params, locals }) => {
  const got = getRecord(params.id, locals.prefs.view);
  const listed = got?.record.images?.some((i: { file: string }) => i.file === params.file);
  if (!got || !listed) error(404, 'No such picture.');
  const base = isWorkspaceRecord(params.id)
    ? join(env.LCARS_WORKSPACE || join(repoRoot(), 'campaign'), 'media')
    : join(repoRoot(), 'data', 'media');
  const path = join(base, params.id, params.file);
  const type = TYPES[params.file.split('.').pop()!.toLowerCase()];
  if (!type || !existsSync(path)) error(404, 'No such picture.');
  return new Response(readFileSync(path), {
    headers: { 'content-type': type, 'cache-control': 'private, max-age=60', 'x-content-type-options': 'nosniff' }
  });
};
