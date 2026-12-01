"""Read the parts of a wiki page that tie it to the rest of the library:
infobox, outgoing links, section headings, years mentioned, disambiguation hints."""
from __future__ import annotations

import re
from collections import Counter

import mwparserfromhell as mwp

# Infobox templates, normalised name -> our record type. MA uses "sidebar *";
# MB uses assorted names. Anything else is ignored.
INFOBOXES = {
    "sidebar individual": "person", "characterbox": "person",
    "sidebar species": "species", "species": "species",
    "sidebar starship": "ship", "starship": "ship",
    "sidebar starship class": "ship-class", "starship class": "ship-class", "sidebar class": "ship-class",
    "sidebar organization": "organization", "armed force": "organization", "organization": "organization",
    "sidebar star system": "star-system", "star": "star-system", "starsystem": "star-system",
    "sidebar government": "organization", "sidebar planet": "planet", "planetinfobox": "planet",
    "sidebar episode": "episode", "sidebar event": "event", "sidebar conflict": "event",
}
SKIP_NS = ("file:", "image:", "category:", "w:", "wikipedia:", "mb:", "ma:", "wikia:", "fandom:",
           "memoryalpha:", "memorybeta:", "help:", "template:", "user:", "media:")
YEAR_RE = re.compile(r"\b(2[01-4]\d\d)\b")
STARDATE_RE = re.compile(r"\b(\d{4,5}\.\d)\b")


def _norm(name) -> str:
    return re.sub(r"[\s_]+", " ", str(name)).strip().lower()


def _template_link(t) -> str | None:
    """Link targets of the ship/class templates both wikis use instead of [[...]]."""
    n = _norm(t.name)
    args = [str(p.value).strip() for p in t.params if not p.showkey]
    if n in ("uss", "iss", "ikc", "irw", "ss", "nx") and args:
        prefix = n.upper()
        return f"{prefix} {args[0]}" + (f" ({args[1]})" if len(args) > 1 and args[1] else "")
    if n == "class" and args:
        return f"{args[0]} class"
    if n == "federation":
        return "United Federation of Planets"
    return None


def links_in(code) -> list[str]:
    out = []
    for wl in code.filter_wikilinks():
        t = str(wl.title).strip().split("#")[0]
        if t and not t.lower().startswith(SKIP_NS):
            out.append(t[0].upper() + t[1:])
    for t in code.filter_templates():
        lt = _template_link(t)
        if lt:
            out.append(lt)
    seen, uniq = set(), []
    for t in out:
        if t.casefold() not in seen:
            seen.add(t.casefold())
            uniq.append(t)
    return uniq


def plain(code) -> str:
    """Field value as short plain text: templates like {{USS|...}} rendered as names, markup dropped."""
    code = mwp.parse(re.sub(r"<br\s*/?>", "; ", str(code), flags=re.I))
    for t in code.filter_templates(recursive=False):
        lt = _template_link(t)
        name = _norm(t.name)
        if lt:
            code.replace(t, lt)
        elif name in ("small", "bsmall", "unbulleted list", "plainlist", "nowrap"):
            code.replace(t, " ".join(str(p.value) for p in t.params if not p.showkey))
        else:
            try:
                code.remove(t)
            except ValueError:
                pass
    text = code.strip_code(normalize=True, collapse=True)
    text = re.sub(r"<br\s*/?>", "; ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", "", text)
    text = re.sub(r"\s+", " ", text).replace("'''", "").replace("''", "")
    text = re.sub(r"\s*[,;]\s*;\s*", "; ", text)
    return text.strip(" ;,")


class Page:
    def __init__(self, title: str, wikitext: str):
        self.title, self.text = title, wikitext
        self.code = mwp.parse(wikitext)
        self.infobox_template, self.infobox_type, self.infobox, self.infobox_links = None, None, {}, {}
        # Top level first; some pages' italics confuse the parser into nesting the infobox.
        candidates = list(self.code.filter_templates(recursive=False)) + list(self.code.filter_templates(recursive=True))
        for t in candidates:
            n = _norm(t.name)
            if n in INFOBOXES and len(t.params) >= 3:
                self.infobox_template, self.infobox_type = str(t.name).strip(), INFOBOXES[n]
                for p in t.params:
                    k = _norm(p.name)
                    if k.startswith(("image", "caption", "altimage", "altcaption", "logo", "emblem")) or not str(p.value).strip():
                        continue
                    self.infobox[k] = plain(p.value)[:300]
                    self.infobox_links[k] = links_in(p.value)
                break
        self.sections = [plain(h.title) for h in self.code.filter_headings()]
        self.links = links_in(self.code)
        # The API's pageprops.disambiguation is the main signal; this catches pages without it.
        self.is_disambig = any(_norm(t.name) in ("disambiguation", "disambig")
                               for t in self.code.filter_templates(recursive=False))

    def year_links(self) -> list[int]:
        return [int(m) for m in (YEAR_RE.fullmatch(l) and l for l in self.links) if m]

    def era(self, categories: list[str]) -> tuple[int, int] | None:
        """[Guess] heuristic: years from the infobox and year categories, widened by the
        middle 80% of year links in the text."""
        years = []
        for k in ("born", "died", "datestatus", "founded", "launched", "active", "commissioned"):
            years += [int(y) for y in YEAR_RE.findall(self.infobox.get(k, ""))]
        for c in categories:
            m = re.match(r"^(2[01-4]\d\d) (births|deaths|establishments|disestablishments)$", c)
            if m:
                years.append(int(m.group(1)))
        yl = sorted(y for y in self.year_links())
        if len(yl) >= 3:
            years += [yl[len(yl) // 10], yl[(len(yl) * 9) // 10]]
        elif not years:
            years = yl
        return (min(years), max(years)) if years else None


def year_and_stardate(s: str) -> dict | None:
    """'2265 (Stardate 1313.7), Delta Vega' -> {year: 2265, stardate: '1313.7'}"""
    if not s:
        return None
    d = {}
    sd = STARDATE_RE.search(s)
    rest = s.replace(sd.group(1), " ") if sd else s
    y = YEAR_RE.search(rest)
    if y:
        d["year"] = int(y.group(1))
    if sd:
        d["stardate"] = sd.group(1)
    if not d:
        return None
    if re.search(r"\b(c\.|circa|approx|ca\.)", s, re.I) or (y and re.search(re.escape(y.group(1)) + r"s\b", rest)):
        d["approximate"] = True
    return d


def counts(values) -> Counter:
    return Counter(values)
