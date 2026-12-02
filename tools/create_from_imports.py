#!/usr/bin/env python3
"""Create new records from wiki imports that matched nothing ("proposals"), spec 07.

Run only when Arcadia has approved creating them. For each entity it:
  - pairs the Memory Alpha and Memory Beta imports of the same thing (title or redirect);
  - takes the type from the MA infobox (else MB), the id from data/vocab/wiki-create-ids.yaml
    or the proposed id;
  - writes data from Memory Alpha's candidate facts (canon), or Memory Beta's when there is
    no MA page (apocrypha); everything else becomes `facts`, Memory Beta's tagged apocrypha;
  - marks each import `state: merged` with `target` set.
Existing records are never touched; an id that already exists is skipped and reported.

Usage:
  python tools/create_from_imports.py --dry-run
  python tools/create_from_imports.py --refresh   # after re-running the importer
  python tools/create_from_imports.py --exclude "Julian Bashir|Borg Queen"
"""
from __future__ import annotations

import _utf8  # noqa: F401  (UTF-8 console on Windows)
import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from import_wiki import REC, ROOT, VOCAB, dump, slug  # noqa: E402

PREFIX = {"person": "person", "species": "species", "ship": "ship", "ship-class": "class",
          "organization": "org", "star-system": "system", "planet": "planet", "region": "region",
          "phenomenon": "phenomenon"}
TODAY = date.today().isoformat()


def schema_props(rtype: str) -> dict:
    return json.loads((ROOT / "schema/entities" / f"{rtype}.schema.json").read_text(encoding="utf-8"))["properties"]["data"]["properties"]


def required_data(rtype: str, title: str, data: dict) -> list[str]:
    """Fill fields the schema requires. Returns notes on any [Guess]."""
    notes = []
    if rtype == "person":
        data.setdefault("name", {"full": title})
    elif rtype == "ship":
        m = re.match(r"^(USS|ISS|IKS|SS|ECS|NX|IRW|USS)\s+(.*?)(\s*\(.*\))?$", title)
        data.setdefault("name", m.group(2) if m else re.sub(r"\s*\(.*\)$", "", title))
        if m:
            data.setdefault("prefix", m.group(1))
    elif rtype == "organization":
        t = title.lower()
        kind = ("government" if re.search(r"empire|federation|united earth|coalition|council|high command|government", t)
                else "military" if re.search(r"command|starfleet|fleet|guard", t) else "other")
        data.setdefault("kind", kind)
        notes.append(f"kind '{kind}' [Guess] from the name")
    elif rtype == "star-system":
        data.setdefault("stars", [{"name": title}])
        notes.append("stars: one placeholder star named after the system [Guess]; real stellar data to come (ASTRA)")
    elif rtype == "region":
        t = title.lower()
        data.setdefault("kind", next((k for k in ("galaxy", "quadrant", "zone", "sector", "expanse", "nebula", "barrier")
                                      if k in t), "territory" if "space" in t else "other"))
    elif rtype == "phenomenon":
        t = title.lower()
        data.setdefault("kind", next((k for k in ("nebula", "cloud", "rift", "storm", "anomaly", "barrier") if k in t), "other"))
    elif rtype == "planet":
        data.setdefault("kind", "moon" if title.lower() in ("luna",) else "planet")
    return notes


