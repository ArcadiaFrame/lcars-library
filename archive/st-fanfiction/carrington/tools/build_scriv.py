"""Build a native Scrivener 3 project for Star Trek: Carrington, plus an OPML corkboard outline.

Format follows what real Scrivener 3 projects contain (checked against a Scrivener 3.5.2 project and
the MIT-licensed `binders` exporter by Caleb Smith, whose output its maintainer opened in Scrivener):
  <Name>.scriv/<Name>.scrivx      binder XML, Version="2.0"
  <Name>.scriv/Files/version.txt  "23", no newline
  <Name>.scriv/Files/styles.xml   default stylesheet (from binders, MIT)
  <Name>.scriv/Files/Data/<UUID>/ content.rtf | content.pdf, synopsis.txt
  <Name>.scriv/Settings/compile.xml
Special root folders (Draft, Research, Trash) have no Data folder. Logs carry their own SectionType.

Usage: python3 build_scriv.py   (paths below)
"""
import glob, json, os, re, shutil, subprocess, uuid
from datetime import datetime
from xml.sax.saxutils import escape as xesc

CH = '/home/claude/carrington'
W = f'{CH}/scrivener'
SRC = f'{W}/src'
OUT = f'{W}/out'
NAME = 'Star Trek Carrington'
PROJ = f'{OUT}/{NAME}.scriv'
NOW = datetime.now().astimezone().strftime('%Y-%m-%d %H:%M:%S %z')
DICT_VE = '/mnt/user-data/project-docs/287844f6-7b39-58f7-9861-36562a9e26a6/project-doc-936b0f8f-8dfb-423a-85a9-9af41ca7c22c.txt'


def U():
    return str(uuid.uuid4()).upper()


def x(s):
    return xesc(s or '', {'"': '&quot;'})


# ---------------------------------------------------------------- RTF
def rtf_fix(r, manuscript=False):
    r = r.replace('{\\rtf1\\ansi\\deff0', '{\\rtf1\\ansi\\ansicpg1252\\uc1\\deff0', 1)
    r = re.sub(r'\{\\fonttbl.*?\}\}', '{\\\\fonttbl{\\\\f0\\\\froman\\\\fcharset0 Times New Roman;}{\\\\f1\\\\fmodern\\\\fcharset0 Courier New;}}', r, count=1, flags=re.S)
    # one fallback char after each \uN, always '?', so every reader agrees
    r = re.sub(r'\\u(-?\d+)(\\\'[0-9a-fA-F]{2}|.)', r'\\u\1?', r)
    if manuscript:
        r = r.replace('\\sa180 \\li0 \\fi0', '\\sa120 \\li0 \\fi360')
    return r


def md_rtf(md, manuscript=False):
    r = subprocess.run(['pandoc', '-f', 'markdown+smart', '-t', 'rtf', '-s'],
                       input=md.encode(), capture_output=True, check=True).stdout.decode()
    return rtf_fix(r, manuscript)


def txt_rtf(txt):
    def esc(s):
        o = ''
        for ch in s:
            c = ord(ch)
            if ch in '\\{}': o += '\\' + ch
            elif ch == '\t': o += '\\tab '
            elif c < 32: continue
            elif c < 128: o += ch
            else:
                for u in ch.encode('utf-16-le').hex(' ', 2).split():
                    v = int(u[2:4] + u[0:2], 16)
                    o += f'\\u{v - 65536 if v > 32767 else v}?'
        return o
    paras = [f'{{\\pard \\ql \\f0 \\sa120 {esc(l)}\\par}}' for l in txt.splitlines() if l.strip()]
    return ('{\\rtf1\\ansi\\ansicpg1252\\uc1\\deff0{\\fonttbl{\\f0\\froman\\fcharset0 Times New Roman;}}\n'
            + '\n'.join(paras) + '\n}\n')


