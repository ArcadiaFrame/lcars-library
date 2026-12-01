"""Build two Scrivener 3 projects:
  1. "STA Captain's Log" - a blank STA 2e / Captain's Log campaign notebook, ready for File > Save As Template.
  2. "Polis Legacy - Carrington (STA)" - the same skeleton with the Polis Legacy / Carrington campaign nested in.

Reuses the verified .scriv writer pieces from carrington/scrivener/build_scriv.py (binder XML, RTF, Data folders).
Usage: python3 build_sta.py
"""
import glob, json, os, re, shutil, sys, zipfile
from collections import defaultdict

sys.path.insert(0, '/home/claude/carrington/scrivener')
import build_scriv as B  # noqa: E402
import sta_spec as SP     # noqa: E402

HERE = '/home/claude/statemplate'
SRC = f'{HERE}/src'
OUT = f'{HERE}/out'
CH = '/home/claude/carrington'
Item, md_rtf, U, x, NOW = B.Item, B.md_rtf, B.U, B.x, B.NOW

# ---------------------------------------------------------------- project vocab
SECTION_TYPES = {k: U() for k in ('Part', 'Chapter', 'Scene', 'Log', 'Notes', 'Mission', 'Act', 'Play Scene')}
LAYOUTS = {'Part': 'NEW-PAGE-HEADER-WITH-TEXT', 'Chapter': 'NEW-PAGE-HEADER-WITH-TEXT', 'Scene': 'TEXT-SECTION',
           'Log': 'TEXT-SECTION', 'Notes': 'TEXT-SECTION', 'Mission': 'NEW-PAGE-HEADER-WITH-TEXT',
           'Act': 'NEW-PAGE-HEADER-WITH-TEXT', 'Play Scene': 'TEXT-SECTION'}
LABELS = [('Social', '0.99 0.80 0.80'), ('Exploration', '0.75 0.90 0.98'), ('Investigation', '0.86 0.80 0.98'),
          ('Action', '0.99 0.70 0.55'), ('Starship', '0.70 0.80 0.99'), ('Downtime', '0.80 0.95 0.75'),
          ('Command Log', '0.99 0.92 0.65'), ('Reference', '0.85 0.85 0.85')]
LABEL_ID = {n: i for i, (n, _) in enumerate(LABELS)}
STATUSES = ['Planned', 'In Play', 'Played', 'To Write', 'Drafted', 'Revised', 'Final']
STATUS_ID = {n: i for i, n in enumerate(STATUSES)}
FIELDS = [('stardate', 'Stardate'), ('shipday', 'Ship Day'), ('mission', 'Mission'), ('act', 'Act'),
          ('delta', 'Delta'), ('pov', 'POV'), ('bookref', 'Book Ref')]
GENERIC_KW = [('Open Thread', '0.62 0.45 0.78'), ('Canon Checkpoint', '0.40 0.60 0.85'), ('Advantage', '0.40 0.72 0.45'),
              ('Complication', '0.85 0.33 0.31'), ('Injury', '0.80 0.20 0.20'), ('Milestone', '0.95 0.73 0.25'),
              ('Oracle', '0.00 0.55 0.60'), ('Combat', '0.70 0.30 0.10'), ('Ally', '0.36 0.62 0.86'),
              ('Adversary', '0.55 0.10 0.10'), ('Faction', '0.50 0.50 0.50'), ('Track Shift', '0.30 0.30 0.70'),
              ('Intervention', '0.75 0.55 0.10')]

# make build_scriv's manuscript builder speak this project's vocabulary
B.SECTION_TYPES = SECTION_TYPES
B.LABEL_ID = defaultdict(lambda: None)
B.STATUS_ID = STATUS_ID


def md(path, title, synopsis=None, label='Reference', sub=None):
    s = open(path, encoding='utf-8').read()
    for a, b in (sub or {}).items():
        s = s.replace(a, b)
    return Item(title, 'Text', rtf=md_rtf(s), synopsis=synopsis, label=LABEL_ID.get(label), compile_=False)


def mdtext(text, title, synopsis=None, label='Reference'):
    return Item(title, 'Text', rtf=md_rtf(text), synopsis=synopsis, label=LABEL_ID.get(label), compile_=False)


def script(lines, title, synopsis=None, label=None, section='Play Scene', compile_=True, fields=()):
    return Item(title, 'Text', rtf=SP.script_rtf(lines), synopsis=synopsis,
                label=LABEL_ID.get(label) if label else None, section=SECTION_TYPES[section],
                compile_=compile_, fields=list(fields))


