"""Build a Scrivener 3 import package for Star Trek: Carrington.

Manuscript: Part folders > chapter folders > one RTF per scene, logs as their own documents.
Research: notes and references converted to RTF, PDFs copied as they are.
Usage: python3 build.py   (paths are fixed below)
"""
import glob, os, re, shutil, subprocess, sys, unicodedata

CH = '/home/claude/carrington'
W = '/home/claude/carrington/scrivener'
SRC = f'{W}/src'
OUT = f'{W}/out/Carrington for Scrivener'
SEP = ' - '  # separator between the sort number and the title (ASCII for Windows unzip)

PARTS = [  # (first chapter, last chapter, folder title)
    (1, 13, '1 - Part One - Year One (Terms 1–2)'),
    (14, 25, '2 - Part Two - Year Two (Terms 3–4)'),
    (26, 41, '3 - Part Three - Year Three (Terms 5–6 and furlough)'),
    (42, 50, '4 - Part Four - Year Four (Terms 7–8)'),
    (51, 999, '5 - Part Five - USS Crete'),
]
LOG_RE = re.compile(r"^\*[A-Z][A-Za-z' ,.]*? log, ")
BAD = '<>:"/\\|?*'


def safe(name):
    for a, b in (('—', '-'), ('–', '-'), ('·', '-'), ('…', ''), ('’', "'"), ('‘', "'"), ('“', ''), ('”', '')):
        name = name.replace(a, b)
    name = unicodedata.normalize('NFKD', name).encode('ascii', 'ignore').decode()
    name = ''.join('-' if c in BAD else c for c in name)
    return re.sub(r'\s+', ' ', name).strip().rstrip('.')


sys.path.insert(0, W)
from build_scriv import md_rtf, txt_rtf


def md_to_rtf(md_text, dest, manuscript=False):
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, 'w', encoding='ascii').write(md_rtf(md_text, manuscript))


def first_words(text, n=6):
    for line in text.splitlines():
        line = re.sub(r'[*_#>`]', '', line).strip()
        if line:
            words = line.split()
            title = ' '.join(words[:n]).rstrip(',;:—–-')
            return title
    return 'Untitled'


def split_chapter(path):
    lines = open(path, encoding='utf-8').read().splitlines()
    m = re.match(r'## Chapter (\d+): (.+)', lines[1])
    num, title = int(m.group(1)), m.group(2).strip()
    body = [l for l in lines[2:] if not re.match(r'\*\*End of Chapter \d+\.?\*\*', l.strip())]
    sections, cur = [], []
    for l in body:
        if l.strip() == '---':
            sections.append(cur); cur = []
        elif LOG_RE.match(l) and any(x.strip() for x in cur):
            sections.append(cur); cur = [l]  # a log that starts without a break of its own
        else:
            cur.append(l)
    sections.append(cur)
    out = []
    for s in sections:
        text = '\n'.join(s).strip()
        if text:
            first = next(l for l in text.splitlines() if l.strip())
            out.append(('log' if LOG_RE.match(first) else 'scene', text))
    return num, title, out


def build_manuscript():
    counts = []
    for path in sorted(glob.glob(f'{CH}/ch[0-9][0-9]-*.md')):
        num, title, secs = split_chapter(path)
        part = next(p for a, b, p in PARTS if a <= num <= b)
        cdir = f'{OUT}/Manuscript/{safe(part)}/{num:02d}{SEP}{safe(title)}'
        for i, (kind, text) in enumerate(secs, 1):
            if kind == 'log':
                who = re.match(r"^\*([^,]+),", text).group(1)
                name = who if who.lower().startswith(("cadet", "ensign")) else who
                label = safe(name)
            else:
                label = safe(first_words(text))
            md_to_rtf(text + '\n', f'{cdir}/{num:02d}.{i:02d}{SEP}{label}.rtf', manuscript=True)
        counts.append((num, title, len(secs), sum(k == 'log' for k, _ in secs),
                       sum(len(t.split()) for _, t in secs)))
    return counts