# ---------------------------------------------------------------- binder model
class Item:
    def __init__(self, title, type_='Text', rtf=None, pdf=None, synopsis=None, label=None, status=None,
                 section=None, keywords=(), fields=(), compile_=True):
        self.id, self.title, self.type = U(), title, type_
        self.rtf, self.pdf, self.synopsis = rtf, pdf, synopsis
        self.label, self.status, self.section = label, status, section
        self.keywords, self.fields, self.compile = list(keywords), list(fields), compile_
        self.children = []

    def add(self, child):
        self.children.append(child)
        return child

    def walk(self):
        yield self
        for c in self.children:
            yield from c.walk()

    def xml(self, depth):
        p = '    ' * depth
        meta = []
        if self.label is not None: meta.append(f'<LabelID>{self.label}</LabelID>')
        if self.status is not None: meta.append(f'<StatusID>{self.status}</StatusID>')
        if self.compile: meta.append('<IncludeInCompile>Yes</IncludeInCompile>')
        if self.section: meta.append(f'<SectionType>{self.section}</SectionType>')
        if self.type == 'PDF': meta.append('<FileExtension>pdf</FileExtension>')
        if self.fields:
            meta.append('<CustomMetaData>')
            for fid, val in self.fields:
                meta += ['    <MetaDataItem>', f'        <FieldID>{x(fid)}</FieldID>', f'        <Value>{x(val)}</Value>', '    </MetaDataItem>']
            meta.append('</CustomMetaData>')
        out = [f'{p}<BinderItem UUID="{self.id}" Type="{self.type}" Created="{NOW}" Modified="{NOW}">',
               f'{p}    <Title>{x(self.title)}</Title>', f'{p}    <MetaData>']
        out += [f'{p}        {m}' for m in meta]
        out.append(f'{p}    </MetaData>')
        if self.type == 'PDF':
            out += [f'{p}    <MediaSettings>', f'{p}        <CurrentPDFPage>1</CurrentPDFPage>', f'{p}    </MediaSettings>']
        else:
            out += [f'{p}    <TextSettings>', f'{p}        <TextSelection>0,0</TextSelection>', f'{p}    </TextSettings>']
        if self.keywords:
            out.append(f'{p}    <Keywords>')
            out += [f'{p}        <KeywordID>{k}</KeywordID>' for k in self.keywords]
            out.append(f'{p}    </Keywords>')
        if self.children:
            out.append(f'{p}    <Children>')
            out += [c.xml(depth + 2) for c in self.children]
            out.append(f'{p}    </Children>')
        out.append(f'{p}</BinderItem>')
        return '\n'.join(out)


# ---------------------------------------------------------------- project lists
SECTION_TYPES = {k: U() for k in ('Part', 'Chapter', 'Scene', 'Log', 'Notes')}
LAYOUTS = {'Part': 'NEW-PAGE-HEADER-WITH-TEXT', 'Chapter': 'NEW-PAGE-HEADER-WITH-TEXT',
           'Scene': 'TEXT-SECTION', 'Log': 'TEXT-SECTION', 'Notes': 'TEXT-SECTION'}

LABELS = [('Academy', '0.702319 0.888276 0.974252'), ('USS Crete', '0.997722 0.89273 0.652569'),
          ('USS Enterprise', '0.993495 0.701207 0.732587'), ('USS Republic', '0.715855 0.948712 0.697692'),
          ('Research', '0.85 0.85 0.85')]
LABEL_ID = {n: i for i, (n, _) in enumerate(LABELS)}
STATUSES = ['To Do', 'Drafted', 'Revised', 'Final', 'Posted']
STATUS_ID = {n: i for i, n in enumerate(STATUSES)}


def setting(n):
    if 22 <= n <= 25 or n >= 51: return 'USS Crete'
    if n == 37 or 41 <= n <= 43: return 'USS Enterprise'
    if n in (38, 39): return 'USS Republic'
    return 'Academy'


# (keyword, colour group, pattern)
G = {'core': '0.85 0.33 0.31', 'friends': '0.36 0.62 0.86', 'officers': '0.95 0.73 0.25',
     'vulcans': '0.40 0.72 0.45', 'threads': '0.62 0.45 0.78'}