# ---------------------------------------------------------------- play documents
SCENE = [
    ('Scene Heading', 'STARDATE ____ · DAY __ · USS ____ — LOCATION · POV ____'),
    ('GM Note', '[GM] Act __, scene __ of __. Goal: ____. Threat at start: __. Momentum: __.'),
    ('Action', 'What the scene opens on: who is here, what is wrong, what the scene traits are (Core p.250).'),
    ('Character', 'NAME'),
    ('Parenthetical', '(a beat)'),
    ('Dialogue', 'What they say.'),
    ('Oracle', 'ORACLE › Q: ____? · Odds: ____ (Yes on 1–__) · CL p.254'),
    ('Outcome', '→ d20 __ → YES / NO. Meaning: ____'),
    ('Roll', 'ROLL › Who: ____ · Attr + Dept: ____ + ____ = TN __ · Focus: ____ (crit ≤ __) · Difficulty __ · '
             'Dice: __d20 (bought __ with Momentum / Threat) · Complication range: 20'),
    ('Outcome', '→ Rolled __, __ · Successes __ · Complications __ · PASS / FAIL / AT COST · Momentum +__'),
    ('Tracks', 'TRACKS › Momentum __ → __ · Threat __ → __ · Determination __ · Stress __ / __'),
    ('Book Ref', 'REF › Core p.257 [PDF 261] (attempting a task)'),
    ('Log Entry', "Captain's log, supplemental. ____"),
    ('Scene Close', "CLOSE › Delta __: ▲ / ✕ · Universe's turn: d20 __ vs Threat __ → event / none · "
                    'Momentum ebb −1 → __ · Bridge and Roll log updated'),
    ('Transition', 'CUT TO:'),
]
TABLE = [
    ('Roll', 'ROLL › Table (set before rolling): ____ · 1–7 ____ · 8–14 ____ · 15–20 ____ · d20'),
    ('Outcome', '→ d20 __ → ____'),
]
COMBAT = [
    ('Scene Heading', 'STARDATE ____ · USS ____ — LOCATION · ROUND __'),
    ('GM Note', '[GM] Personal (Core pp.284–293) or starship (pp.294–313)? Who has the initiative? '
                'Keep the Initiative used this round (2 Momentum, p.260)?'),
    ('Action', 'The situation at the top of the round: positions, zones, shields, cover.'),
    ('Roll', 'ROLL › Attack: who ____ · weapon / system ____ · Attr + Dept = TN __ · Difficulty __ · Dice __d20'),
    ('Outcome', '→ Rolled __, __ · Successes __ · Damage __ (+ Momentum) · Complications __'),
    ('Tracks', 'TRACKS › Target Stress / Shields __ → __ · Breaches __ · Injury? · Momentum __ · Threat __'),
    ('Roll', 'ROLL › Opposition: who ____ · action ____ · Difficulty __ · Threat spent __'),
    ('Outcome', '→ ____'),
    ('Book Ref', 'REF › Direct: no +1 Difficulty ⚑ (Errata p.289) · Defensive Fire ⚑ (p.305) · Minor actions not Immediate ⚑ (p.288)'),
    ('Scene Close', 'CLOSE › Round __ ends. Next: ____'),
]
LAUNCH = [
    ('Scene Heading', 'MISSION __ — LAUNCH · STARDATE ____ · DAY __'),
    ('Book Ref', 'REF › CL pp.181–184 [PDF 187–190] (the seven steps); matrixes CL pp.257–316'),
    ('GM Note', '[GM] Set every table below before you roll it, then state the result.'),
    ('Roll', 'ROLL › 1. Mission Type (CL p.257) · d20 __ → ____ · then that type\'s matrix (p.__) · d20 __ → ____'),
    ('Outcome', '→ Orders, in one line: ____'),
    ('Roll', 'ROLL › 2. Incident (CL p.267) d20 __ → ____ · Theme (p.267) d20 __ → ____'),
    ('Outcome', '→ Inciting incident: ____'),
    ('Roll', 'ROLL › 3. Starting edge: d20 __ (even = Advantage p.268 · odd = Complication p.269) · d20 __ → ____'),
    ('Roll', 'ROLL › 4. Encounter: Type of Encounter (CL p.270) d20 __ → ____ · sub-matrix d20 __ → ____'),
    ('Roll', 'ROLL › 5. People, places, things: NPCs (p.281ff) ____ · World or location (pp.294–307) ____ · Extras (pp.312–316) ____'),
    ('Oracle', 'ORACLE › Anything the setup leaves open? Q: ____ · Odds ____'),
    ('Outcome', '→ ____'),
    ('GM Note', '[GM] Directives this mission (Core p.262): ____. Brief or adventure used, if any (06 Rules Reference › Mission sources): ____'),
    ('Tracks', 'TRACKS › Threat 2 (episode start ✎) · Momentum 0 · Determination 1 each · Tracker 5 / 5 / 5'),
    ('Log Entry', "Captain's log, stardate ____. (Opening log, CL p.234.) ____"),
    ('Transition', 'CUT TO:'),
]
DEBRIEF = [
    ('Scene Heading', 'MISSION __ — DEBRIEF · STARDATE ____'),
    ('Tracks', 'TRACKS › Mission Tracker: ▲ __ · ✕ __ of __ · Momentum __ · Threat __ · Determination __'),
    ('Action', 'Mission result (CL p.186): count the filled deltas against the X\'d ones. What did the mission achieve?'),
    ('Log Entry', "The Captain's Reflections (CL p.249): ____"),
    ('Roll', 'ROLL › Track shifts: one oracle question per track (Bible › Polities and tracks) · Odds ____'),
    ('Outcome', '→ ____'),
    ('Action', 'Milestones and advancement (Core p.166; CL p.135). Challenged values rewritten (Core p.263). Supporting characters improved (Core p.144).'),
    ('Action', 'Threads opened and closed → 01 Bridge › Open threads. Promises → Due list.'),
    ('Book Ref', 'REF › Core pp.166–176 [PDF 170–180] · CL pp.248–250 [PDF 254–256]'),
    ('Transition', 'END OF MISSION'),
]
IPAD_NOTE = ('GM Note', '[GM] iPad: this document stays in normal text mode. Choose each paragraph\'s style from '
                        '¶ Styles; the styles have the same names as the script elements.')
