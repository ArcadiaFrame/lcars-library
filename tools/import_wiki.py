#!/usr/bin/env python3
"""Import Memory Alpha (canon) and Memory Beta (apocrypha) pages as candidate facts.

Step 1 of the adjudication queue (docs/spec/02, docs/spec/07). For each page it writes:

  data/wiki/<site>/<slug>.wiki                              the page's wikitext at that revision, with
                                                             an attribution header (CC licence; private)
  data/records/source/source.<site>-<slug>.yaml             the page as a source: URL, revision id,
                                                             categories, redirects, infobox, licence
  data/records/wiki-import/import.<site>-<slug>.yaml        candidate facts and relations mapped onto our
                                                             fields, with default status, conflicts with
                                                             what the target record already says, and the
                                                             page's outgoing links (resolved / not yet)

It never edits entity records: merging candidates into a record is a separate,
reviewed step (Phase 3), so canon facts are never overwritten.

Usage:
  python tools/import_wiki.py plan                     # list what the default scope would import
  python tools/import_wiki.py run --only person.gary-mitchell,ship.enterprise-ncc-1701
  python tools/import_wiki.py run --limit 10 --site memory-alpha
  python tools/import_wiki.py run --pages "Garth of Izar" --site memory-beta
  python tools/import_wiki.py expand --limit 20       # follow unresolved links, kept to the era scope

Default scope: records that already exist and are canon/apocrypha or cite a
wiki page, plus (with `expand`) pages they link to whose era overlaps the
scoped eras in data/vocab/eras.yaml (2150-2279). A full-wiki import is not
supported on purpose; ask Arcadia first.
"""
from __future__ import annotations

import _utf8  # noqa: F401  (UTF-8 console on Windows)
import argparse
import re
import sys
from datetime import date
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wiki.client import SITES, WikiClient, page_url  # noqa: E402
from wiki.parse import Page, year_and_stardate  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
REC = ROOT / "data" / "records"
WIKI_DIR = ROOT / "data" / "wiki"
VOCAB = ROOT / "data" / "vocab"
SHORT = {"memory-alpha": "ma", "memory-beta": "mb"}
DEFAULT_STATUS = {"memory-alpha": "canon", "memory-beta": "apocrypha"}
DEFAULT_CONTINUITY = {"memory-alpha": ["prime"], "memory-beta": ["apocrypha-general"]}
TODAY = date.today().isoformat()


def slug(title: str) -> str:
    s = title.lower().replace("'", "").replace("’", "")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def continuity_for(site: str, title: str) -> list[str]:
    t = title.lower()
    if "(kelvin" in t or "(alternate reality)" in t:
        return ["kelvin"]
    if "(mirror" in t:
        return ["mirror"]
    return DEFAULT_CONTINUITY[site]


class _NoAliases(yaml.SafeDumper):
    def ignore_aliases(self, data):
        return True


def refine_type(pt: str, title: str) -> str:
    """Memory Alpha uses its planet sidebar for regions and phenomena too. [Guess] keyword rule."""
    if pt in ("planet", "star-system", "unknown", "region", "phenomenon"):
        if re.search(r"\b(galaxy|zone|expanse|sector|quadrant|space|territory)\b", title, re.I):
            return "region"
        if re.search(r"\b(nebula|barrier|cloud|rift|anomaly|storm|field)\b", title, re.I):
            return "phenomenon"
    return pt


def dump(path: Path, rec: dict, header: str = ""):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = yaml.dump(rec, Dumper=_NoAliases, sort_keys=False, allow_unicode=True, width=110)
    path.write_text(header + text, encoding="utf-8", newline="\n")