CAST = [
    ('Jim', 'core', r"\bJim(?:my)?\b|(?<!Sam )(?<!Winona )(?<!George )\bKirk\b"),
    ('Spock', 'core', r"\bSpock\b"), ('Bones', 'core', r"\bBones\b|\bMcCoy\b"), ('Kel', 'core', r"\bKel\b"),
    ('Gary Mitchell', 'friends', r"\bGary\b|\bMitchell\b"), ('Cal Tucker', 'friends', r"\bCal\b"),
    ('Stonn', 'friends', r"\bStonn\b"), ('Sam Kirk', 'friends', r"\bSam\b"), ('Areel Shaw', 'friends', r"\bAreel\b|\bShaw\b"),
    ('Joanna', 'friends', r"\bJoanna\b"), ('Vermila', 'friends', r"\bVermila\b"), ('Ochre', 'friends', r"\bOchre\b"),
    ('Finney', 'friends', r"\bFinney\b"), ('Curt', 'friends', r"\bCurt\b"), ('Brask', 'friends', r"\bBrask\b"),
    ('Pike', 'officers', r"\bPike\b"), ('Una', 'officers', r"\bUna\b"), ('Hollis', 'officers', r"\bHollis\b"),
    ('Archer', 'officers', r"\bArcher\b"), ('Okonjo', 'officers', r"\bOkonjo\b"), ('Quiste', 'officers', r"\bQuiste\b"),
    ('Abernathy', 'officers', r"\bAbernathy\b"), ('Halloran', 'officers', r"\bHalloran\b"), ('Kyle', 'officers', r"\bKyle\b"),
    ('Mensah', 'officers', r"\bMensah\b"), ('Kelso', 'officers', r"\bKelso\b"), ('Hernandez', 'officers', r"\bHernandez\b"),
    ('Ferrante', 'officers', r"\bFerrante\b"), ('Pham', 'officers', r"\bPham\b"), ('Boyce', 'officers', r"\bBoyce\b"),
    ('Satura', 'officers', r"\bSatura\b"), ('Ruiz', 'officers', r"\bRuiz\b"), ('Vaux', 'officers', r"\bVaux\b"),
    ('Jorrel', 'officers', r"\bJorrel\b"),
    ('Sarek', 'vulcans', r"\bSarek\b"), ('Amanda', 'vulcans', r"\bAmanda\b"), ("T'Pring", 'vulcans', r"\bT'Pring\b"),
    ("T'Mir", 'vulcans', r"\bT'Mir\b"), ("T'Vessa", 'vulcans', r"\bT'Vessa\b"),
    ('Talmadge', 'threads', r"\bTalmadge\b"), ('Finnegan', 'threads', r"\bFinnegan\b"), ('Brandt', 'threads', r"\bBrandt\b"),
    ('Varro', 'threads', r"\bVarro\b"), ('Varga', 'threads', r"\bVarga\b"), ('Dekker', 'threads', r"\bDekker\b"),
    ('Fenn', 'threads', r"\bFenn\b"), ('Ostrowski', 'threads', r"\bOstrowski\b"), ('Leland', 'threads', r"\bLeland\b"),
    ('Daystrom', 'threads', r"\bDaystrom\b"), ('Grax', 'threads', r"\bGrax\b"), ('Kortan', 'threads', r"\bKortan\b"),
    ('Gideon Paxton', 'threads', r"\bGideon\b|\bPaxton\b"), ('Sorel', 'threads', r"\bSorel\b"), ("th'Shiv", 'threads', r"\bth'Shiv\b"),
]
CAST_RE = [(i, re.compile(p)) for i, (_, _, p) in enumerate(CAST)]
# Logs are written in lowercase, so names there match case-insensitively. "Curt" stays exact: it's also a word.
CAST_RE_LOG = [(i, re.compile(p, re.I) if CAST[i][0] != 'Curt' else re.compile(p)) for i, (_, _, p) in enumerate(CAST)]


def keywords_for(text, log=False):
    return [i for i, rx in (CAST_RE_LOG if log else CAST_RE) if rx.search(text)]


def opening_words(text, n=28):
    w = plain(' '.join(l for l in text.splitlines() if l.strip())).strip('"“” ').split()
    return ' '.join(w[:n]) + ('…' if len(w) > n else '')


# ---------------------------------------------------------------- manuscript
LOG_RE = re.compile(r"^\*[A-Z][A-Za-z' ,.]*? log, ")
PARTS = [(1, 13, 'Part One: Year One'), (14, 25, 'Part Two: Year Two'),
         (26, 41, 'Part Three: Year Three'), (42, 50, 'Part Four: Year Four'), (51, 999, 'Part Five: USS Crete')]
PART_SYN = {'Part One: Year One': 'Terms 1–2. Intake, Vanguard, the scars, Section 31.',
            'Part Two: Year Two': 'Terms 3–4. The thread, the Embassy, and the Crete training cruise.',
            'Part Three: Year Three': 'Terms 5–6. Stonn, the Review Board, bonding fever, the Republic, and summer furlough.',
            'Part Four: Year Four': 'Terms 7–8. The Big Game, Reed, the seawall, and graduation.',
            'Part Five: USS Crete': 'Ensign Rada aboard the Crete: the rotation, the Sheliak and Armens.'}