RECAP = ("# Previously…\n\n*Session recap: three to five lines, written at the end of a sitting.*\n\n"
         "- Where we are:\n- What just happened:\n- What's at stake:\n- First thing next time:\n")


def mission_folder(num='__', title='[Title]', ipad=False):
    pre = [IPAD_NOTE] if ipad else []
    f = Item(f'Mission {num} — {title}', 'Folder', synopsis='Launch, three acts, debrief.', section=SECTION_TYPES['Mission'],
             fields=[('mission', f'{num} {title}')])
    f.add(script(pre + LAUNCH, 'Launch', 'The seven Captain\'s Log steps, set before rolling.', label='Command Log'))
    for act in ('One', 'Two', 'Three'):
        a = f.add(Item(f'Act {act}', 'Folder', section=SECTION_TYPES['Act'], fields=[('act', act)]))
        if act == 'One':
            a.add(script(pre + SCENE, 'Scene 1', 'First scene. Add more from Template Sheets.', fields=[('act', act)]))
    f.add(script(pre + DEBRIEF, 'Debrief', 'Tracker count, reflections, track shifts, advancement.', label='Command Log'))
    return f


def element_cheat():
    lines = [('Body', 'Every STA Log element, formatted exactly as the script format and the styles define it. '
                      'Desktop: Tab and Return move between them. iPad: pick from ¶ Styles.')]
    for n, k, *_ in SP.ELEMENTS:
        ex = {'Scene Heading': 'STARDATE 2254.80 · DAY 80 · USS CRETE — SCIENCE LAB · POV ALAN',
              'Action': 'The core samples hum in their racks.', 'Character': 'T\'VESSA', 'Parenthetical': '(not looking up)',
              'Dialogue': 'The assignment is the mineralogy.', 'Oracle': 'ORACLE › Q: Is the Seep still flowing? · Odds: Probable (Yes on 1–15)',
              'Roll': 'ROLL › Alan · Reason + Science = 9 + 4 = TN 13 · Focus Xenogeology (crit ≤ 4) · Difficulty 2 · 2d20',
              'Outcome': '→ Rolled 3, 11 · 3 successes (1 crit) · PASS · Momentum +1',
              'Tracks': 'TRACKS › Momentum 2 → 3 · Threat 2 · Determination 0 · Stress 2 / 10',
              'GM Note': '[GM] Hold the hydrology reveal for Act Two.', 'Book Ref': 'REF › Core p.257 [PDF 261]',
              'Log Entry': 'Ensign\'s log. the water is more interesting.',
              'Scene Close': 'CLOSE › Delta 3: ▲ · Universe\'s turn: d20 14 vs Threat 2 → none · Momentum 3 → 2',
              'Transition': 'CUT TO:'}[n]
        lines.append(('GM Note', f'[GM] {n} ({k}):'))
        lines.append((n, ex))
    return script(lines, 'Element cheat sheet', 'Every element, with an example line.', section='Notes', compile_=False)


def build_templates(tpl):
    d = tpl.add(Item('Desktop (script mode)', 'Folder', compile_=False,
                     synopsis='Switch each to Format › Scriptwriting › STA Log once (setup A6).'))
    d.add(script(SCENE, 'Play Scene', 'A scene in STA Log elements.'))
    d.add(script(COMBAT, 'Combat Round', 'One round of personal or starship conflict.', label='Action'))
    d.add(script(TABLE, 'Roll Table', 'A table set before rolling.', section='Notes'))
    d.add(script(LAUNCH, 'Mission Launch', 'The seven Captain\'s Log steps.', label='Command Log'))
    d.add(script(DEBRIEF, 'Mission Debrief', 'Close a mission.', label='Command Log'))
    d.add(mission_folder())
    i = tpl.add(Item('iPad (styles)', 'Folder', compile_=False,
                     synopsis='Normal text mode; use ¶ Styles. Link the styles once on the desktop (setup B).'))
    i.add(script([IPAD_NOTE] + SCENE, 'Play Scene (iPad)'))
    i.add(script([IPAD_NOTE] + COMBAT, 'Combat Round (iPad)', label='Action'))
    i.add(script([IPAD_NOTE] + TABLE, 'Roll Table (iPad)', section='Notes'))
    i.add(mission_folder(ipad=True))
    s = tpl.add(Item('Sheets', 'Folder', compile_=False))
    for f, t in (('sheet-pc', 'Player Character (2e)'), ('sheet-supporting', 'Supporting Character'), ('sheet-npc', 'NPC'),
                 ('sheet-ship', 'Starship'), ('sheet-species', 'Species'), ('sheet-location', 'Location'), ('sheet-faction', 'Faction')):
        s.add(md(f'{SRC}/tpl/{f}.md', t))
    p = tpl.add(Item('Prose', 'Folder', compile_=False))
    ch = p.add(Item('Chapter', 'Folder', section=SECTION_TYPES['Chapter']))
    ch.add(Item('Scene', 'Text', rtf=md_rtf('Write the scene here.\n', True), section=SECTION_TYPES['Scene']))
    ch.add(Item('Log', 'Text', rtf=md_rtf(open(f'{SRC}/tpl/prose-log.md').read(), True), section=SECTION_TYPES['Log']))
    p.add(Item('Scene', 'Text', rtf=md_rtf('Write the scene here.\n', True), section=SECTION_TYPES['Scene']))
    p.add(Item('Log', 'Text', rtf=md_rtf(open(f'{SRC}/tpl/prose-log.md').read(), True), section=SECTION_TYPES['Log']))
    p.add(mdtext(RECAP, 'Session Recap'))


