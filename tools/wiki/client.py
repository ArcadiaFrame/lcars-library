"""Polite MediaWiki API client for Memory Alpha and Memory Beta.

- One request at a time, at least `min_interval` seconds apart (default 1.5 s).
- Sends maxlag=5 and backs off on maxlag, 429 and 5xx (honouring Retry-After).
- Caches every response under .cache/wiki/ (git-ignored), keyed by request and day,
  so re-running an import the same day makes no requests. The imported text
  itself is kept in data/wiki/ with its revision id.
- Only the API is used (Fandom refuses scripted fetches of the HTML pages).
"""
from __future__ import annotations

import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

SITES = {
    "memory-alpha": {"api": "https://memory-alpha.fandom.com/api.php",
                     "base": "https://memory-alpha.fandom.com/wiki/", "name": "Memory Alpha"},
    "memory-beta": {"api": "https://memory-beta.fandom.com/api.php",
                    "base": "https://memory-beta.fandom.com/wiki/", "name": "Memory Beta"},
}
# Generic client name on purpose: no personal details go to outside services.
USER_AGENT = "lcars-library-importer/0.1 (private non-commercial library; low request rate)"
ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / ".cache" / "wiki"


def page_url(site: str, title: str) -> str:
    return SITES[site]["base"] + urllib.parse.quote(title.replace(" ", "_"), safe="/:'(),!")


class WikiClient:
    def __init__(self, site: str, min_interval: float = 1.5, max_retries: int = 5, offline: bool = False):
        self.site, self.api = site, SITES[site]["api"]
        self.min_interval, self.max_retries, self.offline = min_interval, max_retries, offline
        self._last = 0.0
        self.requests = 0
        (CACHE / site).mkdir(parents=True, exist_ok=True)

    # -- low level -------------------------------------------------------
    def _cache_path(self, params: dict, daily: bool) -> Path:
        key = json.dumps(params, sort_keys=True) + (date.today().isoformat() if daily else "")
        return CACHE / self.site / (hashlib.sha256(key.encode()).hexdigest()[:24] + ".json")

    def get(self, params: dict, *, daily: bool = True) -> dict:
        params = {**params, "format": "json", "formatversion": "2"}
        cp = self._cache_path(params, daily)
        if cp.exists():
            return json.loads(cp.read_text(encoding="utf-8"))
        if self.offline:
            raise RuntimeError(f"offline and not cached: {params}")
        url = self.api + "?" + urllib.parse.urlencode({**params, "maxlag": "5"})
        for attempt in range(self.max_retries):
            wait = self.min_interval - (time.monotonic() - self._last)
            if wait > 0:
                time.sleep(wait)
            self._last = time.monotonic()
            self.requests += 1
            try:
                req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Encoding": "identity"})
                with urllib.request.urlopen(req, timeout=60) as r:
                    body = json.loads(r.read().decode())
            except urllib.error.HTTPError as e:
                if e.code in (429, 500, 502, 503, 504):
                    time.sleep(float(e.headers.get("Retry-After") or 2 ** (attempt + 2)))
                    continue
                raise
            except (urllib.error.URLError, TimeoutError):
                time.sleep(2 ** (attempt + 2))
                continue
            if body.get("error", {}).get("code") == "maxlag":
                time.sleep(5 * (attempt + 1))
                continue
            if "error" in body:
                raise RuntimeError(f"{self.site} API error: {body['error']}")
            cp.write_text(json.dumps(body), encoding="utf-8", newline="\n")
            return body
        raise RuntimeError(f"{self.site}: gave up after {self.max_retries} tries: {params}")

    def query_all(self, params: dict, *, daily: bool = True):
        """Yield each 'query' block, following 'continue' tokens."""
        cont: dict = {}
        while True:
            body = self.get({**params, **cont}, daily=daily)
            yield body.get("query", {})
            if "continue" not in body:
                return
            cont = body["continue"]

    # -- high level ------------------------------------------------------
    def siteinfo(self) -> dict:
        return self.get({"action": "query", "meta": "siteinfo", "siprop": "general|rightsinfo"})["query"]

    def pages(self, titles: list[str]) -> dict[str, dict]:
        """Latest revision, categories, redirects-in and page props for up to 50 titles at once.
        Returns {requested title: page dict or None}, following redirects."""
        out: dict[str, dict] = {}
        for i in range(0, len(titles), 50):
            batch = titles[i:i + 50]
            merged: dict[int, dict] = {}
            norm: dict[str, str] = {}
            missing: set[str] = set()
            params = {"action": "query", "titles": "|".join(batch), "redirects": "1",
                      "prop": "revisions|categories|redirects|pageprops|info",
                      "rvprop": "ids|timestamp|content", "rvslots": "main",
                      "cllimit": "max", "clshow": "!hidden", "rdlimit": "max", "rdnamespace": "0",
                      "ppprop": "disambiguation|defaultsort"}
            for q in self.query_all(params):
                for n in q.get("normalized", []) + q.get("redirects", []):
                    norm[n["from"]] = n["to"]
                for p in q.get("pages", []):
                    if p.get("missing") or p.get("invalid"):
                        missing.add(p["title"])
                        continue
                    m = merged.setdefault(p["pageid"], {"pageid": p["pageid"], "title": p["title"],
                                                        "categories": [], "redirects": [], "pageprops": {}})
                    if p.get("revisions"):
                        m["revision"] = p["revisions"][0]
                    m["categories"] += [c["title"].split(":", 1)[1] for c in p.get("categories", [])]
                    m["redirects"] += [r["title"] for r in p.get("redirects", [])]
                    m["pageprops"].update(p.get("pageprops", {}))
            by_title = {m["title"]: m for m in merged.values()}
            for t in batch:
                final = t
                for _ in range(5):
                    if final not in norm:
                        break
                    final = norm[final]
                out[t] = by_title.get(final)
        return out