# ---------------------------------------------------------------- the library
class Library:
    def __init__(self):
        self.records: dict[str, dict] = {}
        self.paths: dict[str, Path] = {}
        for f in sorted(REC.rglob("*.yaml")):
            r = yaml.safe_load(f.read_text(encoding="utf-8"))
            self.records[r["id"]], self.paths[r["id"]] = r, f
        self.by_name: dict[str, set[str]] = {}
        self.by_wiki: dict[tuple[str, str], str] = {}
        # Hand-kept title map wins over everything (data/vocab/wiki-titles.yaml).
        self.title_map: dict[str, dict[str, str]] = yaml.safe_load((VOCAB / "wiki-titles.yaml").read_text(encoding="utf-8")) or {}
        for rid, m in self.title_map.items():
            for site, t in m.items():
                if t:
                    self.by_wiki[(site, t)] = rid
        for rid, r in self.records.items():
            if r["type"] in ("source", "wiki-import", "ruling", "category", "disambiguation"):
                continue
            for n in [r["title"], *r.get("aliases", [])]:
                self.by_name.setdefault(self.key(n), set()).add(rid)
            cited = [s["source"] for s in r["tags"]["sources"]]
            cited += [s["source"] for f in r.get("facts", []) for s in f.get("tags", {}).get("sources", [])]
            for sid in cited:
                src = self.records.get(sid, {})
                w = src.get("data", {}).get("wiki")
                if w:
                    self.by_wiki.setdefault((w["site"], w["page"]), rid)
        # An earlier import of the same page that found (or created) its record keeps that match.
        for rid, r in self.records.items():
            if r["type"] == "wiki-import" and r["data"].get("target") in self.records:
                self.by_wiki.setdefault((r["data"]["site"], r["data"]["page"]), r["data"]["target"])
        # Redirect titles recorded on earlier imports resolve too.
        for rid, r in self.records.items():
            if r["type"] == "wiki-import" and r["data"].get("target"):
                src = self.records.get(r["data"]["source"], {})
                for t in src.get("data", {}).get("wiki", {}).get("redirects_from", []):
                    self.by_name.setdefault(self.key(t), set()).add(r["data"]["target"])

    @staticmethod
    def key(name: str) -> str:
        return re.sub(r"\s+", " ", name.replace("''", "").replace("_", " ")).strip().casefold()

    def resolve(self, title: str, site: str | None = None, want: tuple[str, ...] = ()) -> str | None:
        if site and (site, title) in self.by_wiki:
            return self.by_wiki[(site, title)]
        ids = sorted(self.by_name.get(self.key(title), ()))
        if want:
            ids = [i for i in ids if self.records[i]["type"] in want]
        return ids[0] if len(ids) == 1 else None

    def match(self, site: str, title: str) -> tuple[str | None, str]:
        if (site, title) in self.by_wiki:
            rid = self.by_wiki[(site, title)]
            how = "wiki-title" if title in self.title_map.get(rid, {}).values() else "source-link"
            return rid, how
        ids = sorted(self.by_name.get(self.key(title), ()))
        if len(ids) == 1:
            how = "title" if self.key(self.records[ids[0]]["title"]) == self.key(title) else "alias"
            return ids[0], how
        return None, "none"

    def scope(self) -> list[tuple[str, dict[str, str]]]:
        """Records in the default scope and the page title to ask each wiki for."""
        out = []
        for rid, r in self.records.items():
            if r["type"] in ("source", "wiki-import", "ruling", "category", "disambiguation", "theory", "mission-brief"):
                continue
            cites_wiki = any(self.records.get(s["source"], {}).get("data", {}).get("kind") == "wiki-page"
                             for s in r["tags"]["sources"])
            if r["tags"]["status"] not in ("canon", "apocrypha") and not cites_wiki:
                continue
            titles = {}
            for site in SITES:
                m = self.title_map.get(rid, {})
                if site in m and m[site] is None:
                    titles[site] = None  # no page on that wiki
                    continue
                t = m.get(site)
                if not t:
                    t = next((k[1] for k, v in self.by_wiki.items() if v == rid and k[0] == site), None)
                titles[site] = t or r["title"]
            out.append((rid, titles))
        return out