def refresh(records: dict, paths: dict):
    """Re-sync records this tool created with their imports' latest values. Needed because
    links between new records only resolve once they all exist (e.g. a person's affiliation
    to the United Federation of Planets, created in the same run)."""
    n = 0
    for rid, rec in records.items():
        if not rec.get("notes", "").startswith("Created ") or "from wiki imports" not in rec.get("notes", ""):
            continue
        main_src = rec["tags"]["sources"][0]["source"]
        props = schema_props(rec["type"])
        changed = False
        for imp in records.values():
            if imp["type"] != "wiki-import" or imp["data"].get("target") != rid:
                continue
            for f in imp["data"].get("candidate_facts", []):
                if "field" not in f:
                    continue
                top = f["field"].split("/")[1]
                if imp["data"]["source"] == main_src and top in props and rec["data"].get(top) != f["value"]:
                    rec["data"][top] = f["value"]
                    changed = True
                for x in rec.get("facts", []):
                    if x["id"] == f["id"] and x.get("field") == f["field"] and x.get("value") != f["value"]:
                        x["value"] = f["value"]
                        changed = True
        if changed:
            dump(paths[rid], rec)
            n += 1
    print(f"refreshed {n} created records")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--exclude", default="", help="'|'-separated page titles to leave as proposals")
    ap.add_argument("--refresh", action="store_true", help="only re-sync created records with their imports")
    args = ap.parse_args()
    exclude = {x.strip() for x in args.exclude.split("|") if x.strip()}
    overrides = yaml.safe_load((VOCAB / "wiki-create-ids.yaml").read_text(encoding="utf-8")) or {}

    records, paths = {}, {}
    for f in sorted(REC.rglob("*.yaml")):
        r = yaml.safe_load(f.read_text(encoding="utf-8"))
        records[r["id"]], paths[r["id"]] = r, f

    if args.refresh:
        return refresh(records, paths)

    # Pending proposals per site, with every name that leads to each page.
    groups: list[dict] = []
    ma_index: dict[str, dict] = {}
    for site in ("memory-alpha", "memory-beta"):
        for rid, r in records.items():
            if r["type"] != "wiki-import" or r["data"]["site"] != site or r["data"].get("target") \
                    or r["data"]["state"] != "pending" or r["data"]["page"] in exclude:
                continue
            src = records[r["data"]["source"]]["data"]["wiki"]
            names = {r["data"]["page"].casefold(), *(x.casefold() for x in src.get("redirects_from", []))}
            if site == "memory-alpha":
                g = {"ma": r, "mb": None, "names": names}
                groups.append(g)
                for n in names:
                    ma_index[n] = g
            else:
                g = next((ma_index[n] for n in names if n in ma_index and ma_index[n]["mb"] is None), None)
                if g:
                    g["mb"] = r
                else:
                    groups.append({"ma": None, "mb": r, "names": names})

    created, skipped = [], []
    for g in groups:
        main_imp = g["ma"] or g["mb"]
        other = g["mb"] if g["ma"] else None
        types = [i["data"].get("proposed_type") for i in (g["ma"], g["mb"]) if i]
        rtype = next((t for t in types if t in PREFIX), None)
        title = main_imp["data"]["page"]
        if not rtype:
            skipped.append((title, f"no entity type ({', '.join(map(str, types))})"))
            continue
        rid = overrides.get(title) or f"{PREFIX[rtype]}.{slug(title)}"
        if rid.split(".")[0] != PREFIX[rtype]:
            rtype = next(t for t, p in PREFIX.items() if p == rid.split(".")[0])
        if rid in records:
            skipped.append((title, f"{rid} already exists"))
            continue
        props = schema_props(rtype)
        canon = g["ma"] is not None
        md = main_imp["data"]
        main_src = {"source": md["source"], "revision_id": md["revision_id"]}
        rec_title = overrides.get(f"{title}#title", title)
        data, facts, relations, notes = {}, [], [], []
        used_ids = set()

        def add_fact(f, site_tags):
            fid = f["id"]
            while fid in used_ids:
                fid += "-2"
            used_ids.add(fid)
            x = {"id": fid, "claim": f["claim"]}
            if "field" in f and f["field"].split("/")[1] in props:
                x["field"], x["value"] = f["field"], f["value"]
            x["tags"] = site_tags
            facts.append(x)

        for f in md.get("candidate_facts", []):
            top = f.get("field", "/").split("/")[1]
            if "field" in f and top in props and top not in data:
                data[top] = f["value"]
            else:
                add_fact(f, {"sources": [{**main_src, "section": "infobox"}]})
        relations += md.get("candidate_relations", [])
        sources = [main_src]
        if other:
            od = other["data"]
            o_tags = {"status": "apocrypha", "sources": [{"source": od["source"], "revision_id": od["revision_id"], "section": "infobox"}],
                      "continuity": ["apocrypha-general"]}
            for f in od.get("candidate_facts", []):
                f = {**f, "id": f["id"]}
                add_fact(f, o_tags)
            for rel in od.get("candidate_relations", []):
                if not any(x["type"] == rel["type"] and x["target"] == rel["target"] for x in relations):
                    relations.append({**rel, "tags": o_tags})
        notes += required_data(rtype, rec_title, data)
        aliases = set()
        for imp in (g["ma"], g["mb"]):
            if imp:
                aliases |= set(imp["data"].get("aliases", []))
                if imp["data"]["page"] != rec_title:
                    aliases.add(imp["data"]["page"])
        aliases.discard(rec_title)
        rec = {"id": rid, "type": rtype, "title": rec_title}
        if aliases:
            rec["aliases"] = sorted(aliases, key=str.casefold)[:15]
        rec["tags"] = {"status": "canon" if canon else "apocrypha", "sources": sources,
                       "continuity": ["prime", "omega-001"] if canon else ["apocrypha-general"],
                       "date_range": {}, "visibility": {"level": "players"}}
        rec["data"] = data
        if facts:
            rec["facts"] = facts
        if relations:
            rec["relations"] = relations
        imps = [i["id"] for i in (g["ma"], g["mb"]) if i]
        rec["notes"] = (f"Created {TODAY} from wiki imports {', '.join(imps)} (Arcadia approved creating the proposals). "
                        + ("Canon holds in Carrington (omega-001) unless a ruling or a Carrington theory says otherwise (Arcadia, Dec 1). "
                           if canon else "No Memory Alpha page: apocrypha only. ")
                        + " ".join(notes)).strip()
        created.append((rid, title, "MA+MB" if g["ma"] and g["mb"] else ("MA" if g["ma"] else "MB")))
        if args.dry_run:
            continue
        dump(REC / rtype / f"{rid}.yaml", rec)
        for i in (g["ma"], g["mb"]):
            if i:
                i["data"]["state"], i["data"]["target"] = "merged", rid
                txt = paths[i["id"]].read_text(encoding="utf-8")
                header = "".join(l for l in txt.splitlines(True) if l.startswith("#"))
                dump(paths[i["id"]], i, header)

    print(f"created {len(created)}, skipped {len(skipped)}")
    for c in created:
        print("  +", *c)
    for s in skipped:
        print("  -", *s)


if __name__ == "__main__":
    main()
