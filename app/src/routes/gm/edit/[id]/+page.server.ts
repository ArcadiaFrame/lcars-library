import type { PageServerLoad } from './$types';
import { editorData } from '$lib/server/editor';
export const load: PageServerLoad = async (event) => editorData(event, event.params.id, null);