# ---------------------------------------------------------------- mapping
class Mapper:
    """Turns one infobox into candidate facts/relations for one record type."""

    def __init__(self, lib: Library, site: str, page: Page, target: str | None):
        self.lib, self.site, self.page, self.target = lib, site, page, target
        self.facts, self.relations, self.used = [], [], set()
        self.p = SHORT[site]

    def refs(self, key: str, want: tuple[str, ...]) -> list[str]:
        return [r for r in (self.lib.resolve(l, self.site, want) for l in self.page.infobox_links.get(key, [])) if r]

    def fact(self, key: str, claim: str, field: str | None = None, value=None):
        f = {"id": f"{self.p}-{key.replace(' ', '-').replace('(', '').replace(')', '')}".lower(),
             "claim": claim, "from": f"infobox:{key}"}
        if field is not None and value not in (None, [], ""):
            f["field"], f["value"] = field, value
        raw = self.page.infobox.get(key)
        if raw:
            f["raw"] = raw[:300]
        if f["id"] not in {x["id"] for x in self.facts}:
            self.facts.append(f)
        self.used.add(key)

    def rel(self, kind: str, target: str, role: str | None = None, note: str | None = None):
        r = {"type": kind, "target": target}
        if role:
            r["role"] = role
        if note:
            r["note"] = note
        if r not in self.relations and target != self.target:
            self.relations.append(r)

    def get(self, *keys) -> tuple[str | None, str]:
        for k in keys:
            if self.page.infobox.get(k):
                return k, self.page.infobox[k]
        return None, ""

    def run(self, rtype: str):
        ib, name = self.page.infobox, self.page.title
        if not ib:
            return
        getattr(self, "map_" + rtype.replace("-", "_"), lambda: None)()
        # Anything with a status/datestatus pair is a dated status line.
        k, v = self.get("status")
        if v and "status" not in self.used:
            when = ib.get("datestatus", "")
            self.fact("status", f"{name}: {v}" + (f" (as of {when})" if when else "") + ".")

    # person ------------------------------------------------------------
    def map_person(self):
        n = self.page.title
        k, v = self.get("species")
        if v:
            sp = self.refs(k, ("species",))
            self.fact(k, f"{n} is {v}.", "/species", sp or None)
        for key, field, verb in (("born", "/born", "was born"), ("died", "/died", "died")):
            if self.page.infobox.get(key):
                d = year_and_stardate(self.page.infobox[key])
                place = [l for l in self.page.infobox_links.get(key, []) if not re.fullmatch(r"\d{4}s?", l)]
                self.fact(key, f"{n} {verb} {self.page.infobox[key]}.", field, d)
                if key == "born" and place:
                    bp = self.lib.resolve(place[0], self.site)
                    if bp:
                        self.fact("birthplace", f"{n} was born in {place[0]}.", "/birthplace", bp)
        k, v = self.get("gender")
        if v:
            self.fact(k, f"{n} is {v}.", "/gender", v)
        k, v = self.get("affiliation")
        if v:
            self.fact(k, f"{n} is affiliated with {v}.", "/affiliations",
                      self.refs(k, ("organization",)) or None)
        k, v = self.get("occupation", "occupation(s)")
        if v:
            self.fact(k, f"{n}'s occupation: {v}.", "/occupation", v)
        k, v = self.get("rank")
        if v:
            self.fact(k, f"{n}'s rank (latest shown on the wiki): {v}.")
        for key, rel, role in (("father", "child-of", "father"), ("mother", "child-of", "mother"),
                               ("parents", "child-of", None), ("sibling", "sibling-of", None),
                               ("sibling(s)", "sibling-of", None), ("spouse", "married", None),
                               ("spouse(s)", "married", None), ("children", "parent-of", None),
                               ("other relatives", "related-to", "relative"), ("relative", "related-to", "relative")):
            if self.page.infobox.get(key):
                self.fact(key, f"{n}, {key}: {self.page.infobox[key]}.")
                for t in self.refs(key, ("person",)):
                    # Keep the wiki's own qualifier ("(betrothed)", "(stepsister)") for review.
                    self.rel(rel, t, role, note=f"wiki {key}: {self.page.infobox[key][:120]}")
        for key, label in (("prevassign", "Previous assignment"), ("assign", "Assignment"),
                           ("finalassign", "Final assignment")):
            if self.page.infobox.get(key):
                self.fact(key, f"{n}, {label.lower()}: {self.page.infobox[key]}.")
                for t in self.refs(key, ("ship", "organization")):
                    self.rel("served-aboard" if t.startswith("ship.") else "assigned-to", t, note=label)

    # species -----------------------------------------------------------
    def map_species(self):
        n = self.page.title
        k, v = self.get("planet", "homeworld")
        if v:
            hw = self.refs(k, ("star-system",))
            self.fact(k, f"The {n} homeworld is {v}.", "/homeworld", hw[0] if hw else None)
        k, v = self.get("classification", "type")
        if v:
            self.fact(k, f"{n}: {v}.", "/classification", v)
        k, v = self.get("quadrant")
        if v:
            self.fact(k, f"{n} space is in the {v}.")

    # ship --------------------------------------------------------------
    def map_ship(self):
        n = self.page.title
        k, v = self.get("registry")
        if v:
            self.fact(k, f"{n}'s registry is {v}.", "/registry", v.replace(" ", ""))
        k, v = self.get("class")
        if v:
            cl = self.refs(k, ("ship-class",))
            self.fact(k, f"{n} is {v}.", "/class", cl[0] if cl else None)
        k, v = self.get("operator", "owner")
        if v:
            op = self.refs(k, ("organization",))
            self.fact(k, f"{n} is operated by {v}.", "/operator", op[0] if op else None)
        k, v = self.get("launched", "commissioned")
        if v:
            self.fact(k, f"{n} was {k} {v}.", "/launched", year_and_stardate(v))
        k, v = self.get("status")
        if v:
            when = self.page.infobox.get("datestatus", "")
            d = year_and_stardate(when)
            val = {"what": v, **({"date": d} if d else {})}
            self.fact(k, f"{n}: {v}" + (f" ({when})" if when else "") + ".",
                      "/fate" if re.search(r"destroy|scuttl|decommission|lost|retire", v, re.I) else None, val)

    def map_ship_class(self):
        k, v = self.get("type", "role")
        if v:
            self.fact(k, f"{self.page.title}: {v}.")

    # organization ------------------------------------------------------
    def map_organization(self):
        n = self.page.title
        k, v = self.get("founded", "active", "established")
        if v:
            self.fact(k, f"{n} was founded {v}.", "/founded", year_and_stardate(v))
        k, v = self.get("headquarters")
        if v:
            self.fact(k, f"{n}'s headquarters: {v}.")
        k, v = self.get("affiliation", "allegiance", "parent")
        if v:
            self.fact(k, f"{n} answers to {v}.")
            for t in self.refs(k, ("organization",)):
                self.rel("subordinate-to", t)

    # star system -------------------------------------------------------
    def map_star_system(self):
        n = self.page.title
        k, v = self.get("aka", "alternate name")
        if v:
            self.fact(k, f"{n} is also called {v}.", "/designations", [s.strip() for s in re.split(r"[;,]", v) if s.strip()])
        k, v = self.get("location")
        if v:
            self.fact(k, f"{n} location: {v}.")

    def map_planet(self):
        n = self.page.title
        k, v = self.get("aka", "alternate name")
        if v:
            self.fact(k, f"{n} is also called {v}.", "/designations", [x.strip() for x in re.split(r"[;,]", v) if x.strip()])
        k, v = self.get("location")
        if v:
            self.fact(k, f"{n} location: {v}.", "/location", v)
        k, v = self.get("class", "classification")
        if v:
            self.fact(k, f"{n}: class {v}.", "/class", v[:60])
        k, v = self.get("species", "native species")
        if v:
            self.fact(k, f"{n} is home to {v}.", "/native_species", self.refs(k, ("species",)) or None)

    def map_region(self):
        n = self.page.title
        k, v = self.get("aka", "alternate name")
        if v:
            self.fact(k, f"{n} is also called {v}.", "/designations", [x.strip() for x in re.split(r"[;,]", v) if x.strip()])
        k, v = self.get("location")
        if v:
            self.fact(k, f"{n} location: {v}.", "/location", v)

    map_phenomenon = map_region