def setup_doc():
    s = open(f'{SRC}/start/02-one-time-setup.md').read().replace('{{TABLE}}', SP.md_table()).replace('{{USES}}', SP.uses_list())
    return mdtext(s, 'One-time setup', 'The STA Log script format (desktop), styles (iPad), and Save As Template.')


RULES = [('00-how-to-read-refs', 'How the references work', 'Page convention, errata flags, abbreviations.'),
         ('01-task-resolution', 'Task resolution', 'Core pp.253–259.'),
         ('02-momentum-threat-determination', 'Momentum, Threat, Determination', 'Core pp.259–265, 323–328.'),
         ('03-extended-tasks-challenges', 'Extended tasks and challenges', 'Core pp.268–273, 329–333.'),
         ('04-conflict', 'Conflict: social, personal, starship', 'Core pp.275–313.'),
         ('05-characters-advancement', 'Characters, talents, advancement', 'Core pp.97–176.'),
         ('06-starships', 'Starships and stations', 'Core pp.178–236; Tech Manual errata.'),
         ('07-captains-log-procedure', "Captain's Log solo procedure", 'CL launch, tracker, tasks, matrix, page index.'),
         ('08-errata-log', 'Errata log (Aug 2026)', 'Every errata entry, by book.'),
         ('09-hybrid-solo-rules', 'Hybrid solo rules ✎', 'House rules: CL story, 2e rolls.'),
         ('10-interventions', 'Interventions table ✎', 'House rule.'),
         ('11-mission-sources', 'Mission sources by era', 'Briefs, adventures and setting refs.'),
         ('12-solo-gm-hints', 'Solo GM hints', 'Oracle margins, tables, pacing, people, record-keeping, prose.')]
GENERIC_SUB = {'Wherever Alan is; Progenitor sites': 'Progenitor sites; anyone carrying Progenitor code',
               "Alan's pattern advances a stage; Q and Section 31 notice": 'A hidden trait advances; Q and Section 31 notice'}


def split_md(path):
    s = open(path, encoding='utf-8').read()
    head, *parts = re.split(r'(?m)^## ', s)
    intro = head.split('\n', 1)[1].strip() if '\n' in head else ''
    out = []
    for p in parts:
        t, _, body = p.partition('\n')
        out.append((t.strip(), f'# {t.strip()}\n\n{intro}\n\n{body.strip()}\n'))
    return out


