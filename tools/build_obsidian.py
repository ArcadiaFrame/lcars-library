#!/usr/bin/env python3
"""Write the library as read-only Obsidian notes: one markdown note per record.

    python tools/build_obsidian.py                        # -> build/obsidian/ (git-ignored)
    python tools/build_obsidian.py --out "<vault>/LCARS Library"

Files stay the source of truth (spec §8): the notes are regenerated, never edited. Every record id
in the data becomes a [[link]], so Obsidian's backlinks and graph show the library's connections.
Notes carry no `type` or `status` property (they use lcars_type / lcars_status) so they don't
appear in a host vault's own tables.

Safety: the output folder must be empty, missing, or made by this script (it keeps a manifest,
.lcars-library-generated.json). Only files listed in that manifest are ever replaced or removed.
"""
import _utf8  # noqa: F401  (UTF-8 console on Windows)
import argparse, json, re, sys
from collections import defaultdict
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
RECORDS = ROOT / "data/records"
MANIFEST = ".lcars-library-generated.json"
ID_RE = re.compile(r"^[a-z][a-z-]*\.[a-z0-9][a-z0-9-]*(#[a-z0-9][a-z0-9-]*)?$")

FOLDERS = {"person": "People", "species": "Species", "organization": "Organizations", "ship": "Ships",
           "ship-class": "Ship classes", "star-system": "Star systems", "event": "Events",
           "mission-brief": "Mission briefs", "theory": "Theories", "publication": "Publications",
           "award": "Awards", "ruling": "Rulings", "source": "Sources"}
CSS = {"person": "lc-character", "species": "lc-place", "organization": "lc-outlet", "ship": "lc-ship",
       "ship-class": "lc-ship", "star-system": "lc-place", "event": "lc-event", "mission-brief": "lc-media",
       "theory": "lc-chapter", "publication": "lc-media", "award": "lc-event", "ruling": "lc-thread",
       "source": "lc-inbox"}
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def load():
    recs = {}
    for f in sorted(RECORDS.rglob("*.yaml")):
        r = yaml.safe_load(f.read_text(encoding="utf-8"))
        r["_file"] = f
        recs[r["id"]] = r
    return recs