# ---------------------------------------------------------------- conflicts
def get_pointer(data: dict, ptr: str):
    cur = data
    for part in ptr.strip("/").split("/"):
        if not isinstance(cur, dict) or part not in cur:
            return None
        cur = cur[part]
    return cur


def _differs(ours, theirs) -> str | None:
    if isinstance(theirs, dict) and isinstance(ours, dict):
        for k in ("year", "stardate"):
            if k in theirs and k in ours and str(theirs[k]) != str(ours[k]):
                return f"{k}: ours {ours[k]}, wiki {theirs[k]}"
    elif isinstance(theirs, list) and isinstance(ours, list):
        ours_ids = {o["ref"] if isinstance(o, dict) else o for o in ours}
        extra = [t for t in theirs if (t["ref"] if isinstance(t, dict) else t) not in ours_ids]
        if extra:
            return f"wiki adds {', '.join(map(str, extra))}"
    elif isinstance(theirs, str) and isinstance(ours, str) and theirs.casefold() != ours.casefold():
        return f"ours '{ours}', wiki '{theirs}'"
    elif isinstance(theirs, str) and isinstance(ours, dict) and ours.get("ref", "") != theirs:
        return f"ours {ours.get('ref')}, wiki {theirs}"
    return None


def conflicts_for(lib: Library, target: str | None, facts: list[dict]) -> list[dict]:
    """Step 2 of the queue: where a candidate disagrees with the record's data or any of its facts."""
    if not target:
        return []
    rec = lib.records[target]
    out = []
    for f in facts:
        if "field" not in f:
            continue
        if any(x.get("field") == f["field"] and x.get("value") == f["value"] for x in rec.get("facts", [])):
            continue  # already recorded as its own fact (e.g. the apocrypha value beside the canon one)
        ours = get_pointer(rec.get("data", {}), f["field"])
        if ours is not None:
            note = _differs(ours, f["value"])
            if note:
                out.append({"field": f["field"], "ours": ours, "theirs": f["value"], "note": f"{f['id']} vs record data: {note}"})
        for x in rec.get("facts", []):
            # Only facts from our side (Carrington, rulings, theories) count: canon vs apocrypha
            # differences are already visible as separate wiki facts.
            if x.get("tags", {}).get("status", rec["tags"]["status"]) in ("canon", "apocrypha"):
                continue
            if x.get("field") == f["field"] and "value" in x and x["value"] is not None:
                note = _differs(x["value"], f["value"])
                if note:
                    cont = ", ".join(x.get("tags", {}).get("continuity", rec["tags"]["continuity"]))
                    ruled = x.get("tags", {}).get("ruling")
                    if ruled:
                        note += f"; already ruled in {ruled}, nothing to decide"
                    out.append({"field": f["field"], "ours": x["value"], "theirs": f["value"],
                                "existing_fact": f"{target}#{x['id']}",
                                "note": f"{f['id']} vs fact {x['id']} ({x.get('tags', {}).get('status', rec['tags']['status'])}, {cont}): {note}"})
    return out