def plain(s):
    return re.sub(r'\s+', ' ', re.sub(r'[*_#>`]', '', s)).strip()


def first_sentence(text, limit=35):
    t = plain(' '.join(l for l in text.splitlines() if l.strip()))
    m = re.match(r'(.+?[.!?][”"’)]?)(\s|$)', t)
    s = m.group(1) if m else t
    w = s.split()
    return ' '.join(w[:limit]) + ('…' if len(w) > limit else '')


def scene_title(text, n=6):
    line = plain(next(l for l in text.splitlines() if l.strip()))
    w = line.split()[:n]
    small = {'a', 'an', 'and', 'the', 'of', 'on', 'to', 'at', 'in', 'is', 'for', 'with', 'from', 'but', 'or', 'as', 'by', 'it', 'that'}
    while len(w) > 3 and w[-1].lower().strip(',;:.') in small:
        w.pop()
    return ' '.join(w).rstrip(',;:—–-.') or 'Untitled'


def log_who(text):
    head = text.splitlines()[0]
    if 'Kirk' in head: return "Jim's log"
    if 'Spock' in head: return "Spock's log"
    return "Alan's log"


def when_where(text):
    m = re.search(r'Alan Rada\.\s*(.*)', text)
    if not m: return ''
    s = re.split(r'["“]', m.group(1))[0]
    return plain(s).strip(' .*') or ''


def split_chapter(path):
    lines = open(path, encoding='utf-8').read().splitlines()
    num, title = re.match(r'## Chapter (\d+): (.+)', lines[1]).groups()
    body = [l for l in lines[2:] if not re.match(r'\*\*End of Chapter \d+\.?\*\*', l.strip())]
    secs, cur = [], []
    for l in body:
        if l.strip() == '---':
            secs.append(cur); cur = []
        elif LOG_RE.match(l) and any(s.strip() for s in cur):
            secs.append(cur); cur = [l]
        else:
            cur.append(l)
    secs.append(cur)
    out = []
    for s in secs:
        t = '\n'.join(s).strip()
        if t:
            out.append(('log' if LOG_RE.match(t.splitlines()[0]) else 'scene', t))
    return int(num), title.strip(), out


def build_manuscript(draft, chap_syn, stats):
    parts = {}
    for path in sorted(glob.glob(f'{CH}/ch[0-9][0-9]-*.md')):
        n, title, secs = split_chapter(path)
        pname = next(p for a, b, p in PARTS if a <= n <= b)
        if pname not in parts:
            parts[pname] = draft.add(Item(pname, 'Folder', synopsis=PART_SYN[pname], section=SECTION_TYPES['Part']))
        lab = LABEL_ID[setting(n)]
        ww = next((when_where(t) for k, t in secs if k == 'log' and 'Alan Rada' in t.splitlines()[0]), '')
        chap = parts[pname].add(Item(title, 'Folder', synopsis=chap_syn.get(str(n)), label=lab,
                                     status=STATUS_ID['Drafted'], section=SECTION_TYPES['Chapter'],
                                     fields=[('whenwhere', ww)] if ww else []))
        chap.num, chap.outline = n, []
        for kind, text in secs:
            if kind == 'log':
                lines = text.splitlines()
                if lines[0].rstrip().endswith('*') and len(lines) > 1:
                    body = '\n'.join(lines[1:])
                else:
                    body = re.sub(r"^\*?(?:Cadet's|Ensign's|Personal) log, (?:Alan Rada|James T\. Kirk|Ensign Spock)\.\s*", '', text)
                it = Item(log_who(text), 'Text', rtf=md_rtf(text + '\n', manuscript=True),
                          synopsis=opening_words(body), label=lab, status=STATUS_ID['Drafted'],
                          section=SECTION_TYPES['Log'], keywords=keywords_for(text, log=True))
            else:
                it = Item(scene_title(text), 'Text', rtf=md_rtf(text + '\n', manuscript=True),
                          synopsis=first_sentence(text), label=lab, status=STATUS_ID['Drafted'],
                          section=SECTION_TYPES['Scene'], keywords=keywords_for(text))
            chap.add(it)
            stats['docs'] += 1; stats['words'] += len(text.split()); stats['logs'] += kind == 'log'
        stats['chapters'] += 1
    return parts