class Renderer:
    def __init__(self, recs):
        self.recs = recs

    # ---- small pieces -------------------------------------------------------------------------
    def link(self, ref):
        rid, _, frag = ref.partition("#")
        r = self.recs.get(rid)
        if not r:
            return f"`{ref}`"
        label = re.sub(r"[\[\]|]", "", r["title"]) + (f" ({frag})" if frag else "")
        return f"[[{rid}{'#^' + frag if frag else ''}|{label}]]"

    def date(self, d):
        if not isinstance(d, dict) or "year" not in d:
            return None
        s = str(d["year"])
        if d.get("month"):
            s = f"{MONTHS[d['month'] - 1]} {s}"
        if d.get("day"):
            s = f"{d['day']} {s}"
        if d.get("stardate"):
            s += f" (stardate {d['stardate']})"
        if d.get("approximate"):
            s = "c. " + s
        if d.get("note"):
            s += f" ({d['note']})"
        return s

    def date_range(self, d):
        if not isinstance(d, dict) or not (set(d) & {"from", "to"}) or set(d) - {"from", "to", "note"}:
            return None
        a, b = self.date(d.get("from")), self.date(d.get("to"))
        if a is None and b is None:
            return None
        s = a if a == b else f"{a or '?'} to {b or 'present'}"
        return s + (f" ({d['note']})" if d.get("note") else "")

    def source(self, s):
        if isinstance(s, str):
            return self.link(s)
        out = self.link(s["source"])
        for k in ("section", "page", "pages"):
            if s.get(k):
                out += f" §{s[k]}" if k == "section" else f" p.{s[k]}"
        return out

    def tagline(self, tags):
        """Inline summary of partial tags on a fact, relation or item."""
        if not tags:
            return ""
        bits = []
        if tags.get("status"):
            bits.append(f"**{tags['status']}**")
        if tags.get("continuity"):
            bits.append(", ".join(tags["continuity"]))
        dr = self.date_range(tags.get("date_range") or {})
        if dr:
            bits.append(dr)
        vis = (tags.get("visibility") or {}).get("level")
        if vis and vis != "players":
            bits.append(f"{vis.upper()} only")
        if tags.get("ruling"):
            bits.append("ruling " + self.link(tags["ruling"]))
        if tags.get("sources"):
            bits.append("sources: " + "; ".join(self.source(s) for s in tags["sources"]))
        return " *(" + " · ".join(bits) + ")*" if bits else ""

    def scalar(self, v):
        if isinstance(v, str):
            if ID_RE.match(v) and v.partition("#")[0] in self.recs:
                return self.link(v)
            return v.replace("\n", " ")
        if isinstance(v, bool):
            return "yes" if v else "no"
        return str(v)

    @staticmethod
    def label(k):
        return k.replace("_", " ").replace("-", " ").capitalize()

    # ---- generic nested data ------------------------------------------------------------------
    def value(self, v, depth):
        """Return (inline text or None, list of child lines)."""
        if isinstance(v, dict):
            for fn in (self.date_range, self.date):
                s = fn(v)
                if s:
                    return s, []
            if set(v) <= {"source", "section", "page", "pages"} and "source" in v:
                return self.source(v), []
            if set(v) == {"ref", "note"} or set(v) == {"ref"}:
                return self.link(v["ref"]) + (f": {v['note']}" if v.get("note") else ""), []
            return None, self.mapping(v, depth + 1)
        if isinstance(v, list):
            if all(not isinstance(x, (dict, list)) for x in v):
                if any(isinstance(x, str) and len(x) > 60 for x in v):     # sentences: one bullet each
                    return None, ["  " * (depth + 1) + f"- {self.scalar(x)}" for x in v]
                return ", ".join(self.scalar(x) for x in v), []
            lines = []
            for x in v:
                if isinstance(x, dict):
                    lines += self.item(x, depth + 1)
                else:
                    text, kids = self.value(x, depth + 1)
                    lines.append("  " * (depth + 1) + f"- {text}")
                    lines += kids
            return None, lines
        return self.scalar(v), []

    def item(self, d, depth):
        """A dict inside a list: lead with its most name-like field."""
        d = dict(d)
        tags = d.pop("tags", None)
        lead_key = next((k for k in ("name", "who", "rank", "post", "title", "claim", "kind", "source") if k in d), None)
        pad = "  " * depth
        if lead_key:
            lead, _ = self.value(d.pop(lead_key), depth)
            lines = [f"{pad}- **{lead}**{self.tagline(tags)}"]
        else:
            lines = [f"{pad}- {self.tagline(tags).strip() or '(item)'}"]
        lines += self.mapping(d, depth + 1)
        return lines

    def mapping(self, d, depth):
        lines, pad = [], "  " * depth
        for k, v in d.items():
            if k == "tags":
                t = self.tagline(v)
                if t:
                    lines.append(f"{pad}- *Tags:*{t}")
                continue
            if v is None or v == {} or v == [] or v == "":
                continue
            text, kids = self.value(v, depth)
            lines.append(f"{pad}- **{self.label(k)}:** {text}" if text is not None else f"{pad}- **{self.label(k)}:**")
            lines += kids
        return lines

    # ---- STA block as tables --------------------------------------------------------------------
    def sta(self, sta):
        if isinstance(sta, list):
            out = []
            for x in sta:
                out += self.sta(x)
            return out
        sta = dict(sta)
        out = []
        for key in ("attributes", "disciplines", "systems", "departments"):
            block = sta.pop(key, None)
            if isinstance(block, dict):
                out += [f"| {self.label(key)} | " + " | ".join(self.label(k) for k in block) + " |",
                        "|---|" + "---|" * len(block),
                        "| | " + " | ".join(str(v) for v in block.values()) + " |", ""]
        if sta:
            out += self.mapping(sta, 0)
        return out

    # ---- article (markdown body next to the record) ----------------------------------------------
    def article(self, r):
        f = r["_file"]
        path = f.parent / r["article"] if r.get("article") else f.with_suffix(".md")
        if not path.exists():
            return []
        text = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.S).strip()
        text = re.sub(r"^# .*\n?", "", text, count=1)
        text = re.sub(r"^(#{1,5}) ", r"#\1 ", text, flags=re.M)

        def fact(m):
            body = "\n".join("> " + ln for ln in m.group(2).strip().splitlines())
            return f"> [!quote] Fact {self.link(m.group(1))}\n{body}"
        text = re.sub(r"^::: fact (\S+)\n(.*?)\n:::", fact, text, flags=re.S | re.M)
        return ["## Article", "", text, ""]

    # ---- one note ---------------------------------------------------------------------------------
    def note(self, r):
        t, tags = r["tags"], r["tags"]
        vis = t["visibility"]["level"]
        fm = {"lcars_id": r["id"], "lcars_type": r["type"], "lcars_status": t["status"],
              "continuity": t["continuity"], "visibility": vis,
              "aliases": [r["title"], *r.get("aliases", [])],
              "tags": [f"lcars/{r['type']}", f"status/{t['status']}"] + (["lcars/gm-only"] if vis == "gm" else []),
              "cssclasses": ["lc-library", CSS.get(r["type"], "lc-inbox")]}
        if r.get("placeholder"):
            fm["placeholder"] = True
        lines = ["---"] + [f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in fm.items()] + ["---", "",
                 f"# {r['title']}", ""]
        if vis == "gm":
            note = (t["visibility"].get("reveal_note") or "Plans for unwritten chapters or GM material.")
            lines += [f"> [!warning] GM only", f"> {note}", ""]
        if r.get("placeholder"):
            lines += ["> [!caution] Placeholder", "> Sample or guessed content: check before relying on it.", ""]
        if r.get("summary"):
            lines += [r["summary"].replace("\n", " "), ""]
        when = self.date_range(t.get("date_range") or {})
        meta = [f"**Status:** {t['status']}", f"**Continuity:** {', '.join(t['continuity'])}"]
        if when:
            meta.append(f"**When:** {when}")
        if t.get("ruling"):
            meta.append(f"**Ruling:** {self.link(t['ruling'])}")
        lines += [" · ".join(meta), ""]

        data = dict(r.get("data") or {})
        sta = data.pop("sta", None)
        if data:
            lines += ["## Details", ""] + self.mapping(data, 0) + [""]
        if sta:
            lines += ["## Star Trek Adventures", ""] + self.sta(sta) + [""]
        if r.get("facts"):
            lines += ["## Facts", ""]
            for fct in r["facts"]:
                sup = f" Supersedes {self.link(fct['supersedes'])}." if fct.get("supersedes") else ""
                lines.append(f"- {fct['claim']}{sup}{self.tagline(fct.get('tags'))} ^{fct['id']}")
            lines.append("")
        if r.get("relations"):
            lines += ["## Connections", ""]
            for rel in r["relations"]:
                extra = "".join(f", {rel[k]}" for k in ("role", "note") if rel.get(k))
                lines.append(f"- {self.label(rel['type'])}: {self.link(rel['target'])}{extra}{self.tagline(rel.get('tags'))}")
            lines.append("")
        lines += self.article(r)
        lines += ["## Sources", ""] + [f"- {self.source(s)}" for s in t["sources"]] + [""]
        if r.get("notes"):
            lines += ["> [!note]- Editorial notes", "> " + r["notes"].replace("\n", "\n> "), ""]
        rel_file = r["_file"].relative_to(ROOT).as_posix()
        lines += ["---", f"*Generated from `lcars-library/{rel_file}`. Edit the record there, not this note.*", ""]
        return "\n".join(lines)


