#!/usr/bin/env python3
"""Build build/library.sqlite from the files (spec 04 build loop, Phase 2).

The files stay the source of truth: this database is git-ignored and can be
deleted and rebuilt at any time. The web app (app/) only reads it.

Visibility is applied HERE, not in the browser: every record is stored twice,
once whole (GM view) and once with everything the players may not see removed
(players view). The app picks one by role, so a players page can never contain
GM-only text, even in its HTML source. Until accounts exist (Phase 8),
visibility level "characters" counts as GM-only.

Usage:
  python tools/build_index.py            # writes build/library.sqlite
  python tools/build_index.py --out x.sqlite
  python tools/build_index.py --selftest  # build, then prove the players copy holds nothing GM-only
"""
from __future__ import annotations

import _utf8  # noqa: F401  (UTF-8 console on Windows)
import argparse
import json
import os
import re
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_links import ARTICLE_LINK, NOT_PAGES, compute, load, years  # noqa: E402
from validate import FILE_LOC_RE, REF_RE, relpath, walk_strings, workspace_dir  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
VOCAB = ROOT / "data" / "vocab"
HIDDEN_FROM_PLAYERS = {"gm", "characters"}
FACT_BLOCK = re.compile(r"^::: *fact +([a-z][a-z-]*\.[a-z0-9][a-z0-9-]*#[a-z0-9-]+) *\n(.*?)^::: *$", re.M | re.S)
GM_BLOCK = re.compile(r"^::: *gm *\n.*?^::: *$\n?", re.M | re.S)

SCHEMA = """
CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE records (
  id TEXT PRIMARY KEY, type TEXT NOT NULL, title TEXT NOT NULL, sort_title TEXT NOT NULL,
  summary TEXT, status TEXT NOT NULL, visibility TEXT NOT NULL, placeholder INTEGER NOT NULL,
  year_from INTEGER, year_to INTEGER, path TEXT NOT NULL,
  json_gm TEXT NOT NULL, json_players TEXT,           -- json_players NULL = hidden from players
  article_gm TEXT, article_players TEXT, has_gm_content INTEGER NOT NULL,
  workspace INTEGER NOT NULL DEFAULT 0  -- 1 = GM workspace record (editable, spec 10)
);
-- Facets. "players" = 1 when the value is visible in the players view.
CREATE TABLE facet (record_id TEXT NOT NULL, kind TEXT NOT NULL, value TEXT NOT NULL, players INTEGER NOT NULL);
CREATE TABLE links (src TEXT NOT NULL, dst TEXT NOT NULL, players INTEGER NOT NULL);
CREATE TABLE relations (src TEXT NOT NULL, type TEXT NOT NULL, dst TEXT NOT NULL, role TEXT, note TEXT,
                        status TEXT, players INTEGER NOT NULL);
CREATE TABLE tree (child TEXT NOT NULL, parent TEXT NOT NULL, via TEXT NOT NULL, players INTEGER NOT NULL);
CREATE TABLE aliases (alias TEXT NOT NULL, record_id TEXT NOT NULL);
CREATE TABLE pending_imports (record_id TEXT NOT NULL, import_id TEXT NOT NULL);
CREATE VIRTUAL TABLE search USING fts5(id UNINDEXED, title, aliases, summary, body_players, body_gm,
                                       tokenize = 'unicode61 remove_diacritics 2');
CREATE INDEX facet_kv ON facet(kind, value);
CREATE INDEX facet_r ON facet(record_id);
CREATE INDEX links_dst ON links(dst);
CREATE INDEX rel_src ON relations(src);
CREATE INDEX rel_dst ON relations(dst);
CREATE INDEX tree_parent ON tree(parent);
CREATE INDEX rec_type ON records(type, sort_title);
"""

# Kanka-style nesting: (record type, JSON path in data, label). A record may have
# several parents (a planet in a system AND a region); the tree shows it under each.
TREE_FIELDS = [
    ("organization", "/parent", "parent"),
    ("region", "/parent", "parent"),
    ("star-system", "/region", "region"),
    ("planet", "/system", "system"),
    ("planet", "/located_in", "located in"),
    ("category", "/parents", "parent"),
    ("site", "/located_in", "located in"),
    ("quest", "/parent", "parent"),
]
TREE_RELATIONS = {"located-in", "part-of", "orbits", "subordinate-to"}
TREE_CHILDREN = [("star-system", "/bodies")]  # parent lists its children


def level(tags: dict | None, inherited: str) -> str:
    if tags and isinstance(tags.get("visibility"), dict):
        return tags["visibility"].get("level", inherited)
    return inherited


HIDDEN_IDS: set[str] = set()   # GM-only record ids, filled in main()
POINTER_KEYS = {"source", "target", "ref", "record"}  # a dict that only exists to point at something


