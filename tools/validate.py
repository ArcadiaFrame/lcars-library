#!/usr/bin/env python3
"""Validate every record in data/records against the JSON Schemas, then run
cross-record checks that a schema alone can't express.

Usage:
    python tools/validate.py            # validate data/records
    python tools/validate.py --selftest # also prove every file in tests/invalid fails

Exit code 0 = all good. Warnings never fail the run.
"""
from __future__ import annotations

import _utf8  # noqa: F401  (UTF-8 console on Windows)
import argparse
import json
import re
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_DIR = ROOT / "schema"
RECORDS_DIR = ROOT / "data" / "records"


def workspace_dir() -> Path:
    """The GM workspace (spec 10): campaign/ in this repo, or LCARS_WORKSPACE."""
    import os
    return Path(os.environ["LCARS_WORKSPACE"]).resolve() if os.environ.get("LCARS_WORKSPACE") else ROOT / "campaign"


def record_roots() -> list[Path]:
    """Library records first, then the workspace's (they share one id space)."""
    return [RECORDS_DIR, workspace_dir() / "records"]


def media_dir_for(record_path: Path) -> Path:
    """data/media for library records, <workspace>/media for workspace records."""
    for root in record_roots():
        if Path(record_path).resolve().is_relative_to(root.resolve()):
            return root.parent / "media"
    return RECORDS_DIR.parent / "media"


def record_files() -> list[Path]:
    return [f for root in record_roots() if root.exists() for f in sorted(root.rglob("*.yaml"))]


def relpath(path: Path) -> str:
    """Path for messages: relative to the repo when inside it."""
    path = Path(path).resolve()
    return path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.as_posix()
VOCAB_DIR = ROOT / "data" / "vocab"
INVALID_DIR = ROOT / "tests" / "invalid"

# id prefix -> record type, for types that have a schema in Phase 0.
PREFIX_TO_TYPE = {
    "person": "person", "species": "species", "ship": "ship", "system": "star-system",
    "org": "organization", "class": "ship-class",
    "event": "event", "mission": "mission-brief", "theory": "theory",
    "publication": "publication", "award": "award", "source": "source", "ruling": "ruling",
    "category": "category", "disambig": "disambiguation", "import": "wiki-import",
    "planet": "planet", "region": "region", "phenomenon": "phenomenon",
    # GM workspace types (spec 10)
    "note": "note", "session": "session", "quest": "quest", "site": "site",
}
# Prefixes reserved for entity types that get schemas in later phases (spec §5.1).
# References to these may dangle for now: they become stubs, reported as warnings.
FUTURE_PREFIXES = {
    "family", "station", "registry", "era",
    "timeline", "episode", "work", "chapter", "tech", "language",
    "assignment",
}
ALL_PREFIXES = set(PREFIX_TO_TYPE) | FUTURE_PREFIXES
REF_RE = re.compile(r"^(%s)\.[a-z0-9][a-z0-9-]*(#[a-z0-9][a-z0-9-]*)?$" % "|".join(sorted(ALL_PREFIXES)))
# Picture file names ("system.png") look like ids; they are never references.
FILE_LOC_RE = re.compile(r"/images/\d+/file$")
NEEDS_RULING = {"adopted", "adapted", "not-in-carrington"}


def load_registry() -> tuple[Registry, dict[str, dict]]:
    resources, entities = [], {}
    for path in sorted(SCHEMA_DIR.rglob("*.schema.json")):
        schema = json.loads(path.read_text(encoding="utf-8"))
        resources.append((schema["$id"], Resource.from_contents(schema)))
        if path.parent.name == "entities":
            entities[path.name.removesuffix(".schema.json")] = schema
    return Registry().with_resources(resources), entities


# libyaml's loader is ~10x faster (PyYAML wheels ship it, Windows included); same results.
YAML_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def load_yaml(path: Path):
    with path.open(encoding="utf-8") as f:
        return yaml.load(f, Loader=YAML_LOADER)