def index(recs, counts):
    rows = "\n".join(f"| {FOLDERS[t]} | {n} |" for t, n in counts.items())
    return f"""---
cssclasses: ["lc-library"]
tags: ["lcars/index"]
---

# LCARS Library

Read-only view of the `lcars-library` repo: {sum(counts.values())} records, regenerated by `tools/build_obsidian.py`.
**Don't edit these notes**: change the YAML in `lcars-library`, then regenerate. Your own notes can link to any
record, e.g. `[[person.alan-rada|Alan Rada]]`, and set `lcars_id` in their properties.

> [!warning] Spoilers
> Records tagged **GM only** (`#lcars/gm-only`) hold plans for unwritten chapters.

| Section | Records |
|---|---|
{rows}

## Everything, by type

```base
filters:
  and:
    - file.inFolder(this.file.folder)
    - 'lcars_id'
views:
  - type: table
    name: Library
    groupBy:
      property: lcars_type
      direction: ASC
    order:
      - file.name
      - aliases
      - lcars_status
      - continuity
      - visibility
```
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=ROOT / "build/obsidian")
    a = ap.parse_args()
    out = a.out
    man = out / MANIFEST
    old = []
    if out.exists() and any(out.iterdir()):
        if not man.exists():
            sys.exit(f"{out} has files this script didn't make (no {MANIFEST}). Choose an empty or new folder.")
        old = json.loads(man.read_text(encoding="utf-8"))["files"]

    recs = load()
    rd = Renderer(recs)
    written, counts, changed = [], defaultdict(int), 0

    def put(rel, text):
        nonlocal changed
        p = out / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.exists() or p.read_text(encoding="utf-8") != text:   # untouched files don't re-sync
            p.write_text(text, encoding="utf-8", newline="\n"); changed += 1
        written.append(rel)

    for rid, r in recs.items():
        put(f"{FOLDERS.get(r['type'], r['type'])}/{rid}.md", rd.note(r))
        counts[r["type"]] += 1
    counts = {t: counts[t] for t in FOLDERS if counts.get(t)}
    put("LCARS Library.md", index(recs, counts))

    removed = 0
    for rel in set(old) - set(written):
        p = out / rel
        if p.suffix == ".md" and p.exists() and out in p.resolve().parents:
            p.unlink(); removed += 1
    man.write_text(json.dumps({"generator": "lcars-library tools/build_obsidian.py", "files": sorted(written)}, indent=1),
                   encoding="utf-8")
    print(f"{len(written)} notes in {out}: {changed} written, {len(written) - changed} unchanged, {removed} stale removed")


if __name__ == "__main__":
    main()