def hidden_ref(v) -> bool:
    return isinstance(v, str) and v.split("#")[0] in HIDDEN_IDS


def redact(node, inherited: str):
    """Copy of node with everything the players may not see removed (None = drop): values
    tagged GM-only, and every mention of a GM-only record's id (an id like
    ruling.gary-mitchell-survives is itself a spoiler)."""
    if isinstance(node, dict):
        lv = level(node.get("tags"), inherited)
        if lv in HIDDEN_FROM_PLAYERS or any(hidden_ref(node.get(k)) for k in POINTER_KEYS):
            return None
        out = {}
        for k, v in node.items():
            r = redact(v, lv)
            if r is not None or v is None:
                out[k] = r
        return out
    if isinstance(node, list):
        out = [redact(v, inherited) for v in node]
        return [v for v in out if v is not None]
    if hidden_ref(node):
        return None
    return node


def tagged(node, inherited: dict, path=""):
    """Yield (path, effective tags) for every tags block, record tags first (spec 01 inheritance)."""
    if isinstance(node, dict):
        eff = inherited
        if isinstance(node.get("tags"), dict):
            eff = {**inherited, **node["tags"]}
            yield path, eff
        for k, v in node.items():
            if k != "tags":
                yield from tagged(v, eff, f"{path}/{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from tagged(v, inherited, f"{path}/{i}")


def pointer(data, ptr):
    cur = [data]
    for part in ptr.strip("/").split("/"):
        nxt = []
        for c in cur:
            if part == "*" and isinstance(c, list):
                nxt += c
            elif isinstance(c, dict) and part in c:
                nxt.append(c[part])
        cur = nxt
    out = []
    for c in cur:
        out += c if isinstance(c, list) else [c]
    return out


def refs(node) -> set[str]:
    return {s.split("#")[0] for loc, s in walk_strings(node)
            if loc != "/id" and not FILE_LOC_RE.search(loc) and REF_RE.match(s) and "/sources/" not in loc and not loc.endswith("/source")}


def article_text(rec: dict, path: Path, players: bool, hidden_facts: set[str]) -> str | None:
    if not rec.get("article"):
        return None
    f = path.parent / rec["article"]
    if not f.exists():
        return None
    text = f.read_text(encoding="utf-8")
    text = re.sub(r"^<!--.*?-->\s*", "", text, flags=re.S)  # drop the editor's header comment
    if players:
        text = GM_BLOCK.sub("", text)
        text = FACT_BLOCK.sub(lambda m: "" if m.group(1) in hidden_facts else m.group(0), text)
        # A link to a GM-only record keeps its label as plain text and loses the id.
        text = ARTICLE_LINK.sub(lambda m: (m.group(3) or "|")[1:] if m.group(1) in HIDDEN_IDS else m.group(0), text)
    return text


def plain(md: str | None) -> str:
    if not md:
        return ""
    md = ARTICLE_LINK.sub(lambda m: (m.group(3) or "|" + m.group(1))[1:], md)
    return re.sub(r"[#*_`>]|^:::.*$", " ", md, flags=re.M)


def git_commit() -> str:
    """Short commit of the records, or "unknown" (no git in the Docker image, or not a checkout)."""
    try:
        out = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True, timeout=10)
        return out.stdout.strip() or "unknown"
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def main():
    ap = argparse.ArgumentParser()
    # LIBRARY_DB (as the app uses it) wins, so a save from the GM screen rebuilds the index the app reads.
    ap.add_argument("--out", default=os.environ.get("LIBRARY_DB") or str(ROOT / "build" / "library.sqlite"))
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    t0 = time.time()

    recs = load()
    ws = workspace_dir().resolve()
    eras = yaml.safe_load((VOCAB / "eras.yaml").read_text(encoding="utf-8"))
    computed = compute(recs, eras)
    vocab = {name: yaml.safe_load((VOCAB / f"{name}.yaml").read_text(encoding="utf-8"))
             for name in ("statuses", "continuities", "eras", "views")}
    source_kind = {rid: r["data"].get("kind", "other") for rid, (_, r) in recs.items() if r["type"] == "source"}
    titles = {rid: r["title"] for rid, (_, r) in recs.items()}

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    if tmp.exists():
        tmp.unlink()
    db = sqlite3.connect(tmp)
    db.executescript(SCHEMA)

    visible = {}  # id -> visible to players
    for rid, (f, r) in recs.items():
        visible[rid] = r["tags"]["visibility"]["level"] not in HIDDEN_FROM_PLAYERS
    HIDDEN_IDS.update(rid for rid, v in visible.items() if not v)

    n_gm_bits = 0
    for rid, (f, r) in recs.items():
        top = r["tags"]["visibility"]["level"]
        players_rec = redact(r, "players") if visible[rid] else None
        hidden_facts = {f"{rid}#{x['id']}" for x in r.get("facts", [])
                        if level(x.get("tags"), top) in HIDDEN_FROM_PLAYERS}
        has_gm = int(players_rec is None or json.dumps(players_rec) != json.dumps(r))
        n_gm_bits += has_gm
        art_gm = article_text(r, f, False, set())
        art_pl = article_text(r, f, True, hidden_facts) if players_rec is not None else None
        span = years(r) if r["type"] not in NOT_PAGES else None
        db.execute("INSERT INTO records VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            rid, r["type"], r["title"], r["title"].casefold().removeprefix("the ").removeprefix("uss "),
            r.get("summary"), r["tags"]["status"], top, int(bool(r.get("placeholder"))),
            span[0] if span else None, span[1] if span else None,
            relpath(f),
            json.dumps(r, ensure_ascii=False, default=str),
            json.dumps(players_rec, ensure_ascii=False, default=str) if players_rec is not None else None,
            art_gm, art_pl, has_gm, int(f.resolve().is_relative_to(ws))))

        # Facets: every status / continuity / source used anywhere in the record, so
        # "Adapted" finds Gary Mitchell (canon record, adapted fact).
        facets = set()
        for _, eff in tagged(r, {}):
            pl = int(visible[rid] and level(eff, "players") not in HIDDEN_FROM_PLAYERS)
            if eff.get("status"):
                facets.add(("status", eff["status"], pl))
            for c in eff.get("continuity") or []:
                facets.add(("continuity", c, pl))
            for s in eff.get("sources") or []:
                facets.add(("source", s["source"], int(pl and s["source"] not in HIDDEN_IDS)))
                facets.add(("source_kind", source_kind.get(s["source"], "other"), pl))
        for era in computed["eras"].get(rid, []):
            facets.add(("era", era, int(visible[rid])))
        for c in computed["categories"].get(rid, []):
            facets.add(("category", c, int(visible[rid] and visible.get(c, False))))
        # A value visible to players is also visible to the GM; keep only the most open row.
        best = {}
        for k, v, pl in facets:
            best[(k, v)] = max(best.get((k, v), 0), pl)
        db.executemany("INSERT INTO facet VALUES (?,?,?,?)", [(rid, k, v, pl) for (k, v), pl in best.items()])

        # Links ("What links here") per view.
        if r["type"] not in NOT_PAGES:
            gm_links = refs({k: v for k, v in r.items() if k != "id"})
            pl_links = refs({k: v for k, v in players_rec.items() if k != "id"}) if players_rec else set()
            for text, bucket in ((art_gm, gm_links), (art_pl, pl_links)):
                for m in ARTICLE_LINK.finditer(text or ""):
                    bucket.add(m.group(1))
            for dst in gm_links - {rid}:
                db.execute("INSERT INTO links VALUES (?,?,?)", (rid, dst, int(dst in pl_links)))

        # Relations, both directions are read from this one table.
        pl_rel = {json.dumps(x, sort_keys=True) for x in (players_rec or {}).get("relations", [])}
        for x in r.get("relations", []):
            eff = {**r["tags"], **(x.get("tags") or {})}
            db.execute("INSERT INTO relations VALUES (?,?,?,?,?,?,?)", (
                rid, x["type"], x["target"], x.get("role"), x.get("note"), eff.get("status"),
                int(json.dumps(x, sort_keys=True) in pl_rel)))
            if x["type"] in TREE_RELATIONS:
                db.execute("INSERT INTO tree VALUES (?,?,?,?)", (rid, x["target"], x["type"],
                                                                int(json.dumps(x, sort_keys=True) in pl_rel)))

        # Nesting from typed fields.
        for t, ptr, via in TREE_FIELDS:
            if r["type"] == t:
                # A parent may be a bare id or a tagged object ({org: org.section-31, tags: ...}).
                def ids(vals):
                    for v in vals:
                        if isinstance(v, dict):
                            v = next((x for k, x in v.items() if k != "tags" and isinstance(x, str) and REF_RE.match(x)), None)
                        if isinstance(v, str) and REF_RE.match(v):
                            yield v
                pl_vals = set(ids(pointer((players_rec or {}).get("data", {}), ptr)))
                for p in ids(pointer(r.get("data", {}), ptr)):
                    db.execute("INSERT INTO tree VALUES (?,?,?,?)", (rid, p, via, int(p in pl_vals)))
        for t, ptr in TREE_CHILDREN:
            if r["type"] == t:
                def ref_of(c):
                    return (c.get("record") or c.get("ref")) if isinstance(c, dict) else c
                pl_vals = {ref_of(c) for c in pointer((players_rec or {}).get("data", {}), ptr)}
                for c in pointer(r.get("data", {}), ptr):
                    c = ref_of(c)
                    if isinstance(c, str) and REF_RE.match(c):
                        db.execute("INSERT INTO tree VALUES (?,?,?,?)", (c, rid, "body", int(c in pl_vals)))

        # Full-text search. body_players never holds GM-only text.
        def body(rec, art):
            if rec is None:
                return ""
            claims = [x.get("claim", "") for x in rec.get("facts", [])]
            extra = [rec.get("notes") or "", json.dumps(rec.get("data", {}), ensure_ascii=False)]
            return "\n".join([plain(art), *claims, *extra])
        db.execute("INSERT INTO search VALUES (?,?,?,?,?,?)", (
            rid, r["title"], " ".join(r.get("aliases", [])), r.get("summary") or "",
            body(players_rec, art_pl), body(r, art_gm)))

    for alias, ids in computed["aliases"].items():
        db.executemany("INSERT INTO aliases VALUES (?,?)", [(alias, i) for i in ids])
    for target, ids in computed["pending_imports"].items():
        db.executemany("INSERT INTO pending_imports VALUES (?,?)", [(target, i) for i in ids])

    meta = {
        **{k: json.dumps(v, ensure_ascii=False, default=str) for k, v in vocab.items()},
        "disambiguation": json.dumps(computed["disambiguation"]),
        "source_kinds": json.dumps(sorted(set(source_kind.values()))),
        "titles_count": str(len(titles)),
        "built_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "commit": git_commit(),
        "workspace": workspace_dir().as_posix(),
    }
    db.executemany("INSERT INTO meta VALUES (?,?)", meta.items())
    db.commit()
    db.execute("INSERT INTO search(search) VALUES ('optimize')")
    db.commit()
    db.close()
    os.replace(tmp, out)  # atomic: a running app never sees a half-built file

    shown = sum(visible.values())
    print(f"wrote {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}: {len(recs)} records "
          f"({shown} visible to players, {len(recs) - shown} GM-only, {n_gm_bits} with some GM-only content) "
          f"in {time.time() - t0:.1f}s")
    if args.selftest:
        sys.exit(selftest(out, recs))


