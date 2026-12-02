#!/usr/bin/env python3
"""Write GM workspace records (spec 10): the save path behind the GM screen, the
write API and the MCP tools. Only files under the workspace are ever written.

Every command reads one JSON object on stdin and prints one JSON object:
{"ok": true, ...} or {"ok": false, "error": "...", "problems": [...]}.

  save    {"record": {...}, "body": "markdown or null", "replace": "old id (rename)"}
  delete  {"id": "note.x"}
  attach  {"id": "planet.x", "file": "/path/to/screenshot.png", "name": "optional.png",
           "caption": "...", "credit": "ASTRA 0.16", "visibility": "gm"}

A save is validated (schema + references) before it is kept; a failing save leaves
the old files exactly as they were. After any change the index is rebuilt.
"""
from __future__ import annotations

import _utf8  # noqa: F401  (UTF-8 console on Windows)
import json
import re
import shutil
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_index  # noqa: E402
from validate import (  # noqa: E402
    FILE_LOC_RE, FUTURE_PREFIXES, PREFIX_TO_TYPE, REF_RE, VOCAB_DIR, Report, load_registry, load_yaml,
    record_files, relpath, validate_files, walk_strings, walk_tags, workspace_dir,
)

TYPE_TO_PREFIX = {t: p for p, t in PREFIX_TO_TYPE.items()}
IMAGE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._ -]*\.(png|jpg|jpeg|webp|gif)$", re.I)


class Refused(Exception):
    def __init__(self, msg, problems=()):
        super().__init__(msg)
        self.problems = list(problems)


def ws() -> Path:
    return workspace_dir()


def settings() -> dict:
    f = ws() / "workspace.yaml"
    return (yaml.safe_load(f.read_text(encoding="utf-8")) if f.exists() else None) or {}


def slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower().replace("'", "")).strip("-")
    return s[:60].strip("-") or "untitled"


def all_records() -> dict[str, tuple[Path, dict]]:
    out = {}
    for f in record_files():
        try:
            r = load_yaml(f)
            out[r["id"]] = (f, r)
        except Exception:  # a broken file elsewhere must not block saving this one
            continue
    return out


def path_for(rid: str, rtype: str) -> Path:
    return ws() / "records" / rtype / f"{rid}.yaml"


def in_workspace(path: Path) -> bool:
    return path.resolve().is_relative_to((ws() / "records").resolve())


def with_defaults(rec: dict) -> dict:
    d = settings().get("defaults", {})
    tags = dict(rec.get("tags") or {})
    tags.setdefault("status", d.get("status", "carrington"))
    tags.setdefault("sources", [{"source": d.get("source", "source.gm-workspace")}])
    tags.setdefault("continuity", list(d.get("continuity", ["polis-legacy"])))
    tags.setdefault("date_range", {})
    tags.setdefault("visibility", {"level": d.get("visibility", "gm")})
    rec["tags"] = tags
    data = rec.setdefault("data", {})
    # Fields a type's schema requires get a plain default, so a quick entry still saves.
    t = rec.get("type")
    if t == "person":
        data.setdefault("name", {"full": rec["title"]})
    elif t == "ship":
        data.setdefault("name", rec["title"])
    elif t == "organization":
        data.setdefault("kind", "other")
    elif t == "event":
        data.setdefault("kind", "other")
        data.setdefault("when", dict(tags.get("date_range") or {}))
    elif t == "star-system":
        data.setdefault("stars", [])
    return rec


def check(path: Path, rec: dict, others: dict) -> list[str]:
    """Schema-validate this one file, then check its references against every record."""
    registry, entities = load_registry()
    continuities = {c["id"] for c in load_yaml(VOCAB_DIR / "continuities.yaml")}
    report = Report()
    validate_files([path], registry, entities, continuities, report, crosscheck=False)
    problems = list(report.errors)
    ids = set(others) | {rec["id"]}
    for loc, s in walk_strings(rec):
        if loc == "/id" or FILE_LOC_RE.search(loc) or not REF_RE.match(s):
            continue
        target = s.split("#")[0]
        if target not in ids and target.split(".", 1)[0] not in FUTURE_PREFIXES:
            problems.append(f"{loc}: reference to missing record '{target}'")
    for loc, tags in walk_tags(rec):
        for c in tags.get("continuity", []):
            if c not in continuities:
                problems.append(f"{loc}/continuity: unknown continuity '{c}'")
    for i, img in enumerate(rec.get("images", [])):
        if not (ws() / "media" / rec["id"] / img["file"]).exists():
            problems.append(f"/images/{i}: missing file media/{rec['id']}/{img['file']}")
    return problems


def dump(rec: dict) -> str:
    order = ["id", "type", "title", "aliases", "summary", "article", "placeholder", "categories", "see_also",
             "tags", "data", "images", "facts", "relations", "notes"]
    ordered = {k: rec[k] for k in order if k in rec}
    ordered.update({k: v for k, v in rec.items() if k not in ordered})
    return yaml.safe_dump(ordered, sort_keys=False, allow_unicode=True, width=100)


def rebuild() -> str:
    from io import StringIO
    import contextlib
    buf = StringIO()
    argv = sys.argv
    try:
        sys.argv = ["build_index.py"]
        with contextlib.redirect_stdout(buf):
            build_index.main()
    finally:
        sys.argv = argv
    return buf.getvalue().strip()


