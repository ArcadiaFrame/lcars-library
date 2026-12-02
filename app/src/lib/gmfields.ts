// Structured fields the GM screen shows per type (Kanka-style forms). Anything else in
// a record's data is edited in the "Other details (YAML)" box, so every field the
// schema allows stays reachable.
export type FieldKind = 'text' | 'longtext' | 'int' | 'date' | 'year' | 'ref' | 'refs' | 'list' | 'enum' | 'bool';
export interface Field { key: string; label: string; kind: FieldKind; options?: string[]; of?: string[]; hint?: string }

const places = ['planet', 'star-system', 'region', 'site'];

export const FIELDS: Record<string, Field[]> = {
  person: [
    { key: 'name.given', label: 'Given name', kind: 'text' },
    { key: 'name.family', label: 'Family name', kind: 'text' },
    { key: 'name.honorific', label: 'Rank / title', kind: 'text', hint: 'e.g. Lt. Commander; full service record under Other details' },
    { key: 'species', label: 'Species', kind: 'refs', of: ['species'] },
    { key: 'occupation', label: 'Occupation', kind: 'text' },
    { key: 'affiliations', label: 'Affiliations', kind: 'refs', of: ['organization'] },
    { key: 'born', label: 'Born (year)', kind: 'year' },
    { key: 'died', label: 'Died (year)', kind: 'year' },
    { key: 'birthplace', label: 'Birthplace', kind: 'ref', of: places },
    { key: 'gender', label: 'Gender', kind: 'text' }
  ],
  note: [
    { key: 'kind', label: 'Kind', kind: 'enum', options: ['note', 'journal', 'idea', 'todo', 'handout'], hint: 'handout = for players once revealed' },
    { key: 'written', label: 'Written', kind: 'date' },
    { key: 'about', label: 'About', kind: 'refs' },
    { key: 'pinned', label: 'Pinned', kind: 'bool' }
  ],
  session: [
    { key: 'campaign', label: 'Campaign', kind: 'text' },
    { key: 'number', label: 'Session no.', kind: 'int' },
    { key: 'played', label: 'Played on', kind: 'date' },
    { key: 'when', label: 'In-universe year', kind: 'year' },
    { key: 'players', label: 'Players', kind: 'list', hint: 'comma-separated names' },
    { key: 'characters', label: 'Characters', kind: 'refs', of: ['person'] },
    { key: 'where', label: 'Where', kind: 'refs', of: places },
    { key: 'quests', label: 'Quests', kind: 'refs', of: ['quest'] },
    { key: 'recap', label: 'Recap', kind: 'longtext' }
  ],
  quest: [
    { key: 'state', label: 'State', kind: 'enum', options: ['hook', 'active', 'on-hold', 'done', 'failed', 'abandoned'] },
    { key: 'given_by', label: 'Given by', kind: 'ref' },
    { key: 'where', label: 'Where', kind: 'refs', of: places },
    { key: 'parent', label: 'Part of quest', kind: 'ref', of: ['quest'] }
  ],
  site: [
    { key: 'kind', label: 'Kind', kind: 'enum', options: ['station', 'starbase', 'city', 'settlement', 'base', 'building', 'room', 'ship-area', 'landmark', 'other'] },
    { key: 'located_in', label: 'Located in', kind: 'ref', of: places },
    { key: 'location', label: 'Location (words)', kind: 'text' },
    { key: 'controlled_by', label: 'Controlled by', kind: 'refs', of: ['organization'] },
    { key: 'population', label: 'Population', kind: 'text' }
  ],
  planet: [
    { key: 'kind', label: 'Kind', kind: 'enum', options: ['planet', 'moon', 'planetoid', 'artificial', 'other'] },
    { key: 'class', label: 'Class', kind: 'text', hint: 'e.g. M' },
    { key: 'system', label: 'Star system', kind: 'ref', of: ['star-system'] },
    { key: 'located_in', label: 'Region', kind: 'ref', of: ['region'] },
    { key: 'location', label: 'Location (words)', kind: 'text' },
    { key: 'native_species', label: 'Native species', kind: 'refs', of: ['species'] },
    { key: 'affiliations', label: 'Affiliations', kind: 'refs', of: ['organization'] }
  ],
  'star-system': [
    { key: 'region', label: 'Region', kind: 'ref', of: ['region'] },
    { key: 'quadrant', label: 'Quadrant', kind: 'enum', options: ['alpha', 'beta', 'gamma', 'delta'] },
    { key: 'sector', label: 'Sector', kind: 'text' }
  ]
};

FIELDS.organization = [
  { key: 'kind', label: 'Kind', kind: 'enum', options: ['government', 'military', 'agency', 'division', 'school', 'institute', 'house', 'company', 'criminal', 'religious', 'other'] },
  { key: 'parent.org', label: 'Part of', kind: 'ref', of: ['organization'] }
];
FIELDS.ship = [
  { key: 'name', label: 'Ship name', kind: 'text', hint: 'without prefix, e.g. Enterprise' },
  { key: 'registry', label: 'Registry', kind: 'text', hint: 'e.g. NCC-1701-D' },
  { key: 'class', label: 'Class', kind: 'ref' }
];
FIELDS.event = [
  { key: 'kind', label: 'Kind', kind: 'enum', options: ['battle', 'first-contact', 'treaty', 'discovery', 'death', 'birth', 'mission', 'disaster', 'political', 'personal', 'divergence', 'war', 'arrival', 'graduation', 'diplomatic', 'rescue', 'assignment', 'other'] },
  { key: 'where', label: 'Where', kind: 'refs', of: places }
];

export const NEW_LABELS: Record<string, string> = {
  person: 'Personnel', note: 'Note', session: 'Session', quest: 'Quest', site: 'Site', planet: 'Planet',
  'star-system': 'Star system', organization: 'Organization', ship: 'Starship', species: 'Species',
  event: 'Event', phenomenon: 'Phenomenon', region: 'Region'
};
