/* ASTRA generator engine v0.2 (Nov 25, 2026). v0.2: phenomenon-centre fix (Expl p.36), moon classes (Expl p.45),
 *   Shackleton Expanse (SE p.305) and Utopia Planitia (UP p.235) tables, exotic objects, quasar references. See README.
 *
 * Table-driven random generation for ASTRA: missions, star systems, phenomena, anomaly readings, contacts.
 *
 * - Book tables (tables.json, kind "book") carry dice, ranges and page refs. Their results stay empty
 *   until the owner fills them in from her own books (import_filled.py). An unfilled row is reported as
 *   {needsFill:true} with its page reference. The engine never invents book text.
 * - Original tables (kind "original") are complete.
 * - Procedures from the STA Exploration Guide are encoded as rules: category labels and numbers only,
 *   each with its page reference.
 * - Every result carries its roll log and its sources. A seed makes any generation reproducible.
 *
 * Usage (browser or Node):
 *   const G = ASTRAGen.create(tablesJson, {seed: 42});
 *   G.mission({year: 2254})
 *   G.starSystem()
 *   G.anomaly({starType: 'M'})
 *   G.contact()
 *   G.lowerDecks()
 *   G.exoticFor(id); G.hazard('Pulsar/Black Hole'); G.shackletonPhenomenon('Endurance Divide'); G.quasarField()
 */
