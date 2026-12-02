// Article markdown -> HTML, on the server. Handles the library's own syntax:
//   [[person.spock|Spock]]           wiki link (shown as text if the reader may not see the target)
//   ::: fact <record>#<fact> ... :::  prose tied to a fact (shows its status chip)
//   ::: era <era-id> ... :::          prose for one era
//   ::: gm ... :::                    GM-only aside (already removed from the players copy by build_index.py)
// Articles are the repo's own files, so the HTML is trusted; anything else is escaped.
import { Marked } from 'marked';
import type { View } from '$lib/types';
import { titles } from './db';

const LINK = /\[\[([a-z][a-z-]*\.[a-z0-9][a-z0-9-]*)(#[a-z0-9-]+)?(?:\|([^\]]*))?\]\]/g;
const BLOCK = /^::: *(fact|era|gm) *([^\n]*)\n([\s\S]*?)^::: *$/gm;

export const esc = (s: string) =>
  s.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);

const marked = new Marked({ gfm: true, breaks: false });

export interface FactInfo { status: string; continuity: string[]; visibility: string }

export function renderArticle(md: string, view: View, facts: Map<string, FactInfo>, eraNames: Map<string, string>, contNames: Map<string, string> = new Map()): string {
  // Drop the article's own H1: the page already shows the title.
  md = md.replace(/^# .*\n+/, '');
  const ids = [...md.matchAll(LINK)].map((m) => m[1]);
  const known = titles(ids, view);
  const withLinks = (text: string) =>
    text.replace(LINK, (_all, id: string, frag: string | undefined, label: string | undefined) => {
      const t = known.get(id);
      const shown = esc(label ?? t?.title ?? id);
      return t ? `<a class="wikilink" href="/library/${id}${frag ?? ''}">${shown}</a>` : `<span class="wikilink missing" title="Not in the library${view === 'players' ? ' (or not visible)' : ''}">${shown}</span>`;
    });

  const blocks = md.replace(BLOCK, (_all, kind: string, arg: string, body: string) => {
    const inner = marked.parse(withLinks(body)) as string;
    arg = arg.trim();
    if (kind === 'fact') {
      const f = facts.get(arg);
      const chip = f ? `<span class="chip" data-status="${esc(f.status)}">${esc(f.status)}</span> <span class="cont">${esc(f.continuity.map((c) => contNames.get(c) ?? c).join(' · '))}</span>${f.visibility !== 'players' ? ' <span class="gm-flag">GM</span>' : ''}` : '';
      return `\n<aside class="fact-block" data-fact="${esc(arg)}"><div class="fact-tags">${chip}</div>${inner}</aside>\n`;
    }
    if (kind === 'era') return `\n<section class="era-block"><div class="era-label">${esc(eraNames.get(arg) ?? arg)}</div>${inner}</section>\n`;
    return `\n<aside class="gm-block"><div class="gm-label">GM only</div>${inner}</aside>\n`;
  });
  return marked.parse(withLinks(blocks)) as string;
}
