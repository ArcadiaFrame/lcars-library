"""STA Log script format: one spec drives the setup guide, the styles.xml entries and the template RTF."""
# name, shortcut, left_in, right_in, align, bold, italic, caps, size_pt, color, space_before_pt, prefix, tab_to, return_to, what_for
GRAY, TEAL, BLUE, ORANGE, PURPLE, INK = (105, 105, 105), (0, 112, 122), (30, 80, 170), (190, 100, 0), (120, 60, 150), (60, 60, 60)
ELEMENTS = [
    ('Scene Heading', 'S', 0.0, 0.0, 'L', 1, 0, 1, 12, None, 24, '', 'Action', 'Action',
     'Opens a scene: STARDATE · SHIP DAY · PLACE — LOCATION · POV.'),
    ('Action', 'A', 0.0, 0.0, 'L', 0, 0, 0, 12, None, 12, '', 'Character', 'Action',
     'What happens. The default element.'),
    ('Character', 'C', 2.2, 0.0, 'L', 0, 0, 1, 12, None, 12, '', 'Parenthetical', 'Dialogue',
     'Who speaks.'),
    ('Parenthetical', 'P', 1.6, 2.0, 'L', 0, 1, 0, 12, None, 0, '', 'Dialogue', 'Dialogue',
     'How it is said, or a beat inside a speech.'),
    ('Dialogue', 'D', 1.0, 1.5, 'L', 0, 0, 0, 12, None, 0, '', 'Character', 'Action',
     'What is said.'),
    ('Oracle', 'O', 0.5, 0.5, 'L', 0, 0, 0, 11, TEAL, 12, 'ORACLE › ', 'Outcome', 'Outcome',
     'A yes/no question to the Probability Matrix: question, odds, Yes range.'),
    ('Roll', 'R', 0.5, 0.5, 'L', 1, 0, 0, 11, BLUE, 12, 'ROLL › ', 'Outcome', 'Outcome',
     'A task or table, set before rolling: who, attribute + department (target), focus, Difficulty, dice.'),
    ('Outcome', 'U', 1.0, 0.5, 'L', 0, 0, 0, 11, INK, 0, '→ ', 'Tracks', 'Action',
     'The dice and what they mean: results, successes, complications, Momentum.'),
    ('Tracks', 'K', 0.5, 0.5, 'L', 1, 0, 1, 10, ORANGE, 6, 'TRACKS › ', 'Action', 'Action',
     'Resource changes: Momentum, Threat, Determination, Stress, Power, interest.'),
    ('GM Note', 'N', 0.5, 0.5, 'L', 0, 1, 0, 11, GRAY, 6, '[GM] ', 'Action', 'Action',
     'Your out-of-fiction note. Stripped from the manuscript by hand or kept as an inline annotation.'),
    ('Book Ref', 'B', 0.5, 0.5, 'L', 0, 0, 0, 10, GRAY, 0, 'REF › ', 'Action', 'Action',
     'Where the rule lives: book, printed page [PDF page], errata flag.'),
    ('Log Entry', 'L', 1.0, 1.0, 'L', 0, 1, 0, 12, None, 12, '', 'Action', 'Log Entry',
     "A captain's, personal or ensign's log, in the fiction."),
    ('Scene Close', 'E', 0.5, 0.5, 'L', 1, 0, 0, 11, PURPLE, 18, 'CLOSE › ', 'Transition', 'Transition',
     "End of scene: Mission Tracker delta, universe's turn, Momentum ebb."),
    ('Transition', 'T', 0.0, 0.0, 'R', 0, 0, 1, 12, None, 12, '', 'Scene Heading', 'Scene Heading',
     'CUT TO:, END OF ACT ONE, and the like.'),
]
FONT = 'Courier New'
BY = {e[0]: e for e in ELEMENTS}


