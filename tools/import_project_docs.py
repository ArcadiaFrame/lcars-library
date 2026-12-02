#!/usr/bin/env python3
"""Create or refresh a source.* record for every file in archive/st-fanfiction.

Each archived project doc becomes a Source (kind project-doc, own-work) so that
facts can cite it. Descriptions come from the archive's 01-INDEX.md; continuity,
default status and authority tier follow the mapping in 00-OVERVIEW.md.

Existing records are only overwritten when they carry `generated: import_project_docs`
in their notes, so hand edits are safe. Run again after a newer archive export.
"""
from __future__ import annotations

import _utf8  # noqa: F401  (UTF-8 console on Windows)
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE = ROOT / "archive" / "st-fanfiction"
OUT = ROOT / "data" / "records" / "source"
MARK = "generated: import_project_docs"

# folder -> (continuity, default_status, authority tier from 00-OVERVIEW "Order of authority")
FOLDERS = {
    "carrington": (["omega-001"], "carrington", 2),
    "reference": (["omega-001"], "proposed", 3),
    "vulcan-conlang": (["omega-001"], "carrington", 4),
    "polis-legacy": (["polis-legacy"], "carrington", 3),
    "alan-rada": (["kelvin"], "carrington", 3),
    "02-GUIDES": (["omega-001"], "carrington", 3),
    "extras": (["omega-001"], "carrington", 3),
}
# Specific files that rank higher (00-OVERVIEW: tier 2 = threads-and-contacts and craft-notes).
TIER2 = {"carrington/threads-and-contacts.md", "carrington/craft-notes.md", "carrington/writing-rules.md"}
MONTHS = {m: i for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}


def slug(path: str) -> str:
    s = re.sub(r"\.[a-z0-9]+$", "", path.lower())
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return "source.doc-" + s


def index_descriptions() -> dict[str, str]:
    out = {}
    for line in (ARCHIVE / "01-INDEX.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\| `([^`]+)` \| [^|]* \| (.*) \|$", line)
        if m:
            out[m.group(1)] = m.group(2).strip()
    return out


def doc_date(text: str) -> str | None:
    m = re.search(r"\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* (\d{1,2}), (20\d\d)", text[:600])
    if m:
        return f"{m.group(3)}-{MONTHS[m.group(1)]:02d}-{int(m.group(2)):02d}"
    m = re.search(r"\b(20\d\d)-(\d\d)-(\d\d)\b", text[:600])
    return m.group(0) if m else None


def title_of(path: Path, text: str) -> str:
    for line in text.splitlines()[:5]:
        if line.startswith("# "):
            return line[2:].strip()
    return path.name


def sheet_summary(rel: str) -> str | None:
    m = re.match(r"extras/game-sheets/(.+)\.pdf$", rel)
    if not m:
        return None
    name = m.group(1)
    if name.startswith("USS_Crete"):
        return "USS Crete STA 2e starship sheet (2254)."
    kind = "STA 2e character sheet" if "STA2e" in name else "Captain's Log sheet"
    when = name.split("_", 3)[-1].replace("_", " ")
    return f"Alan Rada, {kind}: {when}."


def main():
    desc = index_descriptions()
    written = skipped = 0
    for f in sorted(ARCHIVE.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(ARCHIVE).as_posix()
        top = rel.split("/", 1)[0] if "/" in rel else ""
        continuity, status, tier = FOLDERS.get(top, (["omega-001"], "proposed", 3))
        if rel in TIER2:
            tier = 2
        text = f.read_text(encoding="utf-8", errors="replace") if f.suffix in {".md", ".txt", ".csv", ".py", ".js"} else ""
        rid = slug(rel)
        target = OUT / f"{rid}.yaml"
        if target.exists() and MARK not in target.read_text(encoding="utf-8"):
            skipped += 1
            continue
        data = {
            "kind": "project-doc",
            "work_title": title_of(f, text) if f.suffix == ".md" else f.name,
            "path": f"archive/st-fanfiction/{rel}",
            "handling": "own-work",
            "default_status": status,
            "authority": tier,
        }
        d = doc_date(text)
        if d:
            data["doc_date"] = d
        rec = {
            "id": rid,
            "type": "source",
            "title": f"Doc: {rel}",
            "summary": desc.get(rel) or sheet_summary(rel) or "Archived project file.",
            "tags": {
                "status": status,
                "sources": [{"source": rid}],
                "continuity": continuity,
                "date_range": {},
                "visibility": {"level": "gm"},
            },
            "data": data,
            "notes": f"{MARK} (from the Star Trek Fanfiction archive export of 2026-12-01)",
        }
        target.write_text(yaml.safe_dump(rec, sort_keys=False, allow_unicode=True, width=100), encoding="utf-8", newline="\n")
        written += 1
    print(f"wrote {written} source records, kept {skipped} hand-edited ones")


if __name__ == "__main__":
    main()