# ---------------------------------------------------------------- writing
def licence_for(site: str) -> dict:
    lic = yaml.safe_load((VOCAB / "wiki-licences.yaml").read_text(encoding="utf-8"))[site]
    return {"name": lic["name"], "url": lic["url"], "terms": lic["terms"], "verified": lic["verified"],
            "verified_from": re.sub(r"\s+", " ", lic["verified_from"]).strip()}


def import_page(lib: Library, site: str, info: dict, target: str | None, how: str, *, dry: bool = False) -> dict:
    title, rev = info["title"], info["revision"]
    revid, text = rev["revid"], rev["slots"]["main"]["content"]
    s = slug(title)
    page = Page(title, text)
    cont = continuity_for(site, title)
    status = DEFAULT_STATUS[site]
    src_id = f"source.{site}-{s}"
    wiki_path = f"data/wiki/{site}/{s}.wiki"
    url = page_url(site, title)
    lic = licence_for(site)
    attribution = f"{SITES[site]['name']} ({url.split('/wiki/')[0].split('//')[1]}), page \"{title}\", revision {revid}"
    is_disambig = "disambiguation" in info["pageprops"]  # API page prop; hatnote templates mislead

    # 1. Wikitext, verbatim, with an attribution header (an HTML comment, so it stays valid wikitext).
    header = (f"<!-- {attribution}. {url}?oldid={revid}\n"
              f"     Licence: {lic['name']} ({', '.join(lic['terms'])}). Private to the group; never publish.\n"
              f"     Imported {TODAY} by tools/import_wiki.py. Do not edit: re-import instead. -->\n")
    # 2. Source record (update in place if it already exists, keeping its id and any notes).
    existing = lib.records.get(src_id)
    src = existing or {"id": src_id, "type": "source", "title": f"{SITES[site]['name']}: {title}",
                       "tags": {"status": status, "sources": [{"source": src_id}], "continuity": cont,
                                "date_range": {}, "visibility": {"level": "players"}},
                       "data": {"kind": "wiki-page"}}
    src["data"].update({
        "kind": "wiki-page",
        "wiki": {"site": site, "page": title, "url": url, "revision_id": revid, "retrieved": TODAY,
                 "pageid": info["pageid"], "timestamp": rev["timestamp"],
                 "categories": info["categories"], "redirects_from": sorted(set(info["redirects"])),
                 **({"disambiguation": True} if is_disambig else {}),
                 **({"infobox": {"template": page.infobox_template, "fields": page.infobox}} if page.infobox else {}),
                 "sections": page.sections},
        "licence": {**lic, "attribution": attribution},
        "handling": "attribution-required",
        "default_status": status,
        "path": wiki_path,
    })
    src["tags"]["sources"] = [{"source": src_id, "revision_id": revid}]

    # 3. Candidate facts.
    tgt_type = lib.records[target]["type"] if target else None
    rtype = tgt_type or (refine_type(page.infobox_type, title) if page.infobox_type else None)
    mapper = Mapper(lib, site, page, target)
    if rtype:
        mapper.run(rtype)
    if tgt_type:
        # Drop fields the target's schema doesn't have (e.g. a 'person' page mapped onto an award).
        import json
        props = json.loads((ROOT / "schema/entities" / f"{tgt_type}.schema.json").read_text(encoding="utf-8"))["properties"]["data"]["properties"]
        for f in mapper.facts:
            if "field" in f and f["field"].split("/")[1] not in props:
                f.pop("field"), f.pop("value", None)
    era = page.era(info["categories"])
    resolved, unresolved = [], []
    for l in page.links:
        r = lib.resolve(l, site)
        (resolved if r else unresolved).append(r or l)
    resolved = sorted(set(resolved) - {target})
    unresolved = [u for u in unresolved if not re.fullmatch(r"\d{1,4}s?( BCE)?|\d+(st|nd|rd|th) century", u)]
    cats = []  # category.* records whose `wiki` list names one of this page's wiki categories
    for cid, crec in lib.records.items():
        if crec["type"] == "category":
            names = {w["name"] for w in crec["data"].get("wiki", []) if w["site"] == site}
            if names & set(info["categories"]):
                cats.append(cid)

    imp_id = f"import.{site}-{s}"
    imp = {"id": imp_id, "type": "wiki-import", "title": f"{SITES[site]['name']} import: {title}",
           "summary": f"Candidate facts from {SITES[site]['name']} \"{title}\" (revision {revid}), "
                      f"{'matched to ' + target if target else 'no matching record yet'}.",
           "tags": {"status": status, "sources": [{"source": src_id, "revision_id": revid}],
                    "continuity": cont, "date_range": {}, "visibility": {"level": "players"}},
           "data": {"site": site, "page": title, "revision_id": revid, "source": src_id,
                    "match": how, "state": "pending"}}
    d = imp["data"]
    if target:
        d["target"] = target
    else:
        pt = refine_type(page.infobox_type or "unknown", title)
        d["proposed_type"] = pt
        prefix = {"person": "person", "species": "species", "ship": "ship", "ship-class": "class",
                  "organization": "org", "star-system": "system", "planet": "planet", "event": "event",
                  "region": "region", "phenomenon": "phenomenon"}.get(pt)
        if prefix:
            d["proposed_id"] = f"{prefix}.{s}"
    if era:
        d["era"] = {"from": era[0], "to": era[1]}
    aliases = sorted({r for r in info["redirects"]} - {title})
    if aliases:
        d["aliases"] = aliases[:40]
    if cats:
        d["categories"] = sorted(set(cats))
    if mapper.facts:
        d["candidate_facts"] = mapper.facts
    if mapper.relations:
        d["candidate_relations"] = mapper.relations
    d["links"] = {"resolved": resolved, "unresolved": unresolved[:200]}
    conf = conflicts_for(lib, target, mapper.facts)
    if conf:
        d["conflicts"] = conf
    if is_disambig:
        d["review_notes"] = "Wiki disambiguation page: make a disambig.* record rather than merging."
    # Re-import: keep review state. A merged import at a new revision needs another look.
    prev = lib.records.get(imp_id)
    if prev and prev["data"]["state"] != "pending":
        same_rev = prev["data"]["revision_id"] == revid
        d["state"] = prev["data"]["state"] if same_rev else "partly-merged"
        if prev["data"].get("review_notes"):
            d["review_notes"] = prev["data"]["review_notes"]
        if not same_rev:
            d["review_notes"] = (d.get("review_notes", "") + f" Re-imported at revision {revid} "
                                 f"(was {prev['data']['revision_id']}): check what changed.").strip()

    if not dry:
        (WIKI_DIR / site).mkdir(parents=True, exist_ok=True)
        (ROOT / wiki_path).write_text(header + text, encoding="utf-8", newline="\n")
        dump(REC / "source" / f"{src_id}.yaml", src)
        dump(REC / "wiki-import" / f"{imp_id}.yaml", imp,
             f"# Generated by tools/import_wiki.py from {url}?oldid={revid}\n"
             f"# Edit only data.state and data.review_notes; re-import to refresh.\n")
    return imp