# ---------------------------------------------------------------- research
def md_item(path, title, label='Research', synopsis=None):
    return Item(title, 'Text', rtf=md_rtf(open(path, encoding='utf-8').read()), label=LABEL_ID[label],
                synopsis=synopsis, compile_=False)


def split_profiles(path):
    s = open(path, encoding='utf-8').read()
    chunks = re.split(r'(?m)^## ', s)
    out = []
    for c in chunks[1:]:
        head, _, body = c.partition('\n')
        name = re.split(r' \(', head)[0].strip()
        out.append((name, f'# {head.strip()}\n{body.replace(chr(10) + "---" + chr(10), chr(10))}'))
    return out


def build_research(research):
    R = research
    bible = R.add(Item('Story Bible', 'Folder', compile_=False))
    bible.add(md_item(f'{SRC}/writing-rules.md', 'Writing rules', synopsis='The standing rules for every chapter, on one page.'))
    bible.add(md_item(f'{SRC}/next-chapter.md', 'Next chapters: plan and open questions', synopsis='The Chapter 56 brief: where things stand, open threads, rolls to set, questions for Arcadia.'))
    bible.add(md_item(f'{CH}/retcons.md', 'Retcon log', synopsis='Changes to established facts, and which chapters were edited.'))
    bible.add(md_item(f'{CH}/craft-notes.md', 'Craft notes', synopsis="Arcadia's standing corrections, with reasons."))
    bible.add(md_item(f'{CH}/threads-and-contacts.md', 'Threads and contacts ledger', synopsis='Every roll result, open thread and contact.'))
    bible.add(md_item(f'{CH}/ledger-ch55-onward.md', 'Threads and contacts: Ch55 onward', synopsis='Roll results and open threads from Chapter 55, plus the Ch52–54 re-edit addendum.'))
    bible.add(md_item(f'{CH}/roadmap-2254-2266.md', 'Roadmap, graduation to 2266', synopsis='Post-Academy frame and mission map.'))
    bible.add(md_item(f'{CH}/re-edit-carry-forward.md', 'Re-edit carry-forward log (Nov 19)', synopsis='What each chapter now establishes, and what later chapters must honor.'))
    bible.add(md_item(f'{CH}/re-edit-plan.md', 'Re-edit plan (Nov 19)', synopsis='Tiers, progress and decisions for the Ch1–55 re-edit.'))
    aud = bible.add(Item('Audits (Nov 18–19)', 'Folder', compile_=False))
    for f, t in (('kirk-spock-characterization-audit.md', 'Kirk and Spock characterization audit'), ('bones-characterization-audit.md', 'Bones characterization audit'),
                 ('alan-characterization-audit.md', 'Alan characterization audit'), ('relationship-pacing-audit.md', 'Relationship pacing audit'),
                 ('repetition-audit.md', 'Repetition audit')):
        aud.add(md_item(f'{CH}/{f}', t))

    chars = R.add(Item('Characters', 'Folder', compile_=False))
    for name, md in split_profiles(f'{CH}/vulcan-character-profiles.md'):
        kw = [i for i, (k, _, _) in enumerate(CAST) if k.split()[0] in name or name.split()[0] in k]
        if 'Kirk' in name: kw = [0]
        it = chars.add(Item(name, 'Text', rtf=md_rtf(md), label=LABEL_ID['Research'], compile_=False, keywords=kw[:1]))
    chars.add(md_item(f'{CH}/alan-abilities.md', "Alan's abilities model", synopsis='Telepathy tiers, the edge and t\'sai-vel.'))
    chars.add(md_item(f'{CH}/character-profiles-kirk-spock-mccoy.md', 'Kirk, Spock and McCoy profiles'))
    chars.add(md_item(f'{CH}/dialogue-bank-kirk-spock-mccoy.md', 'Dialogue bank: Kirk, Spock and McCoy'))
    chars.add(md_item(f'{CH}/bones-casebook.md', "Bones's casebook", synopsis='Offscreen injuries and reactions for callbacks; which lines are spent.'))
    chars.add(md_item(f'{CH}/supporting-cast-audit-and-crew-cards.md', 'Supporting cast audit and crew cards'))
    chars.add(md_item(f'{CH}/starfleet-speech-registers.md', 'Starfleet speech registers'))

    ships = R.add(Item('Ships', 'Folder', compile_=False))
    ships.add(md_item(f'{CH}/crete-manifest.md', 'USS Crete: ship and crew manifest'))
    ships.add(Item('USS Crete: STA 2e ship sheet', 'PDF', pdf=f'{W}/assets/USS_Crete_STA2e_2254.pdf', label=LABEL_ID['Research'], compile_=False))

    sci = R.add(Item('Species and Science', 'Folder', compile_=False))
    sci.add(md_item(f'{CH}/vulcanoid-species-bible.md', 'Vulcanoid species bible', synopsis='Physiology, psychology and culture: the master reference.'))
    sci.add(md_item(f'{CH}/reference-core-dynamo-propulsion.md', 'Core-dynamo field propulsion'))
    sci.add(md_item(f'{CH}/xenology-ledger-2026-11-19.md', 'Xenology ledger (Nov 19)'))
    sci.add(md_item(f'{CH}/reference-research-handoff-nov14.md', 'Research handoff (Nov 14)', synopsis='Planet, physiology and genetics framework, with evidence status. Read with the bible.'))

    lang = R.add(Item('Vulcan Language', 'Folder', compile_=False))
    lang.add(md_item(f'{SRC}/vulcan-grammar.md', 'Grammar quick reference'))
    lang.add(md_item(DICT_VE, 'Dictionary: Vulcan to English'))
    lang.add(md_item(f'{SRC}/dictionary-english-vulcan.md', 'Dictionary: English to Vulcan'))

    gs = R.add(Item('Game Sheets', 'Folder', compile_=False))
    for sub, pat in (("Alan: Captain's Log sheets", 'Alan_Rada_CaptainsLog_*.pdf'), ('Alan: STA 2e sheets', 'Alan_Rada_STA2e_*.pdf')):
        f = gs.add(Item(sub, 'Folder', compile_=False))
        for p in sorted(glob.glob(f'{W}/assets/sheets/{pat}')):
            t = os.path.basename(p)[:-4].replace('Alan_Rada_', '').replace('CaptainsLog_', '').replace('STA2e_', '').replace('_', ' ')
            f.add(Item(t, 'PDF', pdf=p, label=LABEL_ID['Research'], compile_=False))

    raw = R.add(Item('Raw Sources', 'Folder', compile_=False))
    for p, t in ((f'{CH}/raw-gemini-vulcanoid-biology.txt', 'Gemini: Vulcanoid biology'),
                 (f'{CH}/raw-gemini-core-dynamo-propulsion.txt', 'Gemini: core-dynamo propulsion'),
                 (f'{CH}/raw-ks-biology-prompt-transcript.txt', 'K/S biology and prompt transcript'),
                 (f'{CH}/raw-holistic-physiology-andrology.txt', 'Holistic physiology and andrology (Nov 14)')):
        raw.add(Item(t, 'Text', rtf=txt_rtf(open(p, encoding='utf-8').read()), label=LABEL_ID['Research'], compile_=False))

    R.add(md_item(f'{W}/README.md', 'About this project', synopsis='How the project is organized and how to compile it.'))