def selftest(path: Path, recs: dict) -> int:
    """The players copy must hold no GM-only record, fact, nested value, article block or link."""
    db = sqlite3.connect(path)
    problems = []
    hidden_ids = {rid for rid, (_, r) in recs.items() if r["tags"]["visibility"]["level"] in HIDDEN_FROM_PLAYERS}
    for rid, pj, art in db.execute("SELECT id, json_players, article_players FROM records"):
        if rid in hidden_ids:
            if pj is not None or art is not None:
                problems.append(f"{rid}: GM-only record has a players copy")
            continue
        rec = json.loads(pj)
        for loc, eff in tagged(rec, {"visibility": {"level": "players"}}):
            if level(eff, "players") in HIDDEN_FROM_PLAYERS:
                problems.append(f"{rid}{loc}: GM-only value in players copy")
        top = recs[rid][1]["tags"]["visibility"]["level"]
        for fact in recs[rid][1].get("facts", []):
            if level(fact.get("tags"), top) in HIDDEN_FROM_PLAYERS:
                if f"{rid}#{fact['id']}" in (art or "") or fact["claim"] in pj:
                    problems.append(f"{rid}#{fact['id']}: GM-only fact visible to players")
        mentioned = ({x.split("#")[0] for _, x in walk_strings(rec)} | {m.group(1) for m in ARTICLE_LINK.finditer(art or "")}) & hidden_ids
        if mentioned:
            problems.append(f"{rid}: players copy names GM-only record(s) {sorted(mentioned)[:3]}")
        if art and GM_BLOCK.search(art):
            problems.append(f"{rid}: ::: gm block in players article")
    n = db.execute("SELECT count(*) FROM search s JOIN records r ON r.id = s.id "
                   "WHERE r.json_players IS NULL AND s.body_players != ''").fetchone()[0]
    if n:
        problems.append(f"{n} GM-only records have players search text")
    n = db.execute("SELECT count(*) FROM links l JOIN records r ON r.id = l.src "
                   "WHERE l.players = 1 AND r.json_players IS NULL").fetchone()[0]
    if n:
        problems.append(f"{n} players links come from GM-only records")
    for table, col in (("facet", "value"), ("links", "dst"), ("relations", "dst"), ("tree", "parent")):
        n = db.execute(f"SELECT count(*) FROM {table} t JOIN records r ON r.id = t.{col} "
                       "WHERE t.players = 1 AND r.json_players IS NULL").fetchone()[0]
        if n:
            problems.append(f"{n} players rows in {table} point at GM-only records")
    for p in problems:
        print("FAIL", p)
    print(f"selftest: {'ok' if not problems else f'{len(problems)} problems'} "
          f"({len(recs) - len(hidden_ids)} players records checked)")
    return 1 if problems else 0


if __name__ == "__main__":
    main()