# ---------------------------------------------------------------- commands
def eras_in_scope() -> tuple[int, int]:
    eras = [e for e in yaml.safe_load((VOCAB / "eras.yaml").read_text(encoding="utf-8")) if e.get("scope")]
    return min(e["from"] for e in eras), max(e["to"] for e in eras)


def run(args, lib: Library, jobs: dict[str, list[tuple[str | None, str]]]):
    report = []
    for site, items in jobs.items():
        if not items:
            continue
        client = WikiClient(site, min_interval=args.interval)
        pages = client.pages([t for _, t in items])
        done = set()
        for rid, title in items:
            info = pages.get(title)
            if not info or "revision" not in info:
                report.append((site, title, rid, "not found"))
                continue
            if info["title"] in done:  # two requested titles redirect to the same page
                continue
            done.add(info["title"])
            target, how = lib.match(site, info["title"])
            if rid and target != rid:
                target, how = rid, "title"  # asked for by record id; the wiki title came from the record
            imp = import_page(lib, site, info, target, how, dry=args.dry_run)
            d = imp["data"]
            report.append((site, info["title"], target or d.get("proposed_id", "-"),
                           f"rev {d['revision_id']}, {len(d.get('candidate_facts', []))} facts, "
                           f"{len(d.get('candidate_relations', []))} relations, {len(d.get('conflicts', []))} conflicts, "
                           f"{len(d['links']['unresolved'])} new links"))
        print(f"[{site}] {client.requests} API requests")
    for r in report:
        print("  " + " | ".join(map(str, r)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["plan", "run", "expand"])
    ap.add_argument("--site", choices=list(SITES), action="append", help="default: both")
    ap.add_argument("--only", help="comma-separated record ids")
    ap.add_argument("--pages", help="'|'-separated wiki titles (for pages with no record yet)")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--interval", type=float, default=1.5, help="seconds between requests (min 1.0)")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    args.interval = max(args.interval, 1.0)
    sites = args.site or list(SITES)
    lib = Library()

    if args.command == "expand":
        lo, hi = eras_in_scope()
        seen = {(r["data"]["site"], r["data"]["page"]) for r in lib.records.values() if r["type"] == "wiki-import"}
        jobs = {}
        for site in sites:
            counts: dict[str, int] = {}
            for r in lib.records.values():
                if r["type"] == "wiki-import" and r["data"]["site"] == site:
                    for u in r["data"]["links"]["unresolved"]:
                        counts[u] = counts.get(u, 0) + 1
            ranked = [t for t, _ in sorted(counts.items(), key=lambda kv: -kv[1]) if (site, t) not in seen]
            jobs[site] = [(None, t) for t in ranked[: (args.limit or 20) * 3]]
        # Era filter needs the page text: fetch, then keep only in-scope pages, up to --limit.
        for site, items in jobs.items():
            client = WikiClient(site, min_interval=args.interval)
            pages = client.pages([t for _, t in items])
            kept = []
            for _, t in items:
                info = pages.get(t)
                if not info or "revision" not in info:
                    continue
                pg = Page(info["title"], info["revision"]["slots"]["main"]["content"])
                era = pg.era(info["categories"])
                # Only entity pages (with a known infobox) in the scoped eras; skips concept
                # pages like "Captain" that every article links to.
                if pg.infobox_type and era and era[1] >= lo and era[0] <= hi:
                    kept.append((None, t))
            jobs[site] = kept[: args.limit or 20]
        return run(args, lib, jobs)

    if args.pages:
        titles = [t.strip() for t in args.pages.split("|") if t.strip()]
        return run(args, lib, {site: [(None, t) for t in titles] for site in sites})

    scope = lib.scope()
    if args.only:
        want = {x.strip() for x in args.only.split(",")}
        scope = [s for s in scope if s[0] in want] + [(rid, {site: lib.title_map.get(rid, {}).get(site) or lib.records[rid]["title"] for site in SITES})
                                                     for rid in want - {s[0] for s in scope} if rid in lib.records]
    if args.limit:
        scope = scope[: args.limit]
    if args.command == "plan":
        lo, hi = eras_in_scope()
        print(f"Default scope: {len(scope)} records x {len(sites)} wikis (era filter for expand: {lo}-{hi})")
        for rid, titles in scope:
            print(f"  {rid:45} " + " | ".join(f"{SHORT[s]}: {titles[s] or '(none)'}" for s in sites))
        return
    run(args, lib, {site: [(rid, titles[site]) for rid, titles in scope if titles[site]] for site in sites})


if __name__ == "__main__":
    main()