def build_templates(tpl):
    t = f'{SRC}/templates'
    ch = tpl.add(Item('Chapter', 'Folder', synopsis='A new chapter: scenes, then the log.', section=SECTION_TYPES['Chapter']))
    ch.add(Item('Scene', 'Text', rtf=md_rtf(open(f'{t}/01-scene.md').read(), True), section=SECTION_TYPES['Scene']))
    ch.add(Item("Alan's log", 'Text', rtf=md_rtf(open(f'{t}/02-ensigns-log.md').read(), True), section=SECTION_TYPES['Log']))
    for f, title, sec in (('01-scene.md', 'Scene', 'Scene'), ('02-ensigns-log.md', "Ensign's log", 'Log'),
                          ('03-spock-message.md', "Spock's message", 'Scene'), ('04-roll-table.md', 'Roll table', 'Notes'),
                          ('05-mission-brief.md', 'Mission brief', 'Notes'), ('06-character-sheet.md', 'Character sheet', 'Notes'),
                          ('07-species-sheet.md', 'Species sheet', 'Notes')):
        tpl.add(Item(title, 'Text', rtf=md_rtf(open(f'{t}/{f}').read(), sec in ('Scene', 'Log')), section=SECTION_TYPES[sec]))


# ---------------------------------------------------------------- write
def scrivx(draft, research, tpl, trash):
    roots = [('DraftFolder', draft), ('ResearchFolder', research)]
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         f'<ScrivenerProject Identifier="{U()}" Version="2.0" Creator="SCRMAC-3.1.4-12105" Device="carrington-build" Author="" Modified="{NOW}" ModID="{U()}">',
         '    <Binder>']
    for typ, it in roots:
        it.type = typ
        L.append(it.xml(2))
    L.append(tpl.xml(2))
    trash.type = 'TrashFolder'
    L.append(trash.xml(2))
    L += ['    </Binder>', '    <Collections>',
          f'        <Collection Type="Binder" ID="{U()}" Color="0.974804 0.974804 0.974804">', '            <Title>Binder</Title>', '        </Collection>',
          f'        <Collection Type="RecentSearch" ID="{U()}" Color="0.922173 0.818612 0.999627">', '            <Title>Search Results</Title>', '        </Collection>',
          '    </Collections>', '    <Keywords>']
    for i, (k, g, _) in enumerate(CAST):
        L += [f'        <Keyword ID="{i}" Color="{G[g]}">', f'            <Title>{x(k)}</Title>', '        </Keyword>']
    L += ['    </Keywords>', '    <SectionTypes>', '        <TypeDefinitions>']
    L += [f'            <Type ID="{v}">{k}</Type>' for k, v in SECTION_TYPES.items()]
    S = SECTION_TYPES
    L += ['        </TypeDefinitions>', '        <LevelTypes>',
          '            <Folders>', f'                <Type>{S["Part"]}</Type>', f'                <Type>{S["Chapter"]}</Type>', '            </Folders>',
          '            <Containers>', f'                <Type>{S["Scene"]}</Type>', '            </Containers>',
          '            <Files>', f'                <Type>{S["Chapter"]}</Type>', f'                <Type>{S["Scene"]}</Type>', f'                <Type>{S["Scene"]}</Type>', '            </Files>',
          '        </LevelTypes>', '    </SectionTypes>',
          '    <LabelSettings>', '        <Title>Setting</Title>', '        <DefaultLabelID>-1</DefaultLabelID>', '        <Labels>', '            <Label ID="-1">No Label</Label>']
    L += [f'            <Label ID="{i}" Color="{c}">{x(n)}</Label>' for i, (n, c) in enumerate(LABELS)]
    L += ['        </Labels>', '    </LabelSettings>',
          '    <StatusSettings>', '        <Title>Status</Title>', '        <DefaultStatusID>-1</DefaultStatusID>', '        <StatusItems>', '            <Status ID="-1">No Status</Status>']
    L += [f'            <Status ID="{i}">{x(n)}</Status>' for i, n in enumerate(STATUSES)]
    L += ['        </StatusItems>', '    </StatusSettings>',
          '    <CustomMetaDataSettings>', '        <MetaDataField ID="whenwhere" Type="Text" Wraps="No" Align="Left">', '            <Title>When and where</Title>', '        </MetaDataField>', '    </CustomMetaDataSettings>',
          '    <ProjectTargets Notify="No">',
          f'        <DraftTarget Type="Words" CountIncludedOnly="Yes" CurrentCompileGroupOnly="No" Deadline="{NOW}" IgnoreDeadline="Yes">0</DraftTarget>',
          f'        <SessionTarget Type="Words" CountDraftOnly="Yes" AllowNegatives="Yes" NextResetDate="{NOW}" ResetType="Time" ResetTime="00:00" DeterminedFromDeadline="No" WritingDays="" CanWriteOnDeadlineDate="No">0</SessionTarget>',
          f'        <PreviousSession Words="0" Characters="0" Date="{NOW}"/>', '    </ProjectTargets>',
          f'    <RecentWritingHistory Date="{NOW}">', '        <DraftWordCount>0</DraftWordCount>', '        <DraftCharCount>0</DraftCharCount>', '        <OtherWordCount>0</OtherWordCount>', '        <OtherCharCount>0</OtherCharCount>', '    </RecentWritingHistory>',
          f'    <TemplateFolderUUID>{tpl.id}</TemplateFolderUUID>',
          '    <PrintSettings PaperSize="612.0,792.0" LeftMargin="72.0" RightMargin="72.0" TopMargin="90.0" BottomMargin="90.0" PaperType="na-letter" Orientation="Portrait" HorizontalPagination="Clip" VerticalPagination="Auto" ScaleFactor="1.0" HorizontallyCentered="Yes" VerticallyCentered="Yes" Collates="Yes" PagesAcross="1" PagesDown="1"/>',
          '</ScrivenerProject>', '']
    return '\n'.join(L)


