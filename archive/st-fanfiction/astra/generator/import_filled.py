"""Fill tables.json with results the owner copied into the fill-in sheets (from her own books).

Usage:
  python3 import_filled.py tables.json sheet1.md [sheet2.md ...]    # or a folder of .md/.txt files

Accepts the fill-in sheet format from the Scrivener template (export the 07 Roll Tables folder as Markdown,
or copy-paste the sheets into .md files):

  ## Mission Type
  **d20** · CL p.257 [PDF 263]
  | d20 | Result |
  |---|---|
  | 1 | ...your text... |

Books: CL, Core, Tech, Expl, 23rd, SE (Shackleton Expanse), UP (Utopia Planitia). Use **ref** instead of a die for
reference tables. Extra columns are kept, joined with ' | '. Matches each table by book, page and title, and only writes rows whose range matches. It reports anything it
couldn't match. The filled tables.json is for personal use; don't share it.
"""
import json, os, re, sys
ABBR = {'CL': 'CL', 'Core': 'Core', 'Tech': 'Tech', 'Expl': 'Expl', '23rd': 'C23', 'SE': 'SE', 'UP': 'UP'}

def sheets(paths):
    for p in paths:
        if os.path.isdir(p):
            for root, _, files in os.walk(p):
                for f in files:
                    if f.endswith(('.md', '.txt')): yield os.path.join(root, f)
        else: yield p

def parse(text):
    for block in re.split(r'(?m)^##\s+', text)[1:]:
        title, _, body = block.partition('\n')
        m = re.search(r'\*\*(\d*d\d+|ref)\*\*\s*·\s*(CL|Core|Tech|Expl|23rd|SE|UP)\s+p\.(\d+)', body)
        if not m: continue
        rows = {}
        for line in body.splitlines():
            r = re.match(r'^\|\s*(\d+)(?:\s*[–-]\s*(\d+))?\s*\|(.*)\|\s*$', line)
            if not r: continue
            cells = [c.strip() for c in r.group(3).split('|')]
            if any(cells):  # several columns are kept, joined with ' | ' (e.g. the UP Hazard Table)
                rows[(int(r.group(1)), int(r.group(2) or r.group(1)))] = cells
        yield title.strip(), ABBR[m.group(2)], int(m.group(3)), rows

def main():
    if len(sys.argv) < 3: print(__doc__); sys.exit(1)
    path = sys.argv[1]; data = json.load(open(path, encoding='utf-8')); T = data['tables']
    filled = unmatched = 0
    for f in sheets(sys.argv[2:]):
        for title, book, page, rows in parse(open(f, encoding='utf-8').read()):
            t = next((t for t in T.values() if t['kind'] == 'book' and t['source']['book'] == book
                      and t['source']['page'] == page and t['title'].lower() == title.lower()), None)
            if not t: print(f'  no match: {book} p.{page} "{title}"'); unmatched += 1; continue
            def text(row, cells):
                if row.get('label') and cells and cells[0].lower() == row['label'].lower(): cells = cells[1:]  # label column is not result text
                cells = [c for c in cells]
                return ' | '.join(cells) if any(cells) else None
            for row in t['rows']:
                cells = rows.get((row['min'], row['max']))
                v = text(row, cells) if cells else None
                if v: row['result'] = v; filled += 1
            extra = set(rows) - {(r['min'], r['max']) for r in t['rows']}
            if extra:  # owner corrected the ranges from the book: trust the sheet
                t['rows'] = [dict(min=a, max=b, result=' | '.join(c)) for (a, b), c in sorted(rows.items())]
                t['ranges_checked'] = True
                print(f'  ranges replaced from sheet: {t["id"]}')
    json.dump(data, open(path, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    done = sum(1 for t in T.values() if t['kind'] == 'book' and all(r['result'] for r in t['rows']))
    print(f'{filled} rows filled; {unmatched} sheets unmatched; {done} book tables now complete')

if __name__ == '__main__': main()
