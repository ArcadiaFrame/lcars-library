export type View = 'gm' | 'players';
export type Era = 'tng' | 'tos';

export interface Prefs {
  view: View;
  /** true when the server is started with LCARS_VIEW=players: no GM toggle at all. */
  viewLocked: boolean;
  era: Era;
  /** Continuity the article reads "as" (spec 01 effective data). */
  lens: string;
}

export const TYPE_LABELS: Record<string, string> = {
  person: 'Personnel', species: 'Species', organization: 'Organizations', ship: 'Starships',
  'ship-class': 'Starship classes', 'star-system': 'Star systems', planet: 'Planets', region: 'Regions',
  phenomenon: 'Phenomena', event: 'Events', 'mission-brief': 'Mission briefs', theory: 'Theories',
  publication: 'Publications', award: 'Awards', ruling: 'Rulings', category: 'Categories',
  disambiguation: 'Disambiguation', source: 'Sources', 'wiki-import': 'Wiki imports (queue)',
  note: 'Notes', session: 'Sessions', quest: 'Quests', site: 'Sites'
};

export const SOURCE_KIND_LABELS: Record<string, string> = {
  'carrington-chapter': 'Carrington chapters', 'project-doc': 'Project docs', 'wiki-page': 'Wiki pages',
  episode: 'Screen', novel: 'Novels', 'sta-book': 'STA books', 'reference-book': 'Reference books',
  'chat-session': 'Chat sessions', other: 'Other'
};

export const RELATION_LABELS: Record<string, [string, string]> = {
  // type: [as written on the record, as shown on the target]
  'served-aboard': ['Served aboard', 'Crew'], commanded: ['Commanded', 'Commanded by'],
  'assigned-to': ['Assigned to', 'Personnel assigned'], 'member-of': ['Member of', 'Members'],
  bonded: ['Bonded to', 'Bonded to'], married: ['Married to', 'Married to'],
  'parent-of': ['Parent of', 'Child of'], 'child-of': ['Child of', 'Parent of'],
  'sibling-of': ['Sibling of', 'Sibling of'], 'friend-of': ['Friend of', 'Friend of'],
  'rival-of': ['Rival of', 'Rival of'], authored: ['Authored', 'Author'], awarded: ['Awarded', 'Recipients'],
  'located-in': ['Located in', 'Contains'], orbits: ['Orbits', 'Orbited by'], homeworld: ['Homeworld', 'Homeworld of'],
  'native-to': ['Native to', 'Native species'], 'participant-in': ['Took part in', 'Participants'],
  'occurred-at': ['Occurred at', 'Events here'], 'instance-of': ['Instance of', 'Instances'],
  'part-of': ['Part of', 'Parts'], 'appears-in': ['Appears in', 'Appearances'], cites: ['Cites', 'Cited by'],
  'related-to': ['Related to', 'Related to'], 'counterpart-of': ['Counterpart of', 'Counterpart of'],
  'preceded-by': ['Preceded by', 'Succeeded by'], 'succeeded-by': ['Succeeded by', 'Preceded by'],
  'subordinate-to': ['Subordinate to', 'Subordinates'], 'mentioned-in': ['Mentioned in', 'Mentions'],
  'opposed-to': ['Opposed to', 'Opposed to']
};

export const REF_RE = /^[a-z][a-z-]*\.[a-z0-9][a-z0-9-]*(#[a-z0-9][a-z0-9-]*)?$/;