def compile_xml():
    L = ['<?xml version="1.0" encoding="UTF-8"?>', '<CompileSettings>', '    <ProjectSettings>',
         '        <Content Scope="Included">', '            <Filter State="Off" Exclude="No" Type="Label">', '                <Label>-1</Label>', '                <Status>-1</Status>', '            </Filter>', '        </Content>',
         '        <Options>', '            <RemoveComments>Yes</RemoveComments>', '            <RemoveAnnotations>Yes</RemoveAnnotations>', '            <ResampleImages DPI="72">No</ResampleImages>', '            <ConvertTablesAndListToMMD>Yes</ConvertTablesAndListToMMD>', '        </Options>',
         '        <MetaData>', '            <ProjectTitle>Star Trek: Carrington</ProjectTitle>', '            <ProjectAbbreviatedTitle>Carrington</ProjectAbbreviatedTitle>',
         '            <Authors>', '                <Author Role="aut">Arcadia</Author>', '            </Authors>', '            <EbookLanguage>en</EbookLanguage>', '        </MetaData>',
         '    </ProjectSettings>', '    <CurrentFileType>Print</CurrentFileType>',
         '    <FormatSettings>', '        <Format ID="DEFAULT">', '            <SectionLayouts>']
    L += [f'                <Type ID="{SECTION_TYPES[k]}">{v}</Type>' for k, v in LAYOUTS.items()]
    L += ['            </SectionLayouts>', '        </Format>', '    </FormatSettings>', '    <LastUsedFormats/>', '</CompileSettings>', '']
    return '\n'.join(L)