def walk_strings(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from walk_strings(v, f"{path}/{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk_strings(v, f"{path}/{i}")
    elif isinstance(node, str):
        yield path, node


def walk_tags(node, path=""):
    """Yield (path, tags) for the record's tags and every nested partial tags block."""
    if isinstance(node, dict):
        if isinstance(node.get("tags"), dict):
            yield f"{path}/tags", node["tags"]
        for k, v in node.items():
            if k != "tags":
                yield from walk_tags(v, f"{path}/{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk_tags(v, f"{path}/{i}")


class Report:
    def __init__(self):
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, where, msg):
        self.errors.append(f"{where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"{where}: {msg}")


def validate_files(files: list[Path], registry, entities, continuities, report: Report, *, crosscheck=True):
    validators = {
        name: Draft202012Validator(schema, registry=registry, format_checker=FormatChecker())
        for name, schema in entities.items()
    }
    records: dict[str, tuple[Path, dict]] = {}

    # Pass 1: schema validation.
    for path in files:
        rel = relpath(path)
        try:
            rec = load_yaml(path)
        except yaml.YAMLError as e:
            report.error(rel, f"YAML parse error: {e}")
            continue
        if not isinstance(rec, dict) or "type" not in rec:
            report.error(rel, "not a record (missing 'type')")
            continue
        v = validators.get(rec["type"])
        if v is None:
            report.error(rel, f"unknown type '{rec['type']}' (known: {', '.join(sorted(validators))})")
            continue
        errs = sorted(v.iter_errors(rec), key=lambda e: list(e.absolute_path))
        # When the shared base fails, unevaluatedProperties also lists every base
        # field as "unexpected". That is noise: show the real errors first, and the
        # unevaluated ones only when nothing else is wrong.
        if any(e.validator != "unevaluatedProperties" for e in errs):
            errs = [e for e in errs if e.validator != "unevaluatedProperties"]
        for e in errs:
            loc = "/" + "/".join(str(p) for p in e.absolute_path)
            report.error(rel, f"{loc}: {e.message}")
        if errs:
            continue
        rid = rec["id"]
        if path.stem != rid:
            report.error(rel, f"file name must be '{rid}.yaml'")
        if rid in records:
            report.error(rel, f"duplicate id '{rid}' (also in {relpath(records[rid][0])})")
        records[rid] = (path, rec)

    if not crosscheck:
        return records

    # Pass 2: cross-record checks.
    for rid, (path, rec) in records.items():
        rel = relpath(path)
        fact_ids = [f["id"] for f in rec.get("facts", [])]
        for dup in {x for x in fact_ids if fact_ids.count(x) > 1}:
            report.error(rel, f"duplicate fact id '{dup}'")

        # Images live in media/<record id>/ beside the records folder they belong to (spec 10).
        for i, img in enumerate(rec.get("images", [])):
            if not (media_dir_for(path) / rid / img["file"]).exists():
                report.error(rel, f"/images/{i}: missing file media/{rid}/{img['file']}")

        # Every string that looks like a record id must resolve.
        for loc, s in walk_strings(rec):
            # proposed_id names a record that doesn't exist yet, by design.
            if loc in ("/id", "/data/proposed_id") or FILE_LOC_RE.search(loc) or not REF_RE.match(s):
                continue
            target, _, fact = s.partition("#")
            prefix = target.split(".", 1)[0]
            if target not in records:
                if prefix in FUTURE_PREFIXES:
                    report.warn(rel, f"{loc}: '{target}' is a stub (type '{prefix}' gets a schema in a later phase)")
                else:
                    report.error(rel, f"{loc}: reference to missing record '{target}'")
            elif fact and fact not in [f["id"] for f in records[target][1].get("facts", [])]:
                report.error(rel, f"{loc}: '{target}' has no fact '{fact}'")
            elif loc.endswith("/source") or "/sources/" in loc:
                if prefix != "source":
                    report.error(rel, f"{loc}: '{s}' must be a source.* record")

        for loc, tags in walk_tags(rec):
            for c in tags.get("continuity", []):
                if c not in continuities:
                    report.error(rel, f"{loc}/continuity: unknown continuity '{c}' (see data/vocab/continuities.yaml)")
            ruling = tags.get("ruling")
            if tags.get("status") in NEEDS_RULING and ruling in records:
                subjects = records[ruling][1]["data"]["subjects"]
                if not any(sub == rid or sub.startswith(rid + "#") for sub in subjects):
                    report.error(rel, f"{loc}/ruling: {ruling} does not list {rid} among its subjects")
            if ruling and not ruling.startswith("ruling."):
                report.error(rel, f"{loc}/ruling: '{ruling}' is not a ruling.* record")
            for ch in tags.get("visibility", {}).get("characters", []):
                if not ch.startswith("person."):
                    report.error(rel, f"{loc}/visibility: '{ch}' is not a person.* record")
            for sref in tags.get("sources", []):
                src = records.get(sref["source"])
                if src and src[1]["data"].get("kind") == "wiki-page" and "revision_id" not in sref \
                        and src[1]["data"].get("wiki", {}).get("revision_id") is None:
                    report.warn(rel, f"{loc}: wiki source {sref['source']} has no revision_id yet")

        # A fact's field pointer must start at a real data property.
        data_props = entities[rec["type"]]["properties"]["data"]["properties"]
        for f in rec.get("facts", []):
            if "field" in f:
                top = f["field"].split("/")[1]
                if top not in data_props:
                    report.error(rel, f"/facts/{f['id']}/field: '{top}' is not a {rec['type']} data field")

        # Categories must be category.* records; nesting must not loop.
        for c in rec.get("categories", []) + rec["data"].get("parents", []) if rec["type"] == "category" else rec.get("categories", []):
            if c in records and records[c][1]["type"] != "category":
                report.error(rel, f"categories: '{c}' is not a category record")
        if rec["type"] == "category":
            seen, todo = set(), list(rec["data"].get("parents", []))
            while todo:
                c = todo.pop()
                if c == rid:
                    report.error(rel, "/data/parents: category nesting loops back to itself")
                    break
                if c in seen or c not in records:
                    continue
                seen.add(c)
                todo += records[c][1]["data"].get("parents", [])

        # Wiki imports: the source must be the wiki page they claim to be, at the same revision.
        if rec["type"] == "wiki-import":
            src = records.get(rec["data"]["source"])
            if src:
                w = src[1]["data"].get("wiki", {})
                if w.get("site") != rec["data"]["site"] or w.get("page") != rec["data"]["page"]:
                    report.error(rel, f"/data/source: {rec['data']['source']} is not {rec['data']['site']} page '{rec['data']['page']}'")
                elif w.get("revision_id") is not None and w["revision_id"] != rec["data"]["revision_id"]:
                    report.warn(rel, f"revision {rec['data']['revision_id']} is older than the source's {w['revision_id']}: re-import")

        # Sources that point at a file in the repo must point at a real one.
        if rec["type"] == "source" and rec["data"].get("path", "").startswith(("archive/", "data/wiki/")):
            if not (ROOT / rec["data"]["path"]).exists():
                report.error(rel, f"/data/path: {rec['data']['path']} does not exist")

        # Rulings: every subject must exist; record status should agree with the decision.
        if rec["type"] == "ruling":
            for sub in rec["data"]["subjects"]:
                if sub.split("#")[0] not in records:
                    report.error(rel, f"subject '{sub}' does not exist")

        if rec.get("placeholder"):
            report.warn(rel, "placeholder record: sample or guessed content, check before use")

    return records


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true", help="also check that tests/invalid/* are rejected")
    ap.add_argument("-q", "--quiet", action="store_true", help="hide warnings")
    args = ap.parse_args()

    registry, entities = load_registry()
    continuities = {c["id"] for c in load_yaml(VOCAB_DIR / "continuities.yaml")}

    report = Report()
    files = record_files()
    records = validate_files(files, registry, entities, continuities, report)

    if not args.quiet:
        for w in report.warnings:
            print(f"warn  {w}")
    for e in report.errors:
        print(f"ERROR {e}")
    ok = not report.errors
    print(f"\n{len(files)} records, {len(records)} schema-valid, {len(report.errors)} errors, {len(report.warnings)} warnings")

    if args.selftest:
        print("\nSelf-test: each file in tests/invalid must be rejected")
        valid_paths = [p for p, _ in records.values()]
        for bad in sorted(INVALID_DIR.glob("*.yaml")):
            r = Report()
            # Validate the bad file alongside the good records, so cross-record checks can fire.
            validate_files(valid_paths + [bad], registry, entities, continuities, r)
            hits = [e for e in r.errors if e.startswith(relpath(bad))]
            expect = (bad.read_text(encoding="utf-8").splitlines() or [""])[0].removeprefix("# expect:").strip()
            matched = bool(hits) and (not expect or any(expect in h for h in hits))
            print(f"  {'pass' if matched else 'FAIL'}  {bad.name}: {hits[0] if hits else 'accepted (should have been rejected)'}")
            ok &= matched

    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
