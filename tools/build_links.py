#!/usr/bin/env python3
"""Build the wiki link graph from the files (spec 06): backlinks ("What links here"),
category membership (hand + computed, with parents), era membership, the
alias/redirect table and the disambiguation chooser.

Writes build/links.json (git-ignored; rebuilt from the files any time).
The web app (Phase 2) loads it into SQLite; until then `--show <id>` prints one page's view.

Usage:
  python tools/build_links.py
  python tools/build_links.py --show person.gary-mitchell
"""
from __future__ import annotations

import _utf8  # noqa: F401  (UTF-8 console on Windows)
import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate import FILE_LOC_RE, REF_RE, load_yaml, record_files, walk_strings  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REC = ROOT / "data" / "records"
VOCAB = ROOT / "data" / "vocab"
ARTICLE_LINK = re.compile(r"\[\[([a-z][a-z-]*\.[a-z0-9][a-z0-9-]*)(#[a-z0-9-]+)?(\|[^\]]*)?\]\]")
NOT_PAGES = {"source", "wiki-import"}  # citations and import staging don't count as "links here"


def load():
    recs = {}
    for f in record_files():
        r = load_yaml(f)
        recs[r["id"]] = (f, r)
    return recs


def years(rec) -> tuple[int, int] | None:
    ys = []

    def walk(n):
        if isinstance(n, dict):
            if isinstance(n.get("year"), int):
                ys.append(n["year"])
            for v in n.values():
                walk(v)
        elif isinstance(n, list):
            for v in n:
                walk(v)
    walk(rec.get("data", {}))
    walk(rec["tags"].get("date_range", {}))
    return (min(ys), max(ys)) if ys else None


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
    return cur


def compute(recs: dict, eras: list) -> dict:
    """Everything a wiki computes, from the loaded records. Also used by build_index.py."""

    backlinks = defaultdict(set)
    for rid, (f, r) in recs.items():
        if r["type"] in NOT_PAGES:
            continue
        for loc, s in walk_strings(r):
            if loc == "/id" or FILE_LOC_RE.search(loc) or not REF_RE.match(s) or "/sources/" in loc or loc.endswith("/source"):
                continue
            if s.split("#")[0] != rid:
                backlinks[s.split("#")[0]].add(rid)
        art = f.parent / r["article"] if r.get("article") else None
        if art and art.exists():
            for m in ARTICLE_LINK.finditer(art.read_text(encoding="utf-8")):
                backlinks[m.group(1)].add(rid)

    # Categories: hand-assigned + computed rules, then closed over parents.
    cats = {rid: r for rid, (_, r) in recs.items() if r["type"] == "category"}
    members = defaultdict(set)
    for rid, (_, r) in recs.items():
        for c in r.get("categories", []):
            members[c].add(rid)
    for cid, c in cats.items():
        rule = c["data"].get("rule")
        if not rule:
            continue
        for rid, (_, r) in recs.items():
            if rule.get("type") and r["type"] != rule["type"]:
                continue
            if rule.get("status") and r["tags"]["status"] != rule["status"]:
                continue
            if "field" in rule:
                vals = pointer(r.get("data", {}), rule["field"])
                if rule.get("exists") is not None and bool(vals) != rule["exists"]:
                    continue
                if "equals" in rule and rule["equals"] not in vals and not any(
                        isinstance(v, list) and rule["equals"] in v for v in vals):
                    continue
            if "relation" in rule and not any(x["type"] == rule["relation"] and x["target"] == rule.get("target", x["target"])
                                              for x in r.get("relations", [])):
                continue
            members[cid].add(rid)
    def ancestors(c, seen=()):
        for p in cats.get(c, {}).get("data", {}).get("parents", []):
            if p not in seen:
                yield p
                yield from ancestors(p, (*seen, p))
    record_cats = defaultdict(set)
    for c, ms in members.items():
        for m in ms:
            record_cats[m] |= {c, *ancestors(c)}

    # Eras: a record belongs to every era its years overlap.
    record_eras = {}
    for rid, (_, r) in recs.items():
        if r["type"] in NOT_PAGES:
            continue
        span = years(r)
        if span:
            record_eras[rid] = [e["id"] for e in eras if span[1] >= e["from"] and span[0] <= e["to"]]

    # Aliases / redirects: our aliases + redirect titles from wiki imports that matched a record.
    alias = defaultdict(set)
    for rid, (_, r) in recs.items():
        if r["type"] in NOT_PAGES:
            continue
        for a in [r["title"], *r.get("aliases", [])]:
            alias[a.casefold()].add(rid)
    for rid, (_, r) in recs.items():
        if r["type"] == "wiki-import" and r["data"].get("target"):
            for a in r["data"].get("aliases", []):
                alias[a.casefold()].add(r["data"]["target"])
    disambig = {r["data"]["term"].casefold(): rid for rid, (_, r) in recs.items() if r["type"] == "disambiguation"}
    ambiguous = {k: sorted(v) for k, v in alias.items() if len(v) > 1 and k not in disambig}

    # Wiki imports waiting on each record (the "pending candidates" badge in the Library).
    pending = defaultdict(list)
    for rid, (_, r) in recs.items():
        if r["type"] == "wiki-import" and r["data"]["state"] == "pending" and r["data"].get("target"):
            pending[r["data"]["target"]].append(rid)

    out = {
        "backlinks": {k: sorted(v) for k, v in backlinks.items()},
        "categories": {k: sorted(v) for k, v in record_cats.items()},
        "category_members": {k: sorted(v) for k, v in members.items()},
        "eras": record_eras,
        "aliases": {k: sorted(v) for k, v in alias.items()},
        "disambiguation": disambig,
        "ambiguous_titles": ambiguous,
        "pending_imports": dict(pending),
    }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show")
    args = ap.parse_args()
    recs = load()
    eras = yaml.safe_load((VOCAB / "eras.yaml").read_text(encoding="utf-8"))
    out = compute(recs, eras)
    members = out["category_members"]
    (ROOT / "build").mkdir(exist_ok=True)
    (ROOT / "build" / "links.json").write_text(json.dumps(out, indent=1, sort_keys=True), encoding="utf-8", newline="\n")
    print(f"wrote build/links.json: {len(out['backlinks'])} linked records, {len(members)} categories, "
          f"{len(out['eras'])} dated records, {len(out['ambiguous_titles'])} ambiguous titles without a disambiguation page")

    if args.show:
        i = args.show
        f, r = recs[i]
        print(f"\n{r['title']}  [{r['tags']['status']}; {', '.join(r['tags']['continuity'])}]")
        print("  Eras:        ", ", ".join(out["eras"].get(i, [])) or "-")
        print("  Categories:  ", ", ".join(out["categories"].get(i, [])) or "-")
        print("  See also:    ", ", ".join(x if isinstance(x, str) else x["ref"] for x in r.get("see_also", [])) or "-")
        print("  Links here:  ", ", ".join(out["backlinks"].get(i, [])) or "-")
        print("  Pending wiki imports:", ", ".join(out["pending_imports"].get(i, [])) or "-")


if __name__ == "__main__":
    main()