def widen(text):
    """Narrow die column, wide result columns: pandoc reads relative widths from the separator dashes."""
    def sep(m):
        n = m.group(0).count('|') - 1
        return '|' + '|'.join(['----'] + ['-' * (40 // max(1, n - 1))] * (n - 1)) + '|'
    return re.sub(r'(?m)^\|(?:-{3,}\|)+$', sep, text)


def build_tables(folder, campaign):
    bk = folder.add(Item('Book tables (fill-in)', 'Folder', compile_=False,
                         synopsis='Die ranges and page refs set; copy the results in from your own books.'))
    names = {'CL': "Captain's Log", 'Core': 'Core Rulebook', 'Tech': 'Technical Manual', 'Expl': 'Exploration Guide', 'C23': '23rd Century'}
    subs = {}
    for b, title, text in json.load(open(f'{SRC}/tables/fillin.json')):
        if b not in subs:
            subs[b] = bk.add(Item(names[b], 'Folder', compile_=False))
        subs[b].add(mdtext(widen(text), title.split(' · ', 1)[1]))
    og = folder.add(Item('Original tables (support ship)', 'Folder', compile_=False,
                         synopsis='Written for this template: distress calls, host tables, transporters, downtime, mail, crew, layovers.'))
    for t, text in split_md(f'{SRC}/tables/orig-generic.md'):
        og.add(mdtext(widen(text), t))
    if campaign:
        oc = folder.add(Item('Campaign tables (Polis Legacy)', 'Folder', compile_=False,
                             synopsis='Crete prompts, the Gilded Hold, Section 31, rotations, sickbay, letters, the mess engine, war triage.'))
        for t, text in split_md(f'{SRC}/tables/orig-campaign.md'):
            oc.add(mdtext(widen(text), t))


def build_rules(folder, campaign):
    for f, t, syn in RULES:
        folder.add(md(f'{SRC}/rules/{f}.md', t, syn, sub=None if campaign else GENERIC_SUB))


# ---------------------------------------------------------------- write
def scrivx(roots, tpl, keywords, title):
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         f'<ScrivenerProject Identifier="{U()}" Version="2.0" Creator="SCRMAC-3.1.4-12105" Device="sta-build" Author="" Modified="{NOW}" ModID="{U()}">',
         '    <Binder>']
    L += [r.xml(2) for r in roots]
    L += ['    </Binder>', '    <Collections>',
          f'        <Collection Type="Binder" ID="{U()}" Color="0.974804 0.974804 0.974804">', '            <Title>Binder</Title>', '        </Collection>',
          f'        <Collection Type="RecentSearch" ID="{U()}" Color="0.922173 0.818612 0.999627">', '            <Title>Search Results</Title>', '        </Collection>',
          '    </Collections>', '    <Keywords>']
    for i, (k, c) in enumerate(keywords):
        L += [f'        <Keyword ID="{i}" Color="{c}">', f'            <Title>{x(k)}</Title>', '        </Keyword>']
    S = SECTION_TYPES
    L += ['    </Keywords>', '    <SectionTypes>', '        <TypeDefinitions>']
    L += [f'            <Type ID="{v}">{k}</Type>' for k, v in S.items()]
    L += ['        </TypeDefinitions>', '        <LevelTypes>',
          '            <Folders>', f'                <Type>{S["Part"]}</Type>', f'                <Type>{S["Chapter"]}</Type>', '            </Folders>',
          '            <Containers>', f'                <Type>{S["Scene"]}</Type>', '            </Containers>',
          '            <Files>', f'                <Type>{S["Chapter"]}</Type>', f'                <Type>{S["Scene"]}</Type>', f'                <Type>{S["Scene"]}</Type>', '            </Files>',
          '        </LevelTypes>', '    </SectionTypes>',
          '    <LabelSettings>', '        <Title>Scene Type</Title>', '        <DefaultLabelID>-1</DefaultLabelID>', '        <Labels>', '            <Label ID="-1">No Label</Label>']
    L += [f'            <Label ID="{i}" Color="{c}">{x(n)}</Label>' for i, (n, c) in enumerate(LABELS)]
    L += ['        </Labels>', '    </LabelSettings>',
          '    <StatusSettings>', '        <Title>Status</Title>', '        <DefaultStatusID>-1</DefaultStatusID>', '        <StatusItems>', '            <Status ID="-1">No Status</Status>']
    L += [f'            <Status ID="{i}">{x(n)}</Status>' for i, n in enumerate(STATUSES)]
    L += ['        </StatusItems>', '    </StatusSettings>', '    <CustomMetaDataSettings>']
    for fid, ft in FIELDS:
        L += [f'        <MetaDataField ID="{fid}" Type="Text" Wraps="No" Align="Left">', f'            <Title>{x(ft)}</Title>', '        </MetaDataField>']
    L += ['    </CustomMetaDataSettings>',
          '    <ProjectTargets Notify="No">',
          f'        <DraftTarget Type="Words" CountIncludedOnly="Yes" CurrentCompileGroupOnly="No" Deadline="{NOW}" IgnoreDeadline="Yes">0</DraftTarget>',
          f'        <SessionTarget Type="Words" CountDraftOnly="Yes" AllowNegatives="Yes" NextResetDate="{NOW}" ResetType="Time" ResetTime="00:00" DeterminedFromDeadline="No" WritingDays="" CanWriteOnDeadlineDate="No">0</SessionTarget>',
          f'        <PreviousSession Words="0" Characters="0" Date="{NOW}"/>', '    </ProjectTargets>',
          f'    <RecentWritingHistory Date="{NOW}">', '        <DraftWordCount>0</DraftWordCount>', '        <DraftCharCount>0</DraftCharCount>', '        <OtherWordCount>0</OtherWordCount>', '        <OtherCharCount>0</OtherCharCount>', '    </RecentWritingHistory>',
          f'    <TemplateFolderUUID>{tpl.id}</TemplateFolderUUID>',
          '    <PrintSettings PaperSize="612.0,792.0" LeftMargin="72.0" RightMargin="72.0" TopMargin="72.0" BottomMargin="72.0" PaperType="na-letter" Orientation="Portrait" HorizontalPagination="Clip" VerticalPagination="Auto" ScaleFactor="1.0" HorizontallyCentered="Yes" VerticallyCentered="Yes" Collates="Yes" PagesAcross="1" PagesDown="1"/>',
          '</ScrivenerProject>', '']
    return '\n'.join(L)


def compile_xml(title):
    L = ['<?xml version="1.0" encoding="UTF-8"?>', '<CompileSettings>', '    <ProjectSettings>',
         '        <Content Scope="Included">', '            <Filter State="Off" Exclude="No" Type="Label">', '                <Label>-1</Label>', '                <Status>-1</Status>', '            </Filter>', '        </Content>',
         '        <Options>', '            <RemoveComments>Yes</RemoveComments>', '            <RemoveAnnotations>Yes</RemoveAnnotations>', '            <ResampleImages DPI="72">No</ResampleImages>', '            <ConvertTablesAndListToMMD>Yes</ConvertTablesAndListToMMD>', '        </Options>',
         '        <MetaData>', f'            <ProjectTitle>{x(title)}</ProjectTitle>', '            <Authors>', '                <Author Role="aut">Arcadia</Author>', '            </Authors>', '            <EbookLanguage>en</EbookLanguage>', '        </MetaData>',
         '    </ProjectSettings>', '    <CurrentFileType>Print</CurrentFileType>',
         '    <FormatSettings>', '        <Format ID="DEFAULT">', '            <SectionLayouts>']
    L += [f'                <Type ID="{SECTION_TYPES[k]}">{v}</Type>' for k, v in LAYOUTS.items()]
    L += ['            </SectionLayouts>', '        </Format>', '    </FormatSettings>', '    <LastUsedFormats/>', '</CompileSettings>', '']
    return '\n'.join(L)


def styles_xml():
    base = open('/home/claude/carrington/scrivener/src/styles.xml', encoding='utf-8').read()
    add = '\n'.join(e for _, e in SP.styles_xml_entries())
    return base.replace('</Styles>', add + '\n</Styles>')


def write_project(name, roots, tpl, keywords, title):
    proj = f'{OUT}/{name}.scriv'
    shutil.rmtree(proj, ignore_errors=True)
    os.makedirs(f'{proj}/Files/Data'); os.makedirs(f'{proj}/Settings')
    open(f'{proj}/Files/version.txt', 'w').write('23')
    open(f'{proj}/Files/styles.xml', 'w', encoding='utf-8').write(styles_xml())
    open(f'{proj}/Settings/compile.xml', 'w', encoding='utf-8').write(compile_xml(title))
    special = {r.id for r in roots if r.type in ('DraftFolder', 'ResearchFolder', 'TrashFolder')}
    n = 0
    for root in roots:
        for it in root.walk():
            if it.id in special or not (it.rtf or it.pdf or it.synopsis):
                continue
            d = f'{proj}/Files/Data/{it.id}'
            os.makedirs(d)
            if it.rtf: open(f'{d}/content.rtf', 'w', encoding='ascii').write(it.rtf)
            if it.pdf: shutil.copy(it.pdf, f'{d}/content.pdf')
            if it.synopsis: open(f'{d}/synopsis.txt', 'w', encoding='utf-8').write(it.synopsis)
            n += 1
    open(f'{proj}/{name}.scrivx', 'w', encoding='utf-8').write(scrivx(roots, tpl, keywords, title))
    return proj, n


def common(campaign):
    draft = Item('Draft', 'DraftFolder')
    start = Item('00 Start Here', 'Folder', compile_=False)
    start.add(md(f'{SRC}/start/01-read-me.md', 'Read me', 'How this project works: binder, play loop, metadata, compiling.'))
    start.add(setup_doc())
    start.add(element_cheat())
    bridge = Item('01 Bridge', 'Folder', compile_=False, synopsis='The dashboard. Update at every Scene Close.')
    bible = Item('02 Campaign Bible', 'Folder', compile_=False)
    pers = Item('03 Personnel', 'Folder', compile_=False)
    ships = Item('04 Ships & Stations', 'Folder', compile_=False)
    ledger = Item('05 Ledger', 'Folder', compile_=False)
    rules = Item('06 Rules Reference', 'Folder', compile_=False, synopsis='Summaries with book and page, errata flags, house rules, solo hints.')
    build_rules(rules, campaign)
    tables = Item('07 Roll Tables', 'Folder', compile_=False, synopsis='Book tables to fill in, plus original tables.')
    build_tables(tables, campaign)
    research = Item('Research', 'ResearchFolder', compile_=False)
    tpl = Item('Template Sheets', 'Folder', compile_=False)
    build_templates(tpl)
    trash = Item('Trash', 'TrashFolder', compile_=False)
    return draft, start, bridge, bible, pers, ships, ledger, rules, tables, research, tpl, trash


def build_blank():
    draft, start, bridge, bible, pers, ships, ledger, rules, tables, research, tpl, trash = common(False)
    play = draft.add(Item('Play Log', 'Folder', synopsis='Missions as played, in STA Log elements. Compile this folder for a play transcript.'))
    play.add(mission_folder('01', '[Title]'))
    ms = draft.add(Item('Manuscript', 'Folder', synopsis='The prose written from play. Compile this folder for the story.'))
    c1 = ms.add(Item('Chapter 1', 'Folder', section=SECTION_TYPES['Chapter']))
    c1.add(Item('Scene', 'Text', rtf=md_rtf('Write the scene here.\n', True), section=SECTION_TYPES['Scene']))
    for f, t in (('01-current-state', 'Current state'), ('02-open-threads', 'Open threads'), ('03-due-list', 'Due list'), ('04-session-log', 'Session log')):
        bridge.add(md(f'{SRC}/bridge/{f}.md', t))
    for f, t in (('01-premise-era', 'Premise and era'), ('02-polities-tracks', 'Polities and tracks ✎'), ('03-timeline', 'Timeline and stardates'),
                 ('04-species-places-factions', 'Species, places, factions'), ('05-house-rules', 'House rules in force')):
        bible.add(md(f'{SRC}/bible/{f}.md', t))
    pers.add(Item('Player Characters', 'Folder', compile_=False))
    pers.add(Item('Senior Staff', 'Folder', compile_=False))
    pers.add(Item('Supporting Characters', 'Folder', compile_=False))
    pers.add(Item('NPCs', 'Folder', compile_=False))
    ships.add(md(f'{SRC}/tpl/sheet-ship.md', '[Your ship]'))
    for f, t in (('01-roll-log', 'Roll log'), ('02-resource-history', 'Resource history'), ('03-advancement', 'Advancement and reputation'), ('04-track-shifts', 'Track shifts')):
        ledger.add(md(f'{SRC}/ledger/{f}.md', t))
    research.add(mdtext('# Research\n\nDrop your PDFs, images and web pages here (File › Import). '
                        'Keep the books themselves out of any copy you share.\n', 'About Research'))
    roots = [draft, start, bridge, bible, pers, ships, ledger, rules, tables, research, tpl, trash]
    return write_project("STA Captain's Log", roots, tpl, GENERIC_KW, "STA Captain's Log")


def build_campaign():
    draft, start, bridge, bible, pers, ships, ledger, rules, tables, research, tpl, trash = common(True)
    C = lambda f: f'{CH}/{f}'  # noqa: E731
    start.add(mdtext(
        "# About this campaign project\n\n"
        "- **Polis Legacy** (Omega-001), Gen 1. Story: **Star Trek: Carrington**, Ch1–57.\n"
        "- **Same skeleton as the blank STA Captain's Log template**, with the campaign nested in.\n"
        "- **Manuscript:** Ch1–57, split into scenes and logs. Synopses are on the corkboard; people are tagged as keywords.\n"
        "- **Play Log:** starts at the next mission (the Ch58 brief).\n"
        "- **Earlier chapters were played before this format existed.** Their rolls are in *05 Ledger*, not in script form.\n"
        "- **Which doc wins when two disagree:** *02 Campaign Bible › Reference index*.\n",
        'About this campaign project'))
    # Draft
    play = draft.add(Item('Play Log', 'Folder', synopsis='Missions as played, from Ch58 on.'))
    m = play.add(mission_folder('06', 'next (Ch58 brief)'))
    m.synopsis = 'Shipboard chapter after the Halkan mission, then the next-mission roll. See 02 Campaign Bible › Next chapters plan.'
    ms = draft.add(Item('Manuscript', 'Folder', synopsis='Star Trek: Carrington, Ch1–57.'))
    syn = json.load(open('/home/claude/carrington/scrivener/src/chapter_synopses.json'))
    syn.update(json.load(open(f'{SRC}/campaign/synopses-56-57.json')))
    stats = dict(chapters=0, docs=0, logs=0, words=0)
    B.build_manuscript(ms, syn, stats)
    # Bridge
    for f, t in (('cur-state', 'Current state'), ('open-threads', 'Open threads'), ('due-list', 'Due list')):
        bridge.add(md(f'{SRC}/campaign/{f}.md', t))
    bridge.add(md(f'{SRC}/bridge/04-session-log.md', 'Session log'))
    # Bible
    bible.add(md(f'{SRC}/campaign/bible-polis-legacy-gen1.md', 'Polis Legacy bible (Gen 1)', 'Frame, postings, canon correlation, tracks, Section 31, contacts.'))
    bible.add(md(C('reference-index.md'), 'Reference index (which doc wins)', 'Precedence, reading order, known conflicts.'))
    bible.add(md(C('writing-rules.md'), 'Writing rules', 'The standing rules for every chapter.'))
    bible.add(md(C('next-chapters-plan.md'), 'Next chapters plan (Ch58 brief)'))
    bible.add(md(C('roadmap-2254-2266.md'), 'Roadmap 2254–2266'))
    bible.add(md(C('retcons.md'), 'Retcon log'))
    bible.add(md(C('craft-notes.md'), 'Craft notes'))
    bible.add(md(C('re-edit-carry-forward.md'), 'Re-edit carry-forward log'))
    aud = bible.add(Item('Audits (Nov 18–19)', 'Folder', compile_=False))
    for f, t in (('kirk-spock-characterization-audit.md', 'Kirk and Spock audit'), ('bones-characterization-audit.md', 'Bones audit'),
                 ('alan-characterization-audit.md', 'Alan audit'), ('relationship-pacing-audit.md', 'Relationship pacing audit'),
                 ('repetition-audit.md', 'Repetition audit'), ('re-edit-plan.md', 'Re-edit plan')):
        aud.add(md(C(f), t))
    for f, t in (('02-polities-tracks', 'Polities and tracks ✎ (worksheet)'), ('03-timeline', 'Timeline and stardates'),
                 ('04-species-places-factions', 'Species, places, factions'), ('05-house-rules', 'House rules in force')):
        bible.add(md(f'{SRC}/bible/{f}.md', t))
    # Personnel
    alan = pers.add(Item('Alan Rada', 'Folder', compile_=False))
    alan.add(md(C('alan-abilities.md'), "Alan's abilities model"))
    alan.add(md(C('alan-characterization-audit.md'), 'Alan characterization audit'))
    for sub, pat in (("Captain's Log sheets", 'Alan_Rada_CaptainsLog_*.pdf'), ('STA 2e sheets', 'Alan_Rada_STA2e_*.pdf')):
        f = alan.add(Item(sub, 'Folder', compile_=False))
        for p in sorted(glob.glob(f'/home/claude/carrington/scrivener/assets/sheets/{pat}')):
            t = os.path.basename(p)[:-4].replace('Alan_Rada_', '').replace('CaptainsLog_', '').replace('STA2e_', '').replace('_', ' ')
            f.add(Item(t, 'PDF', pdf=p, compile_=False))
    leads = pers.add(Item('Kirk, Spock, McCoy', 'Folder', compile_=False))
    for f, t in (('kirk-case-study.md', 'Kirk case study'), ('spock-case-study.md', 'Spock case study'), ('mccoy-case-study.md', 'McCoy case study'),
                 ('canon-scene-studies.md', 'Canon scene studies'), ('body-language-guide.md', 'Body-language guide'),
                 ('character-profiles-kirk-spock-mccoy.md', 'Profiles (id / ego / superego)'), ('dialogue-bank-kirk-spock-mccoy.md', 'Dialogue bank'),
                 ('bones-casebook.md', "Bones's casebook")):
        leads.add(md(C(f), t))
    crew = pers.add(Item('Crew of the Crete', 'Folder', compile_=False))
    crew.add(md(C('crete-crew-case-studies.md'), 'Crew case studies'))
    crew.add(md(C('supporting-cast-audit-and-crew-cards.md'), 'Supporting cast audit and crew cards'))
    crew.add(md(C('starfleet-speech-registers.md'), 'Starfleet speech registers'))
    vul = pers.add(Item('Vulcans', 'Folder', compile_=False))
    for name, text in B.split_profiles(C('vulcan-character-profiles.md')):
        vul.add(mdtext(text, name))
    pers.add(Item('NPCs', 'Folder', compile_=False, synopsis='New NPCs from the NPC sheet template.'))
    # Ships
    ships.add(md(C('crete-manifest.md'), 'USS Crete: ship and crew manifest'))
    ships.add(Item('USS Crete: STA 2e ship sheet', 'PDF', pdf='/home/claude/carrington/scrivener/assets/USS_Crete_STA2e_2254.pdf', compile_=False))
    # Ledger
    ledger.add(md(C('threads-and-contacts.md'), 'Threads and contacts (Ch1–54)', 'Every roll, thread and contact through Ch54.'))
    ledger.add(md(C('ledger-ch55-onward.md'), 'Ledger: Ch55 onward', 'Rolls and results from Ch55, plus the Nov 19 rulings.'))
    for f, t in (('01-roll-log', 'Roll log (from Ch58)'), ('02-resource-history', 'Resource history'), ('03-advancement', 'Advancement and reputation'), ('04-track-shifts', 'Track shifts')):
        ledger.add(md(f'{SRC}/ledger/{f}.md', t))
    # Research
    sci = research.add(Item('Species and Science', 'Folder', compile_=False))
    for f, t in (('vulcanoid-species-bible.md', 'Vulcanoid species bible'), ('reference-core-dynamo-propulsion.md', 'Core-dynamo propulsion'),
                 ('xenology-ledger-2026-11-19.md', 'Xenology ledger (Nov 19)'), ('reference-research-handoff-nov14.md', 'Research handoff (Nov 14)')):
        sci.add(md(C(f), t))
    lang = research.add(Item('Vulcan Language', 'Folder', compile_=False))
    lang.add(md('/home/claude/carrington/scrivener/src/vulcan-grammar.md', 'Grammar quick reference'))
    lang.add(md(B.DICT_VE, 'Dictionary: Vulcan to English'))
    lang.add(md('/home/claude/carrington/scrivener/src/dictionary-english-vulcan.md', 'Dictionary: English to Vulcan'))
    raw = research.add(Item('Raw Sources', 'Folder', compile_=False))
    for f, t in (('raw-gemini-vulcanoid-biology.txt', 'Gemini: Vulcanoid biology'), ('raw-gemini-core-dynamo-propulsion.txt', 'Gemini: core-dynamo propulsion'),
                 ('raw-ks-biology-prompt-transcript.txt', 'K/S biology and prompt transcript'), ('raw-holistic-physiology-andrology.txt', 'Holistic physiology and andrology')):
        raw.add(Item(t, 'Text', rtf=B.txt_rtf(open(C(f), encoding='utf-8').read()), compile_=False))
    kws = [(k, B.G[g]) for k, g, _ in B.CAST] + GENERIC_KW
    roots = [draft, start, bridge, bible, pers, ships, ledger, rules, tables, research, tpl, trash]
    out = write_project('Polis Legacy - Carrington (STA)', roots, tpl, kws, 'Star Trek: Carrington')
    return out, stats


def zipdir(proj, extra, zpath):
    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED) as z:
        base = os.path.dirname(proj)
        for root, _, files in os.walk(proj):
            for f in files:
                p = os.path.join(root, f)
                z.write(p, os.path.relpath(p, base))
        for p, arc in extra:
            z.write(p, arc)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    p1, n1 = build_blank()
    (p2, n2), stats = build_campaign()
    print('blank:', p1, n1, 'docs')
    print('campaign:', p2, n2, 'docs', stats)