RESEARCH = {
    '01 - Story Bible': [
        (f'{SRC}/writing-rules.md', 'Writing rules'),
        (f'{SRC}/next-chapter.md', 'Next chapters, plan and open questions'),
        (f'{CH}/retcons.md', 'Retcon log'),
        (f'{CH}/craft-notes.md', 'Craft notes'),
        (f'{CH}/threads-and-contacts.md', 'Threads and contacts ledger'),
        (f'{CH}/roadmap-2254-2260.md', 'Roadmap, graduation to 2266'),
    ],
    '02 - Characters': [
        (f'{CH}/vulcan-character-profiles.md', 'Vulcan and hybrid character profiles'),
        (f'{CH}/alan-abilities.md', 'Alan Rada abilities model'),
    ],
    '03 - Ships': [
        (f'{CH}/crete-manifest.md', 'USS Crete ship and crew manifest'),
    ],
    '04 - Species and Science': [
        (f'{CH}/vulcanoid-species-bible.md', 'Vulcanoid species bible'),
        (f'{CH}/reference-core-dynamo-propulsion.md', 'Core-dynamo field propulsion'),
        (f'{CH}/reference-research-handoff-nov14.md', 'Research handoff (Nov 14)'),
    ],
    '05 - Vulcan Language': [
        (f'{SRC}/vulcan-grammar.md', 'Grammar quick reference'),
        ('/mnt/user-data/project-docs/287844f6-7b39-58f7-9861-36562a9e26a6/project-doc-936b0f8f-8dfb-423a-85a9-9af41ca7c22c.txt', 'Dictionary, Vulcan–English'),
        (f'{SRC}/dictionary-english-vulcan.md', 'Dictionary, English–Vulcan'),
    ],
}
RAW = [
    (f'{CH}/raw-gemini-vulcanoid-biology.txt', 'Gemini, Vulcanoid biology'),
    (f'{CH}/raw-gemini-core-dynamo-propulsion.txt', 'Gemini, core-dynamo propulsion'),
    (f'{CH}/raw-ks-biology-prompt-transcript.txt', 'K-S biology and prompt transcript'),
    (f'{CH}/raw-holistic-physiology-andrology.txt', 'Holistic physiology and andrology (Nov 14)'),
]


def build_research():
    for folder, items in RESEARCH.items():
        for i, (src, title) in enumerate(items, 1):
            md_to_rtf(open(src, encoding='utf-8').read(),
                      f'{OUT}/Research/{folder}/{i:02d}{SEP}{safe(title)}.rtf')
    # Game sheets: Alan's sheets by term, then the ship
    gs = f'{OUT}/Research/06 - Game Sheets'
    for sub, pat in (('Alan - Captain\'s Log', 'Alan_Rada_CaptainsLog_*.pdf'), ('Alan - STA 2e', 'Alan_Rada_STA2e_*.pdf')):
        d = f'{gs}/{safe(sub)}'; os.makedirs(d, exist_ok=True)
        for f in sorted(glob.glob(f'{W}/assets/sheets/{pat}')):
            shutil.copy(f, d)
    os.makedirs(f'{gs}/Ships', exist_ok=True)
    shutil.copy(f'{W}/assets/USS_Crete_STA2e_2254.pdf', f'{gs}/Ships/')
    raw = f'{OUT}/Research/07 - Raw Sources'
    os.makedirs(raw, exist_ok=True)
    for i, (src, title) in enumerate(RAW, 1):
        shutil.copy(src, f'{raw}/{i:02d}{SEP}{safe(title)}.txt')


if __name__ == '__main__':
    shutil.rmtree(OUT, ignore_errors=True)
    counts = build_manuscript()
    build_research()
    with open(f'{W}/out/manifest.tsv', 'w') as fh:
        for row in counts:
            fh.write('\t'.join(map(str, row)) + '\n')
    print(len(counts), 'chapters;', sum(c[2] for c in counts), 'documents;',
          sum(c[3] for c in counts), 'logs;', sum(c[4] for c in counts), 'words')