def write_project(draft, research, tpl, trash):
    shutil.rmtree(PROJ, ignore_errors=True)
    os.makedirs(f'{PROJ}/Files/Data'); os.makedirs(f'{PROJ}/Settings')
    open(f'{PROJ}/Files/version.txt', 'w').write('23')
    shutil.copy(f'{SRC}/styles.xml', f'{PROJ}/Files/styles.xml')
    open(f'{PROJ}/Settings/compile.xml', 'w', encoding='utf-8').write(compile_xml())
    special = {draft.id, research.id, trash.id}
    for root in (draft, research, tpl, trash):
        for it in root.walk():
            if it.id in special: continue
            if not (it.rtf or it.pdf or it.synopsis): continue
            d = f'{PROJ}/Files/Data/{it.id}'
            os.makedirs(d)
            if it.rtf: open(f'{d}/content.rtf', 'w', encoding='ascii').write(it.rtf)
            if it.pdf: shutil.copy(it.pdf, f'{d}/content.pdf')
            if it.synopsis: open(f'{d}/synopsis.txt', 'w', encoding='utf-8').write(it.synopsis)
    open(f'{PROJ}/{NAME}.scrivx', 'w', encoding='utf-8').write(scrivx(draft, research, tpl, trash))


def write_opml(draft):
    def node(it, depth):
        p = '  ' * depth
        title = it.title
        if hasattr(it, 'num'): title = f'Chapter {it.num}: {it.title}'
        note = f' _note="{x(it.synopsis)}"' if it.synopsis else ''
        if it.children:
            return f'{p}<outline text="{x(title)}"{note}>\n' + '\n'.join(node(c, depth + 1) for c in it.children) + f'\n{p}</outline>'
        return f'{p}<outline text="{x(title)}"{note}/>'
    body = '\n'.join(node(c, 2) for c in draft.children)
    s = ('<?xml version="1.0" encoding="UTF-8"?>\n<opml version="2.0">\n  <head>\n    <title>Star Trek: Carrington outline</title>\n'
         f'  </head>\n  <body>\n{body}\n  </body>\n</opml>\n')
    open(f'{OUT}/Carrington corkboard outline.opml', 'w', encoding='utf-8').write(s)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    chap_syn = json.load(open(f'{SRC}/chapter_synopses.json'))
    stats = dict(chapters=0, docs=0, logs=0, words=0)
    draft = Item('Manuscript', 'DraftFolder')
    research = Item('Research', 'ResearchFolder', compile_=False)
    tpl = Item('Template Sheets', 'Folder', compile_=False)
    trash = Item('Trash', 'TrashFolder', compile_=False)
    build_manuscript(draft, chap_syn, stats)
    build_research(research)
    build_templates(tpl)
    write_project(draft, research, tpl, trash)
    write_opml(draft)
    print(stats, 'binder items:', sum(1 for r in (draft, research, tpl, trash) for _ in r.walk()))
