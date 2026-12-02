import { error } from '@sveltejs/kit';
import type { PageServerLoad } from './$types';
import { editorData } from '$lib/server/editor';
import { workspaceSettings } from '$lib/server/workspace';
export const load: PageServerLoad = async (event) => {
  const type = event.url.searchParams.get('type') ?? 'note';
  if (!/^[a-z-]+$/.test(type)) error(400, 'Bad type.');
  return { ...editorData(event, null, type), defaultContinuity: workspaceSettings().defaultContinuity };
};
