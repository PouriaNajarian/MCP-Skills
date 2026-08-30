"""Skill Discovery Pipeline for MCP Skills.

Searches the web (GitHub repos, skill marketplaces, GitHub search API) for
agent skills, adds newly found sources to the website list (sources.json),
normalizes new skills to the project's SKILL.md standard, writes them to
skills/ and ~/.claude/skills (opencode registration), then re-indexes the
vector DB and BM25 index.

Runs once per day: skipped if already executed today unless --force.

Usage:
    python discover.py                    # run (daily check)
    python discover.py --force            # run regardless of today
    python discover.py --dry-run          # report candidates, write nothing
    python discover.py --status           # last run + sources
    python discover.py --install-scheduler  # Windows daily task (09:00)
    python discover.py --uninstall-scheduler
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))

import mcp_skills_server as srv  # noqa: E402

SOURCES_FILE = BASE_DIR / "sources.json"
STATE_FILE = BASE_DIR / "discovery_state.json"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 skill-discoverer"
GITHUB_API = "https://api.github.com"
RAW_BASE = "https://raw.githubusercontent.com"
MAX_NEW_PER_RUN = 25
MAX_SKILLS_PER_REPO = 12
SEARCH_QUERIES = ["claude skills", "agent skills", "claude code skills", "ai agent skills repository"]

DEFAULT_SOURCES = [
    {
        "name": "anthropics/skills",
        "url": "https://github.com/anthropics/skills",
        "type": "github",
        "enabled": True,
        "last_checked": None,
        "skills_found": 0,
    },
    {
        "name": "obra/superpowers",
        "url": "https://github.com/obra/superpowers",
        "type": "github",
        "enabled": True,
        "last_checked": None,
        "skills_found": 0,
    },
    {
        "name": "skillsmp.com",
        "url": "https://skillsmp.com/",
        "type": "marketplace",
        "enabled": True,
        "last_checked": None,
        "skills_found": 0,
    },
]


# ---------------------------------------------------------------------------
# State / sources persistence
# ---------------------------------------------------------------------------


def load_sources() -> list[dict]:
    try:
        data = json.loads(SOURCES_FILE.read_text(encoding="utf-8"))
        sources = data.get("sources", [])
    except (OSError, json.JSONDecodeError):
        sources = []
    known = {s["name"] for s in sources}
    for default in DEFAULT_SOURCES:
        if default["name"] not in known:
            sources.append(default)
    return sources


def save_sources(sources: list[dict]) -> None:
    SOURCES_FILE.write_text(
        json.dumps({"sources": sources}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def add_source(
    sources: list[dict],
    name: str,
    url: str,
    source_type: str,
    purpose: str = "skills",
) -> bool:
    if any(s["name"].lower() == name.lower() for s in sources):
        return False
    sources.append(
        {
            "name": name,
            "url": url,
            "type": source_type,
            "purpose": purpose,
            "enabled": True,
            "last_checked": None,
            "skills_found": 0,
        }
    )
    save_sources(sources)
    srv.emit_event("discovery_source_added", name=name, url=url, type=source_type, purpose=purpose)
    return True


def load_state() -> dict:
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def save_state(state: dict) -> None:
    STATE_FILE.write_text(
        json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def already_ran_today() -> bool:
    state = load_state()
    return state.get("last_run_date") == dt.date.today().isoformat()


# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------


def http_get(url: str, timeout: int = 40) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", "replace")


def http_get_json(url: str, timeout: int = 40) -> dict:
    req = urllib.request.Request(
        url, headers={"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", "replace"))


def http_post_json(url: str, payload: dict, headers: dict | None = None, timeout: int = 40) -> dict:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"User-Agent": USER_AGENT, "Content-Type": "application/json", **(headers or {})},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", "replace"))


# ---------------------------------------------------------------------------
# Skill normalization (project standard: frontmatter name + description)
# ---------------------------------------------------------------------------


def _first_paragraph(markdown: str) -> str:
    text = markdown.strip()
    for para in re.split(r"\n\s*\n", text):
        cleaned = re.sub(r"[#>*`_\-\[\]()!|]", " ", para).strip()
        cleaned = re.sub(r"\s+", " ", cleaned)
        if len(cleaned) >= 20 and sum(c.isalpha() for c in cleaned) >= 10:
            return cleaned[:300]
    return ""


def _parse_yaml_folded(text: str) -> dict[str, str]:
    """Parse simple frontmatter, handling folded/block descriptions (>-, |, >)."""
    meta: dict[str, str] = {}
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n?", text, re.DOTALL)
    if not match:
        return meta
    lines = match.group(1).splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if ":" not in line:
            i += 1
            continue
        key, _, rest = line.partition(":")
        key = key.strip().lower()
        value = rest.strip().strip("\"'")
        if value in (">", ">-", "|", "|-") or (value == "" and key in ("description", "metadata")):
            # folded block: consume following indented lines
            parts: list[str] = []
            i += 1
            while i < len(lines) and (lines[i].startswith(" ") or lines[i].startswith("\t")):
                parts.append(lines[i].strip())
                i += 1
            if key == "description":
                meta[key] = " ".join(p for p in parts if p)
            elif parts:
                meta[key] = parts[0]
            continue
        if key == "description":
            meta[key] = value
        i += 1
    return meta


def normalize_skill(content: str, name_hint: str) -> dict | None:
    """Convert raw content to {name, description, license, body} or None."""
    meta = srv._parse_frontmatter(content)
    if not meta.get("description") or meta["description"] in ("|", "|-", ">", ">-"):
        folded = _parse_yaml_folded(content)
        if folded.get("description"):
            meta.update(folded)
    name = (meta.get("name") or "").strip()
    if not name:
        name = name_hint
    name = re.sub(r"[^a-z0-9-]+", "-", name.strip().lower()).strip("-")
    if not name:
        return None

    body = content
    front = re.match(r"^---\s*\n.*?\n---\s*\n?", content, re.DOTALL)
    if front:
        body = content[front.end():].strip()
    if not body:
        body = content.strip()

    description = (meta.get("description") or "").strip()
    if not description:
        description = _first_paragraph(body)
    if not description:
        return None

    license_ = (meta.get("license") or "").strip() or None
    return {
        "name": name,
        "description": description[:500],
        "license": license_,
        "body": body,
    }


def write_skill(entry: dict, dry_run: bool = False) -> list[str]:
    frontmatter = (
        "---\n"
        f"name: {entry['name']}\n"
        f"description: {entry['description']}\n"
        + (f"category: {entry['category']}\n" if entry.get("category") else "")
        + (f"license: {entry['license']}\n" if entry.get("license") else "")
        + "---\n\n"
    )
    text = frontmatter + entry["body"]
    written = []
    for target in (srv.SKILLS_DIR, srv.CLAUDE_SKILLS_DIR):
        folder = target / entry["name"]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "SKILL.md").write_text(text, encoding="utf-8")
        written.append(str(folder))
    return written


def _token_overlap(a: str, b: str) -> float:
    ta = set(re.findall(r"[a-z0-9]{4,}", a.lower()))
    tb = set(re.findall(r"[a-z0-9]{4,}", b.lower()))
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / min(len(ta), len(tb))


def is_duplicate(entry: dict, existing: list[dict]) -> bool:
    """True if a skill with the same name or a near-identical description exists.

    Description threshold is high (0.9) so genuine variants (e.g.
    ms-azure-cosmos-py vs ms-azure-cosmos-ts) are kept while vendor copies
    with identical descriptions are dropped.
    """
    name = entry["name"].lower()
    if any(name == s["name"].lower() for s in existing):
        return True
    if any(
        _token_overlap(entry["description"], s.get("description", "")) >= 0.9
        for s in existing
    ):
        return True
    return False


def is_junk(entry: dict) -> bool:
    """Skip placeholder templates and HTML-soup scrapes."""
    if entry["name"].startswith("template-"):
        return True
    if "replace with description" in entry["description"].lower():
        return True
    # description that is basically just the name (placeholder)
    if _token_overlap(entry["description"], entry["name"]) >= 0.8:
        return True
    body = entry.get("body", "").lstrip()
    if body.startswith(("<", "<?xml", "{%", "{{")):
        return True
    if "<html" in body[:200].lower():
        return True
    return False


# ---------------------------------------------------------------------------
# Source scrapers
# ---------------------------------------------------------------------------


def _github_branch(owner: str, repo: str) -> str | None:
    for branch in ("main", "master"):
        try:
            http_get_json(f"{GITHUB_API}/repos/{owner}/{repo}/branches/{branch}")
            return branch
        except Exception:  # noqa: BLE001
            continue
    return None


def scrape_github(source: dict, dry_run: bool) -> list[dict]:
    """Fetch the next batch of SKILL.md files from a GitHub repo.

    Repos can contain hundreds of skills (e.g. affaan-m/ECC has ~900), so each
    run ingests MAX_SKILLS_PER_REPO files starting from the source's stored
    offset, and the offset advances so later runs pick up the rest.
    """
    name = source["name"]
    if "/" not in name:
        return []
    owner, repo = name.split("/", 1)
    branch = _github_branch(owner, repo)
    if not branch:
        return []
    tree = http_get_json(f"{GITHUB_API}/repos/{owner}/{repo}/git/trees/{branch}?recursive=1")
    skill_paths = sorted(
        p for p in (x.get("path", "") for x in tree.get("tree", []))
        if p.lower().endswith("skill.md")
    )
    total = len(skill_paths)
    offset = int(source.get("last_offset") or 0)
    if offset >= total:
        offset = 0  # cycled through the repo; start over (dedupe skips known skills)
    batch = skill_paths[offset : offset + MAX_SKILLS_PER_REPO]
    entries = []
    for path in batch:
        try:
            raw = http_get(f"{RAW_BASE}/{owner}/{repo}/{branch}/{path}", timeout=30)
        except Exception:  # noqa: BLE001
            continue
        hint = Path(path).parent.name
        entry = normalize_skill(raw, hint)
        if entry:
            entry["source"] = f"{source['url']}/blob/{branch}/{path}"
            entries.append(entry)
        time.sleep(0.15)
    source["last_offset"] = min(offset + len(batch), total)
    return entries


def scrape_marketplace(source: dict, dry_run: bool) -> list[dict]:
    """Best-effort scraping of a skill marketplace page."""
    try:
        html = http_get(source["url"], timeout=45)
    except Exception:  # noqa: BLE001
        return []
    links = re.findall(r'href="([^"]*skill[^"]*)"', html, re.IGNORECASE)
    links = [l for l in links if not l.startswith(("#", "javascript", "mailto"))]
    entries = []
    for link in links[:15]:
        url = urllib.parse.urljoin(source["url"], link)
        try:
            raw = http_get(url, timeout=30)
        except Exception:  # noqa: BLE001
            continue
        title = re.search(r"<title[^>]*>([^<]+)</title>", raw, re.IGNORECASE)
        hint = re.sub(r"[^a-z0-9]+", "-", (title.group(1) if title else "").lower()).strip("-")
        entry = normalize_skill(raw, hint)
        if entry:
            entry["source"] = url
            entries.append(entry)
        time.sleep(0.2)
    return entries


# ---------------------------------------------------------------------------
# Source discovery (GitHub search -> add to website list)
# ---------------------------------------------------------------------------


def discover_new_sources(sources: list[dict], dry_run: bool) -> list[dict]:
    """Search GitHub for skill repositories; return the new ones (added if not dry run)."""
    found: list[dict] = []
    for query in SEARCH_QUERIES:
        try:
            data = http_get_json(
                f"{GITHUB_API}/search/repositories?q={urllib.parse.quote(query)}"
                "&sort=stars&order=desc&per_page=8"
            )
        except Exception as exc:  # noqa: BLE001
            srv.emit_event("discovery_error", phase="github_search", query=query, error=str(exc)[:200])
            continue
        for repo in data.get("items", []):
            full = repo["full_name"]
            if full in ("anthropics/skills", "obra/superpowers"):
                continue
            desc = repo.get("description") or ""
            if "skill" not in desc.lower() and "skill" not in full.lower():
                continue  # only track repos that are actually about skills
            new = {"name": full, "url": repo["html_url"], "type": "github"}
            if not any(s["name"].lower() == full.lower() for s in sources):
                found.append(new)
                if not dry_run:
                    add_source(sources, full, repo["html_url"], "github")
        time.sleep(7)  # search API limit
    return found


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------


def run_discovery(dry_run: bool = False, force: bool = False) -> dict:
    if not force and already_ran_today():
        state = load_state()
        return {"skipped": "already ran today", **{k: state.get(k) for k in ("last_run_date", "added")}}

    srv.emit_event("discovery_start", dry_run=dry_run, force=force)
    sources = load_sources()
    existing_skills = srv._load_catalog()

    staged: dict[str, dict] = {}
    errors = 0
    sources_checked = 0

    for source in sources:
        if not source.get("enabled", True):
            continue
        sources_checked += 1
        print(f"[discovery] checking {source['name']} ...", file=sys.stderr, flush=True)
        try:
            if source["type"] == "github":
                found = scrape_github(source, dry_run)
            elif source["type"] == "marketplace":
                found = scrape_marketplace(source, dry_run)
            else:
                continue
            source["last_checked"] = dt.datetime.now().isoformat(timespec="seconds")
            source["skills_found"] = len(found)
        except Exception as exc:  # noqa: BLE001
            errors += 1
            srv.emit_event("discovery_error", source=source["name"], error=str(exc)[:200])
            continue
        for entry in found:
            if is_junk(entry):
                continue
            # dedupe against the existing catalog AND against what this run
            # has already staged (same-batch near-duplicates under different
            # names, e.g. openai-vercel-deploy vs vercel-deploy-to-vercel)
            if is_duplicate(entry, existing_skills) or is_duplicate(entry, list(staged.values())):
                continue
            staged[entry["name"]] = entry
        save_sources(sources)
        time.sleep(1)

    # find new websites/repos to track, then scan the new GitHub repos now
    print("[discovery] searching for new sources ...", file=sys.stderr, flush=True)
    new_sources = discover_new_sources(sources, dry_run)
    sources = load_sources()  # reload so newly added sources are present
    scanned_new = 0
    for src in new_sources[:8]:
        if src["type"] != "github":
            continue
        try:
            found = scrape_github(src, dry_run)
            scanned_new += 1
        except Exception as exc:  # noqa: BLE001
            errors += 1
            srv.emit_event("discovery_error", source=src["name"], error=str(exc)[:200])
            continue
        for entry in found:
            if is_junk(entry) or is_duplicate(entry, existing_skills) or is_duplicate(entry, list(staged.values())):
                continue
            staged[entry["name"]] = entry
        time.sleep(1)

    # limit how many we add in one run
    to_add = list(staged.values())[:MAX_NEW_PER_RUN]

    added = 0
    if not dry_run:
        for entry in to_add:
            written = write_skill(entry)
            added += 1
            srv.emit_event(
                "discovery_skill_added",
                name=entry["name"],
                description=entry["description"][:120],
                source=entry.get("source", ""),
            )
        if added:
            srv._sync_db()

    result = {
        "ran_at": dt.datetime.now().isoformat(timespec="seconds"),
        "last_run_date": dt.date.today().isoformat(),
        "dry_run": dry_run,
        "sources_checked": sources_checked,
        "new_sources_added": len(new_sources),
        "new_sources_scanned": scanned_new,
        "candidates_found": len(staged),
        "added": added,
        "errors": errors,
    }
    if not dry_run:
        save_state(result)
    srv.emit_event("discovery_done", **result)
    return result


# ---------------------------------------------------------------------------
# On-demand research (triggered by every skill request)
# ---------------------------------------------------------------------------


def _enrich_task(task: str) -> dict:
    """DeepSeek expands a task into multiple search angles + keywords.

    The expanded angles are used as web/GitHub search queries, giving much
    better recall than the raw task string.
    """
    default = {
        "angles": [task],
        "keywords": [w for w in re.findall(r"[a-z0-9]{4,}", task.lower())
                     if w not in srv._STOPWORDS][:6] or ["skills"],
        "domains": [],
    }
    if not srv.EMBED_API_KEY:
        return default
    prompt = (
        "TASK: " + task + "\n\nReturn a JSON object for searching the web for "
        "agent skills (SKILL.md) relevant to this task:\n"
        '{"angles": ["3 SHORT task characterizations used as search queries"], '
        '"keywords": ["6-8 individual search keywords"], '
        '"domains": ["2-3 domains like web-development, data-engineering"]}\n'
        "ONLY valid JSON, no markdown."
    )
    try:
        data = srv._chat_completions([{"role": "user", "content": prompt}], timeout=20, role="research")
        content = data["choices"][0]["message"].get("content", "")
        start, end = content.find("{"), content.rfind("}")
        if start == -1 or end == -1:
            return default
        plan = json.loads(content[start : end + 1])
        return {
            "angles": [str(a) for a in plan.get("angles", [])[:3]],
            "keywords": [str(k) for k in plan.get("keywords", [])[:8]],
            "domains": [str(x) for x in plan.get("domains", [])[:3]],
        }
    except Exception:  # noqa: BLE001
        return default


def _search_gitlab(query: str, per_page: int = 6) -> list[str]:
    """Search GitLab projects (open API, generous limits)."""
    url = (
        "https://gitlab.com/api/v4/projects?simple=true&search="
        + urllib.parse.quote(query)
        + f"&per_page={per_page}&order_by=star_count"
    )
    data = http_get_json(url, timeout=25)
    repos = []
    for p in data or []:
        full = p.get("path_with_namespace") or ""
        desc = p.get("description") or ""
        if "skill" not in desc.lower() and "skill" not in full.lower():
            continue
        if full not in repos:
            repos.append(full)
    return repos


def _search_ddg(query: str) -> list[str]:
    """DuckDuckGo HTML search (POST) - no API key, no quota."""
    import urllib.parse as up

    data = up.urlencode({"q": query}).encode()
    req = urllib.request.Request(
        "https://html.duckduckgo.com/html/",
        data=data,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Content-Type": "application/x-www-form-urlencoded",
        },
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        html = resp.read().decode("utf-8", "replace")
    urls = []
    for href in re.findall(r'href="(https?://[^"]+)"', html):
        if any(x in href for x in ("duckduckgo", "html.duckduckgo", "/l/?", "uddg=")):
            continue
        if href not in urls:
            urls.append(href)
    return urls[:10]


def _google_search(query: str, limit: int = 6) -> list[str]:
    """Google search via a pluggable backend: Google Custom Search JSON API
    (GOOGLE_CSE_KEY + GOOGLE_CSE_ID) or Serper.dev (SERPER_API_KEY).
    Returns web result URLs; empty list when no backend is configured."""
    key = os.environ.get("GOOGLE_CSE_KEY", "").strip()
    cx = os.environ.get("GOOGLE_CSE_ID", "").strip()
    if key and cx:
        try:
            q = urllib.parse.quote(query)
            data = http_get_json(
                f"https://www.googleapis.com/customsearch/v1?key={key}&cx={cx}&q={q}&num={min(limit, 10)}",
                timeout=20,
            )
            return [i.get("link") for i in data.get("items", []) if i.get("link")][:limit]
        except Exception as exc:  # noqa: BLE001
            print(f"google cse search failed ({exc}); trying serper", file=sys.stderr)
    serper = os.environ.get("SERPER_API_KEY", "").strip()
    if serper:
        try:
            data = http_post_json(
                "https://google.serper.dev/search",
                {"q": query, "num": min(limit, 10)},
                headers={"X-API-KEY": serper},
                timeout=20,
            )
            return [i.get("link") for i in data.get("organic", []) if i.get("link")][:limit]
        except Exception as exc:  # noqa: BLE001
            print(f"serper search failed ({exc})", file=sys.stderr)
    return []


# ---------------------------------------------------------------------------
# Search-MCP backends: every web-search MCP server in the mcpservers catalog
# gets an HTTP backend here. Backends activate only when their API key env var
# is present AND the matching MCP server is registered in the catalog.
# ---------------------------------------------------------------------------

def _tavily_search(query: str, limit: int = 6) -> list[str]:
    data = http_post_json(
        "https://api.tavily.com/search",
        {"api_key": os.environ["TAVILY_API_KEY"], "query": query, "max_results": min(limit, 10)},
        timeout=20,
    )
    return [r.get("url") for r in data.get("results", []) if r.get("url")][:limit]


def _exa_search(query: str, limit: int = 6) -> list[str]:
    data = http_post_json(
        "https://api.exa.ai/search",
        {"query": query, "numResults": min(limit, 10)},
        headers={"x-api-key": os.environ["EXA_API_KEY"]},
        timeout=20,
    )
    return [r.get("url") for r in data.get("results", []) if r.get("url")][:limit]


def _brave_search(query: str, limit: int = 6) -> list[str]:
    data = http_get_json(
        "https://api.search.brave.com/res/v1/web/search?q=" + urllib.parse.quote(query)
        + f"&count={min(limit, 10)}",
        timeout=20,
    )
    return [r.get("url") for r in data.get("web", {}).get("results", []) if r.get("url")][:limit]


def _perplexity_search(query: str, limit: int = 6) -> list[str]:
    data = http_post_json(
        "https://api.perplexity.ai/chat/completions",
        {
            "model": os.environ.get("PERPLEXITY_MODEL", "sonar"),
            "messages": [{"role": "user", "content": f"List the top {min(limit, 10)} URLs (one per line, bare URLs only) about: {query}"}],
            "max_tokens": 300,
        },
        headers={"Authorization": f"Bearer {os.environ['PERPLEXITY_API_KEY']}"},
        timeout=30,
    )
    urls = []
    text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
    for m in re.findall(r"https?://[^\s\)\]]+", text):
        if m not in urls:
            urls.append(m)
    return urls[:limit]


def _firecrawl_search(query: str, limit: int = 6) -> list[str]:
    data = http_post_json(
        "https://api.firecrawl.dev/v1/search",
        {"query": query, "limit": min(limit, 10)},
        headers={"Authorization": f"Bearer {os.environ['FIRECRAWL_API_KEY']}"},
        timeout=25,
    )
    return [r.get("url") for r in data.get("data", []) if r.get("url")][:limit]


# catalog mcp-server name fragment -> (env var, backend fn, display name)
_SEARCH_MCP_BACKENDS: dict[str, tuple[str, object, str]] = {
    "tavily": ("TAVILY_API_KEY", _tavily_search, "tavily"),
    "exa": ("EXA_API_KEY", _exa_search, "exa"),
    "brave-search": ("BRAVE_API_KEY", _brave_search, "brave"),
    "perplexity": ("PERPLEXITY_API_KEY", _perplexity_search, "perplexity"),
    "firecrawl": ("FIRECRAWL_API_KEY", _firecrawl_search, "firecrawl"),
}

_search_backends_active: list[tuple[object, str]] | None = None


def _active_search_backends() -> list[tuple[object, str]]:
    """Backends enabled = API key present AND the MCP server exists in the
    mcpservers catalog (so the catalog itself controls discovery)."""
    global _search_backends_active
    if _search_backends_active is not None:
        return _search_backends_active
    active: list[tuple[object, str]] = []
    try:
        catalog_names = {s["name"].lower() for s in srv._load_kind("mcpservers")}
    except Exception:  # noqa: BLE001
        catalog_names = set()
    for frag, (env, fn, label) in _SEARCH_MCP_BACKENDS.items():
        if any(frag in n for n in catalog_names) and os.environ.get(env, "").strip():
            active.append((fn, label))
    _search_backends_active = active
    return active


_browser_search_instance = None


def _browser_search(query: str, limit: int = 6) -> list[str]:
    """Browser-based web search fallback via Playwright (headless chromium).

    Used when every API backend fails (rate limits, 403/400, timeouts) - the
    browser renders a real search engine (Bing tolerates automation best) and
    extracts result URLs. The browser is launched once and reused. Disable
    with PLAYWRIGHT_SEARCH_ENABLED=0 if you do not want a browser dependency.
    """
    global _browser_search_instance
    if os.environ.get("PLAYWRIGHT_SEARCH_ENABLED", "1").lower() in ("0", "false", "no"):
        return []
    try:
        from playwright.sync_api import sync_playwright  # noqa: PLC0415
    except Exception as exc:  # noqa: BLE001
        print(f"browser search unavailable (playwright not installed): {exc}", file=sys.stderr)
        return []
    try:
        if _browser_search_instance is None:
            _browser_search_instance = sync_playwright().start()
        browser = _browser_search_instance.chromium.launch(headless=True)
        page = browser.new_page()
        urls: list[str] = []
        q = urllib.parse.quote(query)
        # try several engines: DuckDuckGo lite (direct URLs), Brave, Bing
        # (Bing results are redirects - unwrap the base64 target)
        def unwrap(href: str) -> str | None:
            if "bing.com/ck/a" in href:
                m = re.search(r"[?&]u=a1([A-Za-z0-9_-]+)", href)
                if m:
                    try:
                        import base64

                        return base64.urlsafe_b64decode(m.group(1) + "==").decode("utf-8", "replace")
                    except Exception:  # noqa: BLE001
                        return None
            return href if href.startswith("http") else None

        for engine, url, sel in (
            ("ddg-lite", f"https://lite.duckduckgo.com/lite/?q={q}", "a.result-link"),
            ("brave", f"https://search.brave.com/search?q={q}", "div.snippet a"),
            ("bing", f"https://www.bing.com/search?q={q}", "li.b_algo h2 a"),
        ):
            try:
                page.goto(url, timeout=20000)
                page.wait_for_selector(sel, timeout=12000)
                for a in page.query_selector_all(sel)[:limit]:
                    href = unwrap(a.get_attribute("href") or "")
                    if href and href not in urls:
                        urls.append(href)
                if urls:
                    break
            except Exception:  # noqa: BLE001 - try next engine
                continue
        if not urls:
            # last resort: regex the raw HTML for result links
            html = page.content()
            for href in re.findall(r'href="(https?://[^"]+)"', html):
                if any(x in href for x in ("brave.com", "duckduckgo", "bing.com", "microsoft", "javascript", "w3.org")):
                    continue
                if href not in urls:
                    urls.append(href)
        page.close()
        browser.close()
        return urls[:limit]
    except Exception as exc:  # noqa: BLE001
        print(f"browser search failed ({str(exc)[:120]})", file=sys.stderr)
        return []


def _search_web(query: str, limit: int = 6) -> list[str]:
    """Run the query across every enabled search backend (Google CSE/Serper +
    the search-MCP backends), then DuckDuckGo as the always-on fallback."""
    urls: list[str] = []
    try:
        urls.extend(_google_search(query, limit))
    except Exception as exc:  # noqa: BLE001
        print(f"google_search failed ({exc})", file=sys.stderr)
    for fn, label in _active_search_backends():
        try:
            urls.extend(fn(query, limit))
        except Exception as exc:  # noqa: BLE001
            print(f"{label} search failed ({exc})", file=sys.stderr)
    try:
        urls.extend(_search_ddg(query)[:limit])
    except Exception as exc:  # noqa: BLE001
        print(f"ddg_search failed ({exc})", file=sys.stderr)
    if not urls:
        # every API backend failed/returned nothing -> browser fallback
        urls.extend(_browser_search(query, limit))
    return list(dict.fromkeys(urls))[: limit * 4]


def _github_available() -> bool:
    """Quick check whether the GitHub API still has quota (cheap rate_limit
    call). Checks BOTH limits: core (60/hr) and search (10/min - the search
    quota is what discovery actually consumes)."""
    try:
        data = http_get_json("https://api.github.com/rate_limit", timeout=15)
        res = data.get("resources", {})
        core = int(res.get("core", {}).get("remaining", 0))
        search = int(res.get("search", {}).get("remaining", 0))
        return core > 5 and search > 2
    except Exception:  # noqa: BLE001
        return False


def _deepseek_research_plan(task: str) -> dict:
    """Ask DeepSeek for a search plan: GitHub queries, candidate repos, web URLs."""
    default = {
        "queries": [f"{task} skill", f"{task} claude skill"],
        "repos": [],
        "urls": [],
    }
    if not srv.EMBED_API_KEY:
        return default
    prompt = (
        "TASK: "
        + task
        + "\n\nReturn a JSON object to search the web for agent skills relevant to "
        "this task:\n"
        '{"queries": ["3 github search queries for skills about this task"], '
        '"repos": ["2-4 github owner/repo slugs likely to contain relevant SKILL.md files"], '
        '"urls": ["1-3 web urls of skill collections/marketplaces relevant to the task"]}\n'
        "ONLY valid JSON, no markdown."
    )
    try:
        data = srv._chat_completions(
            [{"role": "user", "content": prompt}], timeout=20, role="research"
        )
        content = data["choices"][0]["message"].get("content", "")
        start, end = content.find("{"), content.rfind("}")
        if start == -1 or end == -1:
            return default
        plan = json.loads(content[start : end + 1])
        return {
            "queries": [str(q) for q in plan.get("queries", [])[:3]],
            "repos": [str(r) for r in plan.get("repos", [])[:4]],
            "urls": [str(u) for u in plan.get("urls", [])[:3]],
        }
    except Exception:  # noqa: BLE001
        return default


def _keyword_select(task: str, candidates: list[dict], max_new: int) -> list[dict]:
    """Deterministic fallback: pick candidates with the most task-keyword overlap."""
    task_tokens = set(re.findall(r"[a-z0-9]{4,}", task.lower()))
    scored = []
    for c in candidates:
        text = (c["name"] + " " + c["description"]).lower()
        hits = sum(1 for t in task_tokens if t in text)
        scored.append((hits, c))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for h, c in scored[:max_new] if h > 0][:max_new]


def _deepseek_select(task: str, candidates: list[dict], max_new: int) -> list[dict]:
    """Ask DeepSeek to pick the most relevant candidate skills for the task."""
    if not candidates:
        return []
    if not srv.EMBED_API_KEY:
        return _keyword_select(task, candidates, max_new)

    compact = [
        {"name": c["name"], "description": c["description"][:100], "source": c.get("source", "")}
        for c in candidates[:25]
    ]
    prompt = (
        "TASK: "
        + task
        + "\n\nCANDIDATE SKILLS (JSON): "
        + json.dumps(compact, ensure_ascii=False)
        + f"\n\nPick the {max_new} most relevant candidates for the task. "
        'Return a JSON array of {"name": "...", "reason": "..."} - ONLY the JSON array. '
        'Use the EXACT "name" values from the candidate list.'
    )
    try:
        data = srv._chat_completions([{"role": "user", "content": prompt}], timeout=20, role="research")
        content = data["choices"][0]["message"].get("content", "")
        start, end = content.find("["), content.rfind("]")
        if start == -1 or end == -1:
            return _keyword_select(task, candidates, max_new)
        items = json.loads(content[start : end + 1])
        by_name = {c["name"].lower(): c for c in candidates}
        picked = []
        for item in items:
            if isinstance(item, dict) and item.get("name"):
                c = by_name.get(str(item["name"]).lower())
                if c:
                    picked.append({**c, "llm_reason": str(item.get("reason", ""))})
        return picked[:max_new] or _keyword_select(task, candidates, max_new)
    except Exception:  # noqa: BLE001
        return _keyword_select(task, candidates, max_new)


def _to_raw(url: str) -> str:
    """Rewrite github.com/<o>/<r>/blob/<branch>/<path> to the raw CDN URL."""
    m = re.match(r"https?://github\.com/([^/]+/[^/]+)/blob/([^/]+)/(.+)$", url)
    if m:
        return f"{RAW_BASE}/{m.group(1)}/{m.group(2)}/{m.group(3)}"
    m = re.match(r"https?://gitlab\.com/([^/]+/[^/]+)/-/blob/([^/]+)/(.+)$", url)
    if m:
        return f"https://gitlab.com/{m.group(1)}/-/raw/{m.group(2)}/{m.group(3)}"
    return url


def _strip_html(html: str, max_chars: int = 3500) -> str:
    """Rough HTML -> text extraction for feeding to the LLM."""
    text = re.sub(r"<script[^>]*>.*?</script>", " ", html, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<style[^>]*>.*?</style>", " ", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()[:max_chars]


def _webpage_to_skill(url: str, html: str) -> dict | None:
    """Convert a web page into a standard skill.

    If the page IS a raw SKILL.md, normalize it directly. Otherwise DeepSeek
    reads the page content and produces {name, description, instructions}
    which become the standard skill frontmatter + body.
    """
    stripped = html.lstrip()
    if stripped.startswith("---") or "name:" in stripped[:200]:
        entry = normalize_skill(html, _sanitize(Path(urllib.parse.urlparse(url).path).stem or "web-skill"))
        if entry:
            entry["source"] = url
            return entry

    title = re.search(r"<title[^>]*>([^<]+)</title>", html, re.IGNORECASE)
    title_text = re.sub(r"\s+", " ", title.group(1)).strip() if title else ""
    text = _strip_html(html)

    if srv.EMBED_API_KEY:
        prompt = (
            "Convert this web page content into an agent skill (SKILL.md).\n\n"
            f"PAGE TITLE: {title_text}\nPAGE URL: {url}\nPAGE CONTENT: {text[:3000]}\n\n"
            'Return JSON: {"name": "kebab-case-slug", "description": "one sentence: what it does and when to use it", '
            '"instructions": "concise markdown body with actionable steps (100-250 words)"}\n'
            "ONLY valid JSON, no markdown."
        )
        try:
            data = srv._chat_completions([{"role": "user", "content": prompt}], timeout=20, role="research")
            content = data["choices"][0]["message"].get("content", "")
            start, end = content.find("{"), content.rfind("}")
            if start != -1 and end != -1:
                obj = json.loads(content[start : end + 1])
                name = _sanitize(str(obj.get("name", "")))
                description = str(obj.get("description", "")).strip()
                instructions = str(obj.get("instructions", "")).strip()
                if name and description and instructions:
                    return {
                        "name": name,
                        "description": description[:500],
                        "license": None,
                        "body": instructions,
                        "source": url,
                    }
        except Exception:  # noqa: BLE001
            pass

    # heuristic fallback: title + first paragraph
    entry = normalize_skill(text, _sanitize(title_text or "web-skill"))
    if entry:
        entry["source"] = url
    return entry


def _sanitize(name: str) -> str:
    return re.sub(r"[^a-z0-9-]+", "-", (name or "").strip().lower()).strip("-")[:60]


def _scan_repo_for_task(slug: str, task: str, max_files: int) -> list[dict]:
    """Fetch the most task-relevant SKILL.md files from a GitHub repo.

    Ranks paths by task-token overlap first (cheap), fetches a batch, then
    re-ranks the fetched entries by content (name + description) overlap so
    repos whose paths don't mirror task words (e.g. ECC) still contribute.
    """
    if "/" not in slug:
        return []
    owner, repo = slug.split("/", 1)
    branch = _github_branch(owner, repo)
    if not branch:
        return []
    tree = http_get_json(f"{GITHUB_API}/repos/{owner}/{repo}/git/trees/{branch}?recursive=1")
    skill_paths = sorted(
        p for p in (x.get("path", "") for x in tree.get("tree", []))
        if p.lower().endswith("skill.md")
    )
    task_tokens = set(re.findall(r"[a-z0-9]{4,}", task.lower()))
    scored = []
    for p in skill_paths:
        hits = sum(1 for t in task_tokens if t in p.lower())
        scored.append((hits, p))
    scored.sort(key=lambda x: x[0], reverse=True)

    entries = []
    for hits, path in scored[: max(max_files * 2, 12)]:
        try:
            raw = http_get(f"{RAW_BASE}/{owner}/{repo}/{branch}/{path}", timeout=25)
        except Exception:  # noqa: BLE001
            continue
        entry = normalize_skill(raw, Path(path).parent.name)
        if entry:
            entry["source"] = f"https://github.com/{slug}/blob/{branch}/{path}"
            text = (entry["name"] + " " + entry["description"]).lower()
            entry["_task_score"] = sum(1 for t in task_tokens if t in text)
            entries.append(entry)
        if len(entries) >= max_files * 2:
            break
    entries.sort(key=lambda e: e.get("_task_score", 0), reverse=True)
    for e in entries:
        e.pop("_task_score", None)
    return entries[:max_files]


def _discover_tools_from_web(
    urls: list[str], deadline: float, dry_run: bool
) -> tuple[list[str], list[str]]:
    """Auto-discovery: from search-result URLs, detect MCP servers and AI
    agents/IDEs and add them to their catalogs (name + source URL + install)."""
    mcp_found: list[str] = []
    agent_found: list[str] = []
    seen_mcp = {i["name"].lower() for i in srv._load_kind("mcpservers")}
    seen_agent = {i["name"].lower() for i in srv._load_kind("agents")}
    added_mcp: set[str] = set()
    added_agent: set[str] = set()

    for url in urls[:6]:
        if time.time() > deadline:
            break
        m = re.match(r"https?://(?:www\.)?github\.com/([^/]+/[^/]+)(?:/.*)?$", url)
        if not m:
            continue
        slug = m.group(1)
        name = slug.split("/")[-1].lower()
        try:
            data = http_get_json(f"{GITHUB_API}/repos/{slug}", timeout=20)
        except Exception:  # noqa: BLE001
            continue
        desc = data.get("description") or ""
        full = data.get("full_name", slug)

        if ("mcp" in name.lower() or "mcp" in desc.lower() or "model context protocol" in desc.lower()):
            if name.lower() in seen_mcp or name.lower() in added_mcp:
                continue
            entry = {
                "name": name[:60],
                "category": "discovered",
                "description": desc[:300] or f"MCP server at {full}",
                "source_url": data.get("html_url", url),
                "install": f"npx -y {name}" if "javascript" in (data.get("language") or "").lower() or "typescript" in (data.get("language") or "").lower() else f"pip install {name}",
                "platforms": ["windows", "linux", "mac"],
                "ides": ["opencode", "claude", "cursor"],
                "keywords": ["mcp", "server", "discovered"],
            }
            if dry_run:
                mcp_found.append(entry["name"])
                continue
            items = srv._load_kind("mcpservers")
            items.append(entry)
            srv._save_kind("mcpservers", items)
            srv._sync_kind("mcpservers")
            add_source(load_sources(), full, data.get("html_url", url), "github", purpose="mcp")
            added_mcp.add(name.lower())
            mcp_found.append(entry["name"])
            srv.emit_event("mcpserver_discovered", name=entry["name"], source=entry["source_url"])

        if ("agent" in desc.lower() or "cli" in desc.lower() or "coding assistant" in desc.lower()):
            slug_name = re.sub(r"[^a-z0-9-]+", "-", name.lower()).strip("-")[:60]
            if slug_name in seen_agent or slug_name in added_agent:
                continue
            entry = {
                "name": slug_name,
                "category": "cli-agent" if "cli" in desc.lower() else "discovered",
                "description": desc[:300] or f"AI agent at {full}",
                "usage_areas": ["coding"] if any(k in desc.lower() for k in ("coding", "code", "developer")) else ["agents"],
                "platforms": ["windows", "linux", "mac"],
                "install": f"See {full}",
                "source_url": data.get("html_url", url),
                "tutorial": data.get("html_url", url),
                "keywords": ["agent", "discovered"],
            }
            if dry_run:
                agent_found.append(entry["name"])
                continue
            items = srv._load_kind("agents")
            if any(i["name"] == entry["name"] for i in items):
                continue
            items.append(entry)
            srv._save_kind("agents", items)
            srv._sync_kind("agents")
            add_source(load_sources(), full, data.get("html_url", url), "github", purpose="agents")
            added_agent.add(name.lower())
            agent_found.append(entry["name"])
            srv.emit_event("agent_discovered", name=entry["name"], source=entry["source_url"])
    return mcp_found, agent_found


def _discover_docs_from_web(
    urls: list[str], task: str, deadline: float, dry_run: bool
) -> list[str]:
    """Register documentation URLs (docs sites / READMEs / spec pages) found by
    research as docs catalog entries + purpose='docs' sources. NO download:
    entries only carry the link, description and keywords, exactly like other
    sources behave."""
    docs_found: list[str] = []
    seen = {i["name"].lower() for i in srv._load_kind("docs")}
    keywords = [w for w in re.findall(r"[a-z0-9]{4,}", task.lower()) if w not in srv._STOPWORDS][:4]

    def looks_like_docs(url: str) -> bool:
        low = url.lower()
        return (
            "docs." in low or "/docs" in low or "readthedocs" in low
            or "developer." in low or "developers." in low
            or "learn." in low or "reference" in low or "/spec" in low
            or low.endswith(".md") or "wiki" in low or "api." in low
        )

    for url in urls[:8]:
        if time.time() > deadline:
            break
        if not looks_like_docs(url):
            continue
        slug = re.sub(r"^https?://(?:www\.)?", "", url).split("/")[0]
        slug = re.sub(r"[^a-z0-9]+", "-", slug.lower()).strip("-")[:40] or "docs"
        name = f"{slug}-docs"[:60]
        if name.lower() in seen:
            continue
        entry = {
            "name": name,
            "description": f"Documentation / reference for: {task[:120]}",
            "category": "discovered",
            "url": url,
            "keywords": keywords + ["docs", "reference"],
        }
        if dry_run:
            docs_found.append(entry["name"])
            continue
        items = srv._load_kind("docs")
        items.append(entry)
        srv._save_kind("docs", items)
        srv._sync_kind("docs")
        add_source(load_sources(), url, url, "other", purpose="docs")
        docs_found.append(entry["name"])
        srv.emit_event("doc_added", name=entry["name"], url=url, task=task[:150])
    return docs_found


def _discover_foss_tools(
    urls: list[str], task: str, deadline: float, dry_run: bool
) -> list[str]:
    """Register free/open-source tool repos found by research into tools.json
    (link + description only, no download - like other sources)."""
    tools_found: list[str] = []
    seen = {i["name"].lower() for i in srv._load_kind("tools")}
    keywords = [w for w in re.findall(r"[a-z0-9]{4,}", task.lower()) if w not in srv._STOPWORDS][:4]
    for url in urls[:8]:
        if time.time() > deadline:
            break
        m = re.match(r"https?://(?:www\.)?github\.com/([^/]+/[^/]+)(?:/.*)?$", url)
        if not m:
            continue
        slug = m.group(1)
        name = slug.split("/")[-1].lower()[:60]
        if not name or name in seen:
            continue
        try:
            data = http_get_json(f"{GITHUB_API}/repos/{slug}", timeout=20)
        except Exception:  # noqa: BLE001
            continue
        desc = (data.get("description") or "")[:200]
        if not desc or "mcp" in name or "agent" in name:
            continue
        entry = {
            "name": name,
            "description": desc or f"Free/open-source tool related to: {task[:100]}",
            "category": "discovered",
            "license": (data.get("license") or {}).get("spdx_id") or "open-source",
            "url": data.get("html_url", url),
            "skill": "",
            "keywords": keywords + ["tool"],
        }
        if dry_run:
            tools_found.append(entry["name"])
            continue
        items = srv._load_kind("tools")
        items.append(entry)
        srv._save_kind("tools", items)
        srv._sync_kind("tools")
        add_source(load_sources(), url, url, "github", purpose="other")
        tools_found.append(entry["name"])
        srv.emit_event("tool_added", name=entry["name"], url=url, task=task[:150])
    return tools_found


def research_task(
    task: str,
    budget_s: float = 25.0,
    max_new: int = 4,
    dry_run: bool = False,
) -> dict:
    """On-demand live research for a task.

    DeepSeek plans the search (queries/repos/urls), GitHub search + fetches
    gather candidate skills, DeepSeek selects the most relevant, and any new
    skills are written to skills/ + ~/.claude/skills and re-indexed so the
    follow-up ranking includes them.
    """
    srv.emit_event("research_start", task=task[:200], budget_s=budget_s, max_new=max_new)
    t0 = time.time()
    deadline = t0 + budget_s
    added: list[dict] = []
    errors: list[str] = []
    sources_checked = 0

    plan = _deepseek_research_plan(task)
    enriched = _enrich_task(task)

    # build search queries: DeepSeek plan angles + enriched keywords, then
    # category-aware queries, then generic fallbacks (in that priority order)
    def clean_query(q: str) -> str:
        words = re.findall(r"[a-z0-9]+", q.lower())
        return " ".join(w for w in words if w not in srv._STOPWORDS)[:100]

    queries = []
    for src in (plan.get("queries", []) + enriched.get("angles", []) + enriched.get("keywords", [])):
        cq = clean_query(src)
        if cq and cq not in queries:
            queries.append(cq)
    # keep short but meaningful tech tokens (mcp, api, ai, ui, db, ...)
    SHORT_TOKENS = {"mcp", "api", "ai", "ui", "db", "sql", "git", "k8s", "aws", "gcp", "seo", "crm", "erp", "ml", "qa", "sso", "iot", "cli", "ci", "cd"}
    kws = [
        w for w in re.findall(r"[a-z0-9]+", task.lower())
        if w not in srv._STOPWORDS and (len(w) >= 4 or w in SHORT_TOKENS)
    ][:3] or ["skills"]

    # category-aware queries: for each category, add a keyword-boosted query
    # ONLY when the phrase does not already contain that category's keywords
    # (e.g. "kusto database skill" already has 'skill' -> no skills query
    # added, but it lacks 'mcp'/'docs'/'tool' -> those queries are added).
    CATEGORY_KEYWORDS = {
        "skills": ("skill",),
        "mcp": ("mcp", "model context protocol"),
        "agents": ("agent",),
        "docs": ("docs", "documentation", "reference"),
        "tools": ("tool", "open source"),
        "features": ("feature",),
    }
    CATEGORY_BOOST = {
        "skills": " skill",
        "mcp": " mcp server",
        "agents": " ai agent",
        "docs": " documentation reference",
        "tools": " open source tool",
        "features": " software feature",
    }
    task_low = task.lower()
    base_q = " ".join(kws[:3])
    for category, markers in CATEGORY_KEYWORDS.items():
        if any(m in task_low for m in markers):
            continue  # phrase already targets this category
        boost_q = base_q + CATEGORY_BOOST[category]
        if boost_q not in queries:
            queries.append(boost_q)

    for fallback in (
        " ".join(kws) + " skills",
        " ".join(kws[:2]) + " skill",
        "claude skills",
    ):
        if fallback not in queries:
            queries.append(fallback)

    # 1. multi-backend search: GitHub (if quota), GitLab, DuckDuckGo
    sources = load_sources()
    new_repos: list[str] = []
    web_urls: list[str] = []
    gh_ok = _github_available()
    gh_used = 0  # search quota consumed this run (10/min limit)
    gh_quota_warned = False
    for q in queries[:5]:
        if time.time() > deadline:
            break
        if gh_ok and gh_used < 4:
            try:
                data = http_get_json(
                    f"{GITHUB_API}/search/repositories?q={urllib.parse.quote(q)}"
                    "&sort=stars&order=desc&per_page=8"
                )
                gh_used += 1
                for repo in data.get("items", []):
                    full = repo["full_name"]
                    desc = repo.get("description") or ""
                    if "skill" not in desc.lower() and "skill" not in full.lower():
                        # Non-skill repo: don't drop it - route it to the web
                        # detectors so MCP servers / agents / tools / docs are
                        # discovered too (e.g. google-analytics-mcp).
                        if repo.get("html_url") and repo["html_url"] not in web_urls:
                            web_urls.append(repo["html_url"])
                            sources_checked += 1
                        continue
                    sources_checked += 1
                    if not any(s["name"].lower() == full.lower() for s in sources):
                        add_source(sources, full, repo["html_url"], "github")
                        new_repos.append(full)
            except Exception as exc:  # noqa: BLE001
                if "403" in str(exc) and not gh_quota_warned:
                    errors.append("github_search: rate limit exceeded - using GitLab + web search")
                    gh_quota_warned = True
                    gh_ok = False
                elif "403" not in str(exc):
                    errors.append(f"github_search: {str(exc)[:100]}")
            if gh_ok:
                time.sleep(2)  # unauthenticated search limit (10/min)
        # GitLab search (own quota, keeps working when GitHub is limited)
        try:
            for full in _search_gitlab(q)[:4]:
                sources_checked += 1
                if not any(s["name"].lower() == full.lower() for s in sources):
                    add_source(sources, full, f"https://gitlab.com/{full}", "gitlab")
                    new_repos.append(full)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"gitlab_search: {str(exc)[:100]}")
        # web search across ALL enabled backends: Google CSE/Serper,
        # search-MCP backends (Tavily/Exa/Brave/Perplexity/Firecrawl) and
        # DuckDuckGo as the always-on fallback
        try:
            web_urls.extend(_search_web(q)[:12])
        except Exception as exc:  # noqa: BLE001
            errors.append(f"web_search: {str(exc)[:100]}")

    # 2. candidate repos: newly discovered repos FIRST, then the largest
    # untapped tracked source (affaan-m/ECC has ~600 unexplored skills), then
    # DeepSeek-suggested ones (often already ingested)
    suggested = [r for r in plan.get("repos", []) if "/" in r]
    ecc = ["affaan-m/ECC"] if not any("ecc" in r.lower() for r in new_repos + suggested) else []
    scan_repos = list(dict.fromkeys(new_repos[:2] + ecc + suggested))[:3]

    # 3. fetch task-relevant SKILL.md candidates
    candidates: list[dict] = []
    for slug in scan_repos:
        if time.time() > deadline:
            break
        try:
            found = _scan_repo_for_task(slug, task, max_files=8)
            sources_checked += 1
            candidates.extend(found)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"repo {slug}: {str(exc)[:100]}")

    # 4. web pages -> standard skills (raw SKILL.md OR LLM-converted content)
    web_pool = list(dict.fromkeys(plan.get("urls", []) + web_urls))

    # 4a. auto-discovery FIRST (cheap API calls): MCP servers / agents / docs /
    # tools from the web results. Running before the expensive page fetches
    # guarantees these detectors get budget (fetching SKILL.md pages used to
    # consume the whole deadline and starved them). They also get a guaranteed
    # ~15s slice even if DeepSeek planning + queries ate the global budget.
    detect_deadline = min(deadline, time.time() + 15)
    mcp_found, agent_found = _discover_tools_from_web(web_pool, detect_deadline, dry_run)
    docs_found = _discover_docs_from_web(web_pool, task, detect_deadline, dry_run)
    tools_found = _discover_foss_tools(web_pool, task, detect_deadline, dry_run)

    # 4b. skill conversion with whatever budget remains
    for url in web_pool[:4]:
        if time.time() > deadline:
            break
        try:
            raw_url = _to_raw(url)
            html = http_get(raw_url, timeout=20)
            entry = _webpage_to_skill(raw_url, html)
            if entry:
                entry["source"] = url
                candidates.append(entry)
        except Exception as exc:  # noqa: BLE001
            errors.append(f"url {url}: {str(exc)[:100]}")

    # 5. DeepSeek selects the most relevant NEW candidates
    existing = srv._load_catalog()
    new_candidates = [
        c for c in candidates
        if not is_junk(c) and not is_duplicate(c, existing)
        and not any(a["name"] == c["name"] for a in added)
    ]
    if time.time() > deadline:
        picked = []
    else:
        picked = _deepseek_select(task, new_candidates, max_new)

    # 6. write + index
    for entry in picked:
        if time.time() > deadline:
            break
        if is_junk(entry) or is_duplicate(entry, existing) or any(a["name"] == entry["name"] for a in added):
            continue
        if not dry_run:
            write_skill(entry)
            srv.emit_event(
                "research_skill_added",
                name=entry["name"],
                task=task[:150],
                description=entry["description"][:120],
                source=entry.get("source", ""),
            )
        added.append(
            {
                "name": entry["name"],
                "description": entry["description"][:120],
                "source": entry.get("source", ""),
                "reason": entry.get("llm_reason", ""),
            }
        )

    if added and not dry_run:
        srv._sync_db()

    result = {
        "task": task[:200],
        "elapsed_ms": round((time.time() - t0) * 1000),
        "sources_checked": sources_checked,
        "candidates_found": len(candidates),
        "added": added,
        "mcp_found": mcp_found,
        "agent_found": agent_found,
        "docs_found": docs_found,
        "tools_found": tools_found,
        "errors": errors[:5],
    }
    srv.emit_event("research_done", **{k: v for k, v in result.items() if k != "task"})
    return result


# ---------------------------------------------------------------------------
# Scheduler (Windows Task Scheduler)
# ---------------------------------------------------------------------------


def install_scheduler() -> str:
    python = sys.executable
    script = str(BASE_DIR / "discover.py")
    inner = f'\\"{python}\\" \\"{script}\\" --run'
    cmd = f'schtasks /create /tn "MCP-Skills-Discovery" /tr "{inner}" /sc daily /st 09:00 /f'
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    return (proc.stdout + proc.stderr).strip() or f"exit {proc.returncode}"


def uninstall_scheduler() -> str:
    proc = subprocess.run(
        ["schtasks", "/delete", "/tn", "MCP-Skills-Discovery", "/f"],
        capture_output=True, text=True, timeout=60,
    )
    return (proc.stdout + proc.stderr).strip() or f"exit {proc.returncode}"


def print_status() -> None:
    print("== last run ==")
    print(json.dumps(load_state(), indent=2))
    print("\n== sources ==")
    for s in load_sources():
        print(
            f"  [{s['type']:11}] {s['name']:40} enabled={s.get('enabled', True)} "
            f"skills_found={s.get('skills_found', 0)} last_checked={s.get('last_checked')}"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="store_true", help="run the pipeline (daily check)")
    parser.add_argument("--force", action="store_true", help="run even if already done today")
    parser.add_argument("--dry-run", action="store_true", help="report only, write nothing")
    parser.add_argument("--status", action="store_true")
    parser.add_argument("--install-scheduler", action="store_true")
    parser.add_argument("--uninstall-scheduler", action="store_true")
    args = parser.parse_args()

    if args.install_scheduler:
        print(install_scheduler())
    elif args.uninstall_scheduler:
        print(uninstall_scheduler())
    elif args.status:
        print_status()
    else:
        print(json.dumps(run_discovery(dry_run=args.dry_run, force=args.force), indent=2))