# ---------------------------------------------------------------- commands
def save(p: dict) -> dict:
    rec = dict(p.get("record") or {})
    rtype = rec.get("type")
    if rtype not in TYPE_TO_PREFIX:
        raise Refused(f"unknown type '{rtype}'")
    if not str(rec.get("title", "")).strip():
        raise Refused("a title is needed")
    others = all_records()
    rid = rec.get("id") or f"{TYPE_TO_PREFIX[rtype]}.{slug(rec['title'])}"
    if not rid.startswith(TYPE_TO_PREFIX[rtype] + "."):
        raise Refused(f"id '{rid}' must start with '{TYPE_TO_PREFIX[rtype]}.' for type {rtype}")
    replacing = p.get("replace") or (rid if rid in others else None)
    if replacing and replacing in others and not in_workspace(others[replacing][0]):
        raise Refused(f"{replacing} is a library record; only workspace records can be edited here")
    if rid in others and rid != replacing:
        if not rec.get("id"):  # made from the title: find a free one
            n = 2
            while f"{rid}-{n}" in others:
                n += 1
            rid = f"{rid}-{n}"
        else:
            raise Refused(f"{rid} already exists")
    rec["id"] = rid
    rec = with_defaults(rec)

    path = path_for(rid, rtype)
    body = p.get("body")
    md = path.with_suffix(".md")
    if body is not None:
        if body.strip():
            rec["article"] = md.name
        else:
            rec.pop("article", None)
    elif replacing in others and others[replacing][1].get("article"):
        rec["article"] = f"{rid}.md"  # keep the existing body

    # Write, remembering what was there, so a failed check restores it.
    old_path = others[replacing][0] if replacing in others else None
    old_md = old_path.parent / others[replacing][1]["article"] if old_path and others[replacing][1].get("article") else None
    backups = {f: f.read_bytes() for f in {path, md, old_path, old_md} if f and f.exists()}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(dump(rec), encoding="utf-8", newline="\n")
    if body is not None and body.strip():
        md.write_text(body.rstrip() + "\n", encoding="utf-8", newline="\n")
    elif body is None and old_md and old_md.exists() and old_md != md:
        md.write_bytes(old_md.read_bytes())
    elif body is not None and not body.strip() and md.exists():
        md.unlink()

    rest = {k: v for k, v in others.items() if k != replacing}
    problems = check(path, rec, rest)
    if problems:
        for f in (path, md):
            if f not in backups and f.exists():
                f.unlink()
        for f, b in backups.items():
            f.write_bytes(b)
        raise Refused("not saved: the entry has problems", problems)

    # A rename (id changed): remove the old files and move its pictures.
    if old_path and old_path.resolve() != path.resolve():
        old_path.unlink(missing_ok=True)
        if old_md and old_md.resolve() != md.resolve():
            old_md.unlink(missing_ok=True)
        old_media = ws() / "media" / replacing
        if old_media.exists() and replacing != rid:
            shutil.move(str(old_media), str(ws() / "media" / rid))
    return {"ok": True, "id": rid, "file": relpath(path), "index": rebuild()}


def delete(p: dict) -> dict:
    rid = p.get("id", "")
    others = all_records()
    if rid not in others:
        raise Refused(f"no record {rid}")
    path, rec = others[rid]
    if not in_workspace(path):
        raise Refused(f"{rid} is a library record; only workspace records can be deleted here")
    if rec.get("article"):
        (path.parent / rec["article"]).unlink(missing_ok=True)
    path.unlink()
    shutil.rmtree(ws() / "media" / rid, ignore_errors=True)
    return {"ok": True, "id": rid, "index": rebuild()}


def attach(p: dict) -> dict:
    rid = p.get("id", "")
    others = all_records()
    if rid not in others or not in_workspace(others[rid][0]):
        raise Refused(f"{rid} is not a workspace record")
    src = Path(p.get("file", ""))
    if not src.is_file():
        raise Refused("no image file given")
    name = p.get("name") or src.name
    name = re.sub(r"[^A-Za-z0-9._ -]", "-", name).lstrip(".-_ ") or "image.png"
    if not IMAGE_RE.match(name):
        raise Refused("pictures must be .png, .jpg, .jpeg, .webp or .gif")
    dest_dir = ws() / "media" / rid
    dest_dir.mkdir(parents=True, exist_ok=True)
    stem, ext = name.rsplit(".", 1)
    n, dest = 2, dest_dir / name
    while dest.exists():
        dest, n = dest_dir / f"{stem}-{n}.{ext}", n + 1
    shutil.copyfile(src, dest)
    rec = dict(others[rid][1])
    img = {"file": dest.name}
    for k in ("caption", "credit"):
        if p.get(k):
            img[k] = p[k]
    if p.get("visibility") in ("gm", "players"):
        img["tags"] = {"visibility": {"level": p["visibility"]}}
    rec["images"] = [*rec.get("images", []), img]
    try:
        out = save({"record": rec, "body": None, "replace": rid})
    except Refused:
        dest.unlink(missing_ok=True)
        raise
    return {**out, "image": dest.name}


COMMANDS = {"save": save, "delete": delete, "attach": attach}


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in COMMANDS:
        print(__doc__)
        sys.exit(2)
    try:
        payload = json.loads(sys.stdin.read() or "{}")
        result = COMMANDS[sys.argv[1]](payload)
    except Refused as e:
        result = {"ok": False, "error": str(e), "problems": e.problems}
    except Exception as e:  # report, don't crash the server that called us
        result = {"ok": False, "error": f"{type(e).__name__}: {e}"}
    print(json.dumps(result, ensure_ascii=False))
    sys.exit(0 if result.get("ok") else 1)


if __name__ == "__main__":
    main()