def md_table():
    rows = ['| Element | Key | Left / right indent | Font | Look | Space before | Tab → | Return → | Prefix |',
            '|---|---|---|---|---|---|---|---|---|']
    for n, k, li, ri, al, b, i, c, sz, col, sb, pre, tab, ret, _ in ELEMENTS:
        look = ', '.join(x for x, on in (('bold', b), ('italic', i), ('ALL CAPS', c), ('right-aligned', al == 'R')) if on) or 'plain'
        if col: look += f', color {col[0]}/{col[1]}/{col[2]}'
        rows.append(f'| {n} | {k} | {li:.1f}" / {ri:.1f}" | {FONT} {sz} pt | {look} | {sb} pt | {tab} | {ret} | {pre.strip() or "—"} |')
    return '\n'.join(rows)


def uses_list():
    return '\n'.join(f'- **{n}** ({k}): {w}' for n, k, *_, w in ELEMENTS)


# ---------------------------------------------------------------- RTF
def _esc(s):
    o = ''
    for ch in s:
        c = ord(ch)
        if ch in '\\{}': o += '\\' + ch
        elif ch == '\t': o += '\\tab '
        elif c < 128: o += ch
        else:
            for u in ch.encode('utf-16-le').hex(' ', 2).split():
                v = int(u[2:4] + u[0:2], 16)
                o += f'\\u{v - 65536 if v > 32767 else v}?'
    return o


COLORS = [None, GRAY, TEAL, BLUE, ORANGE, PURPLE, INK]


def _para(name, text):
    n, k, li, ri, al, b, i, c, sz, col, sb, *_ = BY[name]
    cf = COLORS.index(col) + 1 if col else 0
    q = '\\qr' if al == 'R' else '\\ql'
    fmt = f'\\f1\\fs{sz * 2}' + ('\\b' if b else '') + ('\\i' if i else '') + ('\\caps' if c else '') + f'\\cf{cf}'
    return f'{{\\pard {q}\\li{int(li * 1440)}\\ri{int(ri * 1440)}\\sb{sb * 20}\\sa0 {fmt} {_esc(text)}\\par}}'


def script_rtf(lines):
    """lines: list of (element, text). Plain prose lines can use ('Body', text)."""
    ct = '{\\colortbl;\\red0\\green0\\blue0;' + ''.join(f'\\red{r}\\green{g}\\blue{b};' for r, g, b in COLORS[1:]) + '}'
    out = ['{\\rtf1\\ansi\\ansicpg1252\\uc1\\deff0{\\fonttbl{\\f0\\froman\\fcharset0 Times New Roman;}{\\f1\\fmodern\\fcharset0 Courier New;}}', ct]
    for el, t in lines:
        if el == 'Body':
            out.append(f'{{\\pard \\ql \\f0\\fs24\\cf0 \\sb120 {_esc(t)}\\par}}')
        else:
            out.append(_para(el, t))
    out.append('}')
    return '\n'.join(out) + '\n'


def styles_xml_entries():
    import uuid
    out = []
    for n, k, li, ri, al, b, i, c, sz, col, sb, pre, tab, ret, _ in ELEMENTS:
        r, g, bb = col or (0, 0, 0)
        q = '\\qr' if al == 'R' else ''
        fmt = ('\\b' if b else '') + ('\\i' if i else '') + ('\\caps' if c else '')
        out.append((n, f'''    <Style Name="{n}" ID="{str(uuid.uuid4()).upper()}" Type="Para+Char" FontChange="Face+Size">
        <Format><![CDATA[{{\\rtf1\\ansi\\ansicpg1252\\cocoartf2870
\\cocoatextscaling0\\cocoaplatform0{{\\fonttbl\\f0\\fmodern\\fcharset0 CourierNewPSMT;}}
{{\\colortbl;\\red255\\green255\\blue255;\\red{r}\\green{g}\\blue{bb};}}
{{\\*\\expandedcolortbl;;;}}
\\pard\\li{int(li * 1440)}\\ri{int(ri * 1440)}\\sb{sb * 20}\\pardirnatural{q}\\partightenfactor0

\\f0{fmt}\\fs{sz * 2} \\cf2 Attributes}}]]></Format>
    </Style>'''))
    return out