(function (root) {
  'use strict';

  // ---------------------------------------------------------------- RNG
  function mulberry32(a) {
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // ---------------------------------------------------------------- STA procedure data
  // Exploration Guide, printed pages. Labels and numbers only.
  const EXPL = {
    spectral: { ref: 'Expl p.32', rows: [[1, 12, 'M'], [13, 16, 'K'], [17, 18, 'G'], [19, 19, 'F'], [20, 20, 'SPECIAL']] },
    special: { ref: 'Expl p.33', rows: [[1, 2, 'A'], [3, 4, 'B'], [5, 6, 'O'], [7, 12, 'BROWN_DWARF'], [13, 14, 'WHITE_DWARF_OR_TTAURI'], [15, 20, 'PHENOMENON']] },
    luminosity: { ref: 'Expl p.34', rows: [[1, 2, 'VI'], [3, 16, 'V'], [17, 18, 'IV'], [19, 19, 'III'], [20, 20, 'II/Ib/Ia']] },
    multiplicity: { ref: 'Expl p.34', rows: [[1, 6, 1], [7, 17, 2], [18, 19, 3], [20, 20, 4]] },
    sectorPhenomena: {
      ref: 'Expl p.26', rows: [
        [1, 5, { kind: 'Nebula', classes: [3, 4, 5], systems: ['Sensors', 'Weapons', 'Engines'] }],
        [6, 10, { kind: 'Nova', classes: [4, 5], systems: ['Sensors', 'Structure (Shields)'] }],
        [11, 15, { kind: 'Radiation Storm', classes: [1, 2, 3, 4, 5], systems: ['Sensors', 'Structure', 'Transporters'], moves: 'light speed' }],
        [16, 19, { kind: 'Ion Storm', classes: [4, 5], systems: ['Sensors'], extra: 'one hazard complication per class' }],
        [20, 20, { kind: 'Pulsar or Black Hole', classes: [2, 3, 4], systems: ['Shields', 'Conn', 'Engines', 'Sensors', 'Structure'] }]]
    },
    // Notable Spatial Phenomena by star type, Expl p.36: [kind, type]
    systemPhenomena: {
      ref: 'Expl p.36',
      cols: { M: 0, BROWN_DWARF: 0, WHITE_DWARF: 0, K: 1, G: 1, F: 2, A: 3, B: 4, O: 4 },
      rows: [
        [1, 3, [['Radiation Storm / Stellar Flare', 2], ['Stellar Flare', 1], ['Radiation Storm', 2], ['Nebula', 1], ['Radiation / Ion Storm', 4]]],
        [4, 8, [['Radiation Storm', 1], ['Ion Storm', 1], ['Ion Storm', 2], ['Radiation Storm', 3], ['Radiation / Ion Storm', 3]]],
        [9, 13, [['Ion Storm', 1], ['Radiation Storm', 1], ['Radiation Storm', 1], ['Gravity Waves', 1], ['Gravity Waves', '2-3']]],
        [14, 17, [['Nebula', 1], ['Ion Storm', 2], ['Ion Storm', 3], ['Stellar Flare', 2], ['Stellar Flare', 4]]],
        [18, 20, [['Stellar Flare', 3], ['Stellar Flare', 1], ['Radiation Storm', 2], ['Ion Storm', 3], ['Radiation / Ion Storm', 4]]]]
    },
    phenomenonSystems: {
      'Radiation Storm': ['Sensors', 'Structure', 'Transporters'], 'Ion Storm': ['Sensors', 'Structure', 'Transporters'],
      'Radiation / Ion Storm': ['Sensors', 'Structure', 'Transporters'], 'Radiation Storm / Stellar Flare': ['Sensors', 'Structure', 'Transporters'],
      'Stellar Flare': ['Sensors', 'Structure', 'Transporters'], 'Nebula': ['Sensors', 'Weapons'], 'Gravity Waves': ['Conn', 'Engines']
    },
    planetCount: { ref: 'Expl p.37', rows: [[-99, 1, 1], [2, 5, 3], [6, 8, 5], [9, 15, 7], [16, 17, 9], [18, 19, 10], [20, 99, 11]] },
    planetMods: { ref: 'Expl p.37', type: { M: -3, K: -2, G: 0, F: 1, A: 2, B: 2, O: 2, BROWN_DWARF: -1, WHITE_DWARF: -5, TTAURI: -5 }, giant: -3, bright: -5, binary: -3, perExtraStar: -1 },
    inner: { ref: 'Expl p.44', rows: [[1, 1, ['A', 'Y']], [2, 3, ['B']], [4, 6, ['N']], [7, 10, ['I']], [11, 17, ['D', 'Asteroid Belt']], [18, 19, ['H']], [20, 20, ['L', 'K', 'M']]] },
    primary: { ref: 'Expl p.45', rows: [[1, 1, ['J']], [2, 5, ['L', 'E']], [6, 12, ['M']], [13, 18, ['K']], [19, 20, ['O', 'P']]] },
    outer: { ref: 'Expl p.45', rows: [[1, 1, ['L']], [2, 5, ['C']], [6, 14, ['J']], [15, 18, ['D', 'Asteroid Belt']], [19, 19, ['T']], [20, 20, ['P']]] },
    moons: { ref: 'Expl p.45', rows: [[-99, 0, 0], [1, 10, 1], [11, 15, 2], [16, 17, 3], [18, 19, 4], [20, 99, 5]] },
    mass: { ref: 'Expl p.46', rows: [[1, 1, 0.6, 0.80], [2, 3, 0.7, 0.85], [4, 6, 0.8, 0.90], [7, 10, 0.9, 0.95], [11, 14, 1.0, 1.0], [15, 17, 1.1, 1.05], [18, 19, 1.25, 1.10], [20, 20, 1.5, 1.15]] },
    massMods: { M: -0.1, K: -0.05, O: 0.05, B: 0.05 }, radiusMods: { inner: -0.05, habitable: 0, outer: 0.05 },
    classNames: {
      A: 'Geothermal', B: 'Geomorteus', C: 'Geoinactive', D: 'Barren', E: 'Geoplastic', F: 'Geometallic', G: 'Geocrystalline',
      H: 'Desert', I: 'Gas giant (hot)', J: 'Gas giant', K: 'Adaptable', L: 'Marginal', M: 'Terrestrial (Minshara)', N: 'Reducing',
      O: 'Pelagic', P: 'Glaciated', Q: 'Variable', R: 'Rogue', S: 'Super-Jovian (hot)', T: 'Super-Jovian', Y: 'Demon',
      'Asteroid Belt': 'Asteroid belt'
    }
  };

  // Mission-type and encounter sub-tables in Captain's Log (used when the owner hasn't filled the parent table yet).
  const CL_MISSION_TYPES = ['Aid and Relief', 'Conspiracy', 'Deep Space Exploration', 'Defense', 'Diplomatic', 'Escort and Evacuation', 'Espionage',
    'First Contact', 'Medical', 'Near Space Exploration', 'Patrol', 'Planetary Exploration', 'Political', 'Research and Development',
    'Show the Flag', 'Spiritual', 'Starfleet JAG', 'Tactical'];
  const CL_ENCOUNTERS = ['Abandoned Places', 'Deep Space', 'Different Reality or Time', 'Inhabited Planet', 'Spacefaring Civilization', 'Subspace', 'Uninhabited Planet'];

  // Published mission seeds by era (titles only; from the owner's library index).
  const SEEDS = [
    { era: [2250, 2254], pack: 'B012 Starfleet Academy', titles: ['Applying Yourself', 'Fresh Meat', 'Best of the Best', 'The Morning After', 'Field Trip', 'Welcome Party', 'Taste of Command', 'The Big Game', 'Final Exams', 'Graduation'] },
    { era: [2254, 2270], pack: 'First Contacts', titles: ['Inner Workings', 'Order One', 'Deadly Cirrus', 'Guilty Till Proven', 'Dinner and a Show', 'Echoes of the Past', 'The Planet Next Door', 'Jaded Scorpion'] },
    { era: [2254, 2270], pack: 'Spacewrecks', titles: ['Wreck of the Stardust Ascendant', 'Wah Chang', 'Treasure of the Spindrift', "Cat's Meow", 'The Ark of Caledon', 'Stitches in Time and Space', 'Tug of War', 'The Mighty Gorgon', 'Vent qui rend fou', 'Origin Unknown'] },
    { era: [2254, 2293], pack: 'Mysteries (TOS)', titles: ['Suffer the Little Children', 'The Maelstrom Imperative', 'Cloaks and Daggers', 'Ghost Town', 'First, Do No Harm', 'Can I Play with Madness?', 'Dangerous Liaisons', 'Tooth and Claw', "A Wolf in Sheep's Clothing", 'Frontier Diplomacy Blues'] },
    { era: [2254, 2293], pack: 'Ancient Civilizations (TOS)', titles: ['Closed Borders', 'Fire from the Titans', 'Runaway Brain', "Hornet's Nest", 'Magic in the Air', 'Nothing Beside Remains', 'The Experimenters', 'Enemy Mined', "Darwin's Derelict", 'Quest for Zyndam'] },
    { era: [2254, 2264], pack: 'Growing Pains', titles: ['False Readings', 'Legal Woes', 'Uzaveh the Infinite', 'You Would Reject My Gift?', 'Targ-et Practice', 'Revenge of the Illyrians', 'The Voice', 'Hunting Lemurs', 'Tell Tales to the Tellarites', 'General Order One'] },
    { era: [2256, 2258], pack: 'DSC mission briefs', titles: ['Forming Glory', 'What Follows', 'Gormagander Migration', 'Mirrored Aspirations', 'Triumvirate Games', 'Contaminant', 'Tardigrade Trip', 'Muddied Waters', 'Arena of Relics', 'Starbase Naught', 'The Basest Bones', 'Worthy Prey'] },
    { era: [2256, 2293], pack: 'Cold War', titles: ['Gunboat Diplomacy', 'Nor Iron Bars a Cage', 'The Shape of Beasts', 'This Royal Throne', 'In Pale Battalions Go', 'The Final Wound', 'Ghost Ship', 'Refugees', 'The Edge of Eternity', 'A Question of Loyalty'] },
    { era: [2254, 2270], pack: 'These Are the Voyages vol. 1', titles: ['A World with a Bluer Sun', 'Border Dispute', "Entropy's Demise", 'Forests of the Night', 'Biological Clock', 'A Plague of Arias', 'That Which Is Unknown', 'The Shepherd'] },
    { era: [2364, 2400], pack: 'Political Actions (TNG)', titles: ['Displaced', 'Factions', 'Legacy', 'Secession', 'Phoenix Rising', 'Test of Honor', 'Sphere', 'Coexistence', 'Occupied', 'Estranged'] },
    { era: [2380, 2420], pack: 'The Alpha Quadrant', titles: ['On the Bayou', 'Night of the Hawk', 'Squawk', 'Quality Control', 'Our Ship Is Missing', 'Taking a Gander', "Crossed D'k Tagh", 'A Tribble Threat', 'At This Hour', "In a Targ's Eye"] },
    { era: [2250, 2420], pack: "Captain's Log Supplemental", titles: ['Mission of Mercy', 'Relay Race', 'Hide & Seek', 'In-zatia-ble', 'Our Lost Heroes', 'Locked Doors', 'Toxicity', 'Host Organism', 'A Tornado in the Junkyard', 'Grand Opening'] }
  ];

  // ---------------------------------------------------------------- engine
  function create(data, opts) {
    opts = opts || {};
    const seed = opts.seed == null ? (Date.now() >>> 0) : opts.seed;
    const rand = mulberry32(seed);
    const tables = (data && data.tables) || {};
    const log = [];
    let sysCount = 0; // v0.2: counts planet sets so side streams (moon classes) never touch the main roll sequence

    function die(sides) { return 1 + Math.floor(rand() * sides); }
    function d(spec) { const m = /^(\d*)d(\d+)$/.exec(spec); const n = +(m[1] || 1); let s = 0; for (let i = 0; i < n; i++) s += die(+m[2]); return s; }
    function pick(arr) { return arr[Math.floor(rand() * arr.length)]; }
    function band(rows, r) { return rows.find(x => r >= x[0] && r <= x[1]); }
    function note(what, roll, result, ref) { const e = { what, roll, result, ref }; log.push(e); return e; }

    function findTable(title, book) {
      const t = String(title).toLowerCase();
      return Object.values(tables).find(x => (!book || x.source.book === book) && x.title.toLowerCase() === t)
        || Object.values(tables).find(x => (!book || x.source.book === book) && x.title.toLowerCase().includes(t));
    }

    /** Roll on a table by id. Returns {id,title,roll,range,result,needsFill,ref}. Never invents book text. */
    function roll(id) {
      const t = tables[id];
      if (!t) throw new Error('No table ' + id);
      const sides = +(t.die.replace(/^\d*d/, '')) || 20;
      const r = d(t.die.startsWith('2d') ? t.die : 'd' + sides);
      const row = t.rows.find(x => r >= x.min && r <= x.max);
      const ref = t.kind === 'book' ? `${t.source.book} p.${t.source.page} [PDF ${t.source.pdf}]` : `original (${t.source.tag})`;
      const out = { id, title: t.title, roll: r, range: row ? [row.min, row.max] : null, result: row ? row.result : null, extra: row && row.extra, needsFill: !!row && row.result == null, ref, note: t.note || undefined };
      log.push({ what: t.title, roll: r, result: out.needsFill ? `[fill: ${t.title}, ${row.min}–${row.max}]` : out.result, ref });
      return out;
    }
    const rollTitle = (title, book) => { const t = findTable(title, book); return t ? roll(t.id) : { title, missing: true }; };

    // Follow a result to the sub-table it names; if unfilled, fall back to a uniform pick and say so.
    function follow(parent, candidates, book) {
      let name = parent.result && candidates.find(c => parent.result.toLowerCase().includes(c.toLowerCase()));
      let fallback = false;
      if (!name) { name = pick(candidates); fallback = true; note('fallback pick (parent table unfilled)', null, name, 'uniform over listed sub-tables'); }
      const sub = rollTitle(name, book);
      return { name, fallback, sub };
    }

    // ---------------- missions (CL pp.181–184, printed)
    function mission(o) {
      o = o || {};
      const mt = rollTitle('Mission Type', 'CL');
      const type = follow(mt, CL_MISSION_TYPES, 'CL');
      const incident = rollTitle('Incident', 'CL');
      const theme = rollTitle('Theme', 'CL');
      const edgeRoll = die(20);
      const edge = edgeRoll % 2 === 0 ? rollTitle('Advantage', 'CL') : rollTitle('Complication', 'CL');
      note('starting edge', edgeRoll, edgeRoll % 2 === 0 ? 'Advantage' : 'Complication', 'CL p.182');
      const enc = rollTitle('Type of Encounter', 'CL');
      const encounter = follow(enc, CL_ENCOUNTERS, 'CL');
      const npc = { archetype: rollTitle('Archetype', 'CL'), goals: rollTitle('Goals', 'CL'), outlook: rollTitle('Outlook', 'CL'), tactics: rollTitle('Tactics', 'CL') };
      const seed = o.year ? publishedSeed(o.year) : null;
      const campaign = o.campaign ? roll('polis-crete-mission-prompts-2254-56') : null;
      return { kind: 'mission', procedure: "Captain's Log mission launch (CL pp.181–184)", missionType: mt, typeDetail: type, incident, theme, edge, encounterType: enc, encounter, npc, publishedSeed: seed, campaignPrompt: campaign };
    }
    function publishedSeed(year) {
      const packs = SEEDS.filter(s => year >= s.era[0] && year <= s.era[1]);
      if (!packs.length) return null;
      const p = pick(packs), t = pick(p.titles);
      note('published mission seed', null, `${t} (${p.pack})`, 'library index');
      return { pack: p.pack, title: t };
    }
    function lowerDecks() {
      return { kind: 'lower-decks', duty: roll('astra-lower-decks-duty-roster'), complication: roll('orig-mass-transporter-and-crisis-bay-hiccups'), mood: roll('orig-a-supporting-character-s-day') };
    }

    // ---------------- star systems (Expl pp.32–46, printed)
    function star(o) {
      o = o || {};
      let r = die(20), type = band(EXPL.spectral.rows, r)[2]; note('spectral type', r, type, EXPL.spectral.ref);
      let phenomenon = false;
      if (type === 'SPECIAL') {
        r = die(20); type = band(EXPL.special.rows, r)[2]; note('special spectral type', r, type, EXPL.special.ref);
        if (type === 'PHENOMENON') {
          // Expl p.36: re-roll the star at the center, ignoring a second Notable Spatial Phenomena result.
          // v0.2 fix: a 20 now goes on to the special table (A/B/O, brown dwarf, white dwarf or T-Tauri), as in the book.
          phenomenon = true; r = die(20); type = band(EXPL.spectral.rows, r)[2];
          if (type === 'SPECIAL') { do { r = die(20); type = band(EXPL.special.rows, r)[2]; } while (type === 'PHENOMENON'); }
          note('star at center of phenomenon', r, type, 'Expl p.36');
        }
        if (type === 'WHITE_DWARF_OR_TTAURI') type = rand() < 0.5 ? 'WHITE_DWARF' : 'TTAURI';
      }
      if (o.maxType) type = o.maxType; // companions must be less massive
      const noLum = type === 'WHITE_DWARF' || type === 'BROWN_DWARF';
      let sub = null, lum = null, letter = type;
      if (type === 'TTAURI') { do { r = die(20); letter = band(EXPL.spectral.rows, r)[2]; } while (letter === 'SPECIAL'); }
      if (type === 'BROWN_DWARF') letter = pick(['L', 'Y', 'T']);
      if (type !== 'WHITE_DWARF') { r = die(20); sub = r % 10; note('subdivision', r, sub, 'Expl p.34'); }
      if (!noLum) {
        r = die(20); lum = band(EXPL.luminosity.rows, r)[2];
        if (lum === 'II/Ib/Ia') lum = pick(['II', 'Ib', 'Ia']);
        note('luminosity class', r, lum, EXPL.luminosity.ref);
      }
      const label = type === 'WHITE_DWARF' ? 'White dwarf' : `${letter}${sub == null ? '' : sub}${lum || ''}${type === 'TTAURI' ? ' (T-Tauri)' : ''}${type === 'BROWN_DWARF' ? ' (brown dwarf)' : ''}`;
      return { type, letter, subdivision: sub, luminosity: lum, label, phenomenon, ref: 'Expl pp.32–34' };
    }
    const ORDER = ['O', 'B', 'A', 'F', 'G', 'K', 'M'];
    function systemPhenomenon(s) {
      const col = EXPL.systemPhenomena.cols[s.type] ?? EXPL.systemPhenomena.cols[s.letter] ?? 0;
      const r = die(20), row = band(EXPL.systemPhenomena.rows, r)[2][col];
      const p = { kind: row[0], type: row[1], affects: EXPL.phenomenonSystems[row[0]], rule: '+1 Difficulty and complication range per type to the listed systems', ref: EXPL.systemPhenomena.ref };
      note('notable spatial phenomenon', r, `${p.kind} Type ${p.type}`, p.ref); return p;
    }
    // v0.2: moon classes, Expl p.45. Uses its own seeded stream (side), never the main one.
    function moonClasses(cls, zone, minor, major, side) {
      const sd = n => 1 + Math.floor(side() * n), sp = a => a[Math.floor(side() * a.length)];
      const list = [];
      const giant = ['J', 'T', 'S', 'I'].includes(cls);
      if (!giant) {
        // Non-Jovian worlds: the book gives the count; one moon is usually large (Luna-like), several are small and asteroid-like.
        for (let k = 1; k <= minor; k++) list.push({ n: k, class: 'D', className: EXPL.classNames.D, size: minor === 1 ? 'large (Luna-like)' : 'small, asteroid-like',
          source: 'Expl p.45 (description; class D for barren moons)' });
        return list;
      }
      for (let k = 1; k <= major; k++) {
        let c, src;
        if (zone === 'inner') {
          c = sp(band(EXPL.inner.rows, sd(20))[2]); if (['J', 'I', 'S', 'T', 'Asteroid Belt'].includes(c)) c = 'D';
          src = 'Expl p.45: Inner Worlds table, Jovian result becomes Class-D';
        } else if (zone === 'habitable') {
          if (k === 1) { c = sp(band(EXPL.primary.rows, sd(20))[2]); if (c === 'J') c = 'K'; src = 'Expl p.45: one roll on Primary World, Class-J becomes Class-K'; }
          else { c = 'D'; src = 'GM-defined: Expl p.45 gives one Primary World roll; other major moons default to barren'; }
        } else {
          c = sp(band(EXPL.outer.rows, sd(20))[2]); if (c === 'J') c = 'C'; else if (c === 'T') c = 'P'; else if (c === 'Asteroid Belt') c = 'D';
          src = 'Expl p.45: Outer Worlds table, J becomes C and T becomes P';
        }
        list.push({ n: k, class: c, className: EXPL.classNames[c], size: 'major', source: src });
      }
      return list;
    }
    function planets(s, nStars) {
      const M = EXPL.planetMods; let mod = M.type[s.type] ?? M.type[s.letter] ?? 0;
      if (s.luminosity === 'III') mod += M.giant; if (['II', 'Ib', 'Ia'].includes(s.luminosity)) mod += M.bright;
      if (nStars >= 2) mod += M.binary; if (nStars > 2) mod += (nStars - 2) * M.perExtraStar;
      const r = die(20), n = band(EXPL.planetCount.rows, r + mod)[2]; note('number of planets', `${r}${mod >= 0 ? '+' : ''}${mod}`, n, EXPL.planetCount.ref);
      let primarySlot = Math.ceil(die(20) / 4); if (primarySlot > n) primarySlot = n;
      const out = [];
      const side = mulberry32(((seed >>> 0) ^ Math.imul(++sysCount, 2654435761) ^ 0x9E3779B9) >>> 0);
      for (let i = 1; i <= n; i++) {
        const zone = i < primarySlot ? 'inner' : i === primarySlot ? 'habitable' : 'outer';
        const tbl = zone === 'inner' ? EXPL.inner : zone === 'habitable' ? EXPL.primary : EXPL.outer;
        const rr = die(20), cls = pick(band(tbl.rows, rr)[2]);
        let moons = 0;
        if (!['J', 'T', 'I', 'S', 'Asteroid Belt'].includes(cls)) { let mr = die(20) - (zone === 'inner' ? 1 : 0) - (s.letter === 'M' ? 1 : 0); moons = band(EXPL.moons.rows, mr)[2]; }
        const major = ['J', 'T', 'S', 'I'].includes(cls) ? Math.ceil(die(20) / 4) : 0;
        const mrow = band(EXPL.mass.rows, die(20)), rrow = band(EXPL.mass.rows, die(20));
        const mass = +(mrow[2] + (EXPL.massMods[s.letter] || 0)).toFixed(2), radius = +(rrow[3] + EXPL.radiusMods[zone]).toFixed(2);
        const unit = ['J', 'T', 'S', 'I'].includes(cls) ? 'Jupiter' : 'Earth';
        out.push({ position: i, zone, class: cls, className: EXPL.classNames[cls], moons, majorMoons: major, mass, radius, unit,
          gravity: unit === 'Earth' && cls !== 'Asteroid Belt' ? +(mass / (radius * radius)).toFixed(2) : null, ref: `${tbl.ref}; Expl pp.45–46`,
          moonList: moonClasses(cls, zone, moons, major, side) });
      }
      return { count: n, primarySlot, worlds: out };
    }
    function starSystem(o) {
      o = o || {};
      const primary = star();
      const r = die(20); let n = band(EXPL.multiplicity.rows, r)[2]; note('number of stars', r, n, EXPL.multiplicity.ref);
      const stars = [primary];
      for (let i = 1; i < n; i++) {
        let c; let tries = 0;
        const rank = l => { const i = ORDER.indexOf(l); return i < 0 ? 99 : i; };
        do { c = star(); tries++; } while (tries < 20 && rank(c.letter) < rank(primary.letter));
        stars.push(c);
      }
      const phen = primary.phenomenon ? systemPhenomenon(primary) : null;
      const sys = planets(primary, n);
      return { kind: 'star-system', source: 'STA-generated (Expl pp.32–46)', stars, phenomenon: phen, planets: sys, traitsHint: 'Give the star 1–2 traits (Expl p.35)' };
    }
    function sector(o) {
      const r = die(20); let phen = null;
      if (r === 1) { const pr = die(20), row = band(EXPL.sectorPhenomena.rows, pr)[2]; const cls = pick(row.classes);
        phen = Object.assign({}, row, { class: cls, classes: undefined, rule: '+1 Difficulty and complication range per class to the listed systems', ref: EXPL.sectorPhenomena.ref });
        note('sector phenomenon', pr, `${row.kind} Class ${cls}`, EXPL.sectorPhenomena.ref); }
      note('sector-phenomenon check (1 = yes)', r, phen ? 'yes' : 'no', 'Expl p.26');
      return { kind: 'sector', phenomenon: phen, notableSystemsNote: 'Roll Number of Notable Systems (Expl p.24) with the modifiers on p.28', coordsHint: 'd20 per axis inside a 20 ly box (Expl p.29)' };
    }

    // ---------------- anomalies and contacts
    function anomaly(o) {
      o = o || {};
      const reading = roll('astra-anomalous-sensor-reading');
      const s = o.starType ? { type: o.starType, letter: o.starType } : star();
      const phen = systemPhenomenon(s);
      return { kind: 'anomaly', reading, phenomenon: phen, identifyTask: 'Reason or Insight + Science, assisted by ship Sensors; Difficulty 2 + phenomenon type (GM)', ref: 'Core pp.295–297; brief §5' };
    }
    function contact(o) {
      const behavior = roll('astra-unknown-contact-behavior');
      const r = die(20), allegiance = r <= 4 ? 'friendly' : r <= 12 ? 'unknown' : r <= 16 ? 'neutral' : 'hostile';
      note('contact allegiance (ASTRA original)', r, allegiance, 'original');
      return { kind: 'contact', behavior, allegiance, state: 'unknown', visibility: 'GM-only' };
    }

    // ---------------- v0.2: other STA books, exotic objects, astrometric references
    /** Shackleton Expanse Notable Spatial Phenomena (SE p.305), by region column. Book table: needsFill until filled. */
    const SE_REGIONS = ['Shackleton Pinwheel Sector', 'Endurance Divide', 'Ember Sector', "T'Kal Nursery", 'General Expanse'];
    function shackletonPhenomenon(region) {
      const t = Object.values(tables).find(x => x.source.book === 'SE' && x.column && x.column.toLowerCase() === String(region || 'General Expanse').toLowerCase());
      if (!t) return { kind: 'shackleton-phenomenon', error: 'Unknown region. Use one of: ' + SE_REGIONS.join(', ') };
      const out = roll(t.id);
      return { kind: 'shackleton-phenomenon', region: t.column, phenomenon: out, centralSystem: 'Also generate a star system near the centre (SE p.305): use starSystem() and ignore special results.' };
    }
    /** Utopia Planitia Hazard Table (UP p.235), looked up by hazard label. Book table: needsFill until filled. */
    function hazard(label) {
      const t = tables['up-235-hazard-table'];
      const row = t && t.rows.find(r => r.label.toLowerCase() === String(label).toLowerCase());
      if (!row) return { label, found: false };
      const parts = row.result == null ? [] : String(row.result).split(' | ');
      return { label: row.label, needsFill: row.result == null, difficulty: parts[0] || null, effects: parts[1] || null, ref: 'UP p.235 [PDF 239]' };
    }
    /** One roll on the original Exotic Stellar Object table, with its hazard link. */
    function exotic() {
      const o = roll('astra-exotic-stellar-object'); const x = o.extra || [];
      const res = { kind: 'exotic-object', object: o.result, roll: o.roll, hazardRow: x[0] || null, systems: x[1] || null, effect: x[2] || null,
        signature: x[3] || null, hazard: x[0] && x[0] !== 'none' && x[0] !== 'GM' ? hazard(x[0]) : null, source: 'original (astra), GM-defined' };
      if (o.roll === 17) { const r = die(20); res.centralRemnant = r <= 7 ? (r <= 4 ? 'neutron star' : 'pulsar') : 'none'; note('supernova remnant centre', r, res.centralRemnant, 'original (astra)'); }
      return res;
    }
    /** Deterministic exotic-object layer for a catalogue id (GM-defined population, separate from Expl p.36).
     *  Default rate 1 in 250 generated systems. Same id, same answer. Returns null when the slot holds no exotic object. */
    function exoticFor(id, o) {
      o = o || {}; const rate = o.rate == null ? 0.004 : o.rate;
      let h = 2166136261; for (const ch of 'exotic|' + String(id)) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); }
      if (mulberry32(h >>> 0)() >= rate) return null;
      const sub = create(data, { seed: (h ^ 0x5bd1e995) >>> 0 });
      return Object.assign(sub.exotic(), { id, seed: h >>> 0, rate, population: 'GM-defined exotic layer (ASTRA v0.2)' });
    }
    /** Background quasars for astrometric position fixes (UP p.34; Core p.16). Directions only; they lie far outside
     *  the galaxy. GM-defined, generated away from the galactic plane, where dust hides them. One real anchor: 3C 273. */
    function quasarField(o) {
      o = o || {}; const count = o.count == null ? 200 : o.count, minLat = o.minLatitude == null ? 15 : o.minLatitude;
      const q = mulberry32((o.seed == null ? 1977 : o.seed) >>> 0); const out = [];
      const dir = (l, b) => { const L = l * Math.PI / 180, B = b * Math.PI / 180; return [+(Math.cos(B) * Math.cos(L)).toFixed(6), +(Math.cos(B) * Math.sin(L)).toFixed(6), +Math.sin(B).toFixed(6)]; };
      out.push({ name: '3C 273', l: 289.951, b: 64.36, redshift: 0.158, magnitude: 12.9, direction: dir(289.951, 64.36), source: 'real (first quasar identified, 1963)' });
      while (out.length < count + 1) {
        const l = q() * 360, b = Math.asin(2 * q() - 1) * 180 / Math.PI;
        if (Math.abs(b) < minLat) continue;
        const z = +(0.3 + 4.7 * q() * q()).toFixed(3), mag = +(16 + 3 * q()).toFixed(1);
        out.push({ name: 'ASTRA-Q' + String(out.length).padStart(4, '0'), l: +l.toFixed(3), b: +b.toFixed(3), redshift: z, magnitude: mag, direction: dir(l, b), source: 'GM-defined' });
      }
      return { kind: 'quasar-field', frame: 'Sol-centred galactic; +X toward the core, +Z galactic north', quasars: out,
        use: 'Helm position fixes and stardate calibration. On a failed fix or complication, roll Astrometric fix: what interferes.' };
    }

    // Deterministic system for a catalogue id: the same id always yields the same system, so generated
    // systems are stable across reloads without storing them. Documented facts override generated slots.
    function systemFor(id, known) {
      known = known || {};
      let h = 2166136261; for (const ch of String(id)) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); }
      const sub = create(data, { seed: h >>> 0 });
      const sys = sub.starSystem();
      sys.id = id; sys.seed = h >>> 0;
      if (known.stars && known.stars.length) sys.stars = known.stars.map(st => Object.assign({ source: st.source || 'documented' }, st));
      const worlds = sys.planets.worlds;
      worlds.forEach(w => { w.source = 'STA-generated (Expl pp.37–46)'; });
      (known.bodies || []).forEach(b => {
        let slot = b.position ? worlds.find(w => w.position === b.position) : null;
        if (!slot && b.class === 'M') slot = worlds.find(w => w.zone === 'habitable');
        if (!slot) slot = worlds.find(w => w.class === b.class && !w.name) || null;
        if (!slot) { slot = { position: worlds.length + 1, zone: b.zone || 'outer' }; worlds.push(slot); }
        Object.assign(slot, b, { className: EXPL.classNames[b.class] || slot.className, source: b.source || 'documented' });
      });
      if (known.complete) sys.planets.worlds = worlds.filter(w => w.source !== 'STA-generated (Expl pp.37–46)');
      sys.planets.count = sys.planets.worlds.length;
      sys.source = known.complete ? 'documented' : (known.bodies || known.stars ? 'documented + STA-generated' : sys.source);
      return sys;
    }

    return { seed, roll, rollTitle, mission, systemFor, lowerDecks, star, starSystem, sector, anomaly, contact, publishedSeed,
      shackletonPhenomenon, hazard, exotic, exoticFor, quasarField, log: () => log.slice(), data: { EXPL, SEEDS, SE_REGIONS } };
  }

  const api = { create, version: '0.2' };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.ASTRAGen = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
