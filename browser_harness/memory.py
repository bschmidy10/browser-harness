"""Domain skill recall, learning drafts, and hygiene checks."""
import json
import os
import re
import shutil
import sys
import urllib.request
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlparse


def _bundled_root():
    source_root = Path(__file__).resolve().parent
    if (source_root / "domain-skills").is_dir():
        return source_root
    for base in (Path(sys.prefix), Path(getattr(sys, "base_prefix", sys.prefix))):
        candidate = base / "browser-harness"
        if (candidate / "domain-skills").is_dir():
            return candidate
    return source_root


ROOT = _bundled_root()
DOMAIN_SKILLS = ROOT / "domain-skills"
STALE_DAYS = 180
OUTCOMES = {"worked", "partially_worked", "stale", "misleading"}
OUTCOME_WEIGHTS = {"worked": 8, "partially_worked": 3, "stale": -10, "misleading": -18}
DECAY_DAYS = {
    "api": 365,
    "selector": 60,
    "dom": 60,
    "auth": 30,
    "payment": 30,
    "social": 45,
    "note": 180,
}

COMMON_HOST_ALIASES = {
    "api.github.com": "github",
    "docs.github.com": "github",
    "gist.github.com": "github",
    "raw.githubusercontent.com": "github",
    "old.reddit.com": "reddit",
    "new.reddit.com": "reddit",
    "m.facebook.com": "facebook",
    "mobile.facebook.com": "facebook",
    "store.steampowered.com": "steam",
    "steamcommunity.com": "steam",
}

PRIVATE_PATTERNS = [
    (re.compile(r"\blogged-in\s+[A-Z][a-z]+(?:'s)?\s+account\b"), "user-specific account name"),
    (re.compile(r"\b[A-Z][a-z]+(?:'s)?\s+Chrome session\b"), "user-specific browser profile name"),
    (re.compile(r"\blet\s+[A-Z][a-z]+\s+deal\b"), "user-specific remediation instruction"),
    (re.compile(r"session-token\s*=\s*[^<\s`]+", re.I), "concrete session token"),
    (re.compile(r"\bcookie:\s*[^`\n]*(?:token|session|auth)[^`\n]*=", re.I), "concrete auth cookie"),
]

CANARIES = {
    "github": {
        "url": "https://api.github.com/repos/browser-use/browser-harness",
        "target": "domain-skills/github/scraping.md",
        "contains": '"full_name"',
    },
    "steam": {
        "url": "https://store.steampowered.com/api/appdetails?appids=292030&filters=basic",
        "target": "domain-skills/steam/scraping.md",
        "contains": '"success":true',
    },
    "reddit": {
        "url": "https://www.reddit.com/r/python/about.json",
        "target": "domain-skills/reddit/scraping.md",
        "contains": '"display_name"',
    },
    "package-registries": {
        "url": "https://pypi.org/pypi/requests/json",
        "target": "domain-skills/package-registries/npm-pypi.md",
        "contains": '"requests"',
    },
    "nasa": {
        "url": "https://api.nasa.gov/planetary/apod?api_key=DEMO_KEY",
        "target": "domain-skills/nasa/scraping.md",
        "contains": '"date"',
    },
    "arxiv": {
        "url": "https://export.arxiv.org/api/query?search_query=all:electron&start=0&max_results=1",
        "target": "domain-skills/arxiv/scraping.md",
        "contains": "<feed",
    },
    "crossref": {
        "url": "https://api.crossref.org/works?query=browser&rows=1",
        "target": "domain-skills/crossref/scraping.md",
        "contains": '"message"',
    },
    "openalex": {
        "url": "https://api.openalex.org/works?search=browser&per-page=1",
        "target": "domain-skills/openalex/scraping.md",
        "contains": '"results"',
    },
    "weather": {
        "url": "https://api.open-meteo.com/v1/forecast?latitude=41.8781&longitude=-87.6298&current=temperature_2m",
        "target": "domain-skills/weather/scraping.md",
        "contains": '"current"',
    },
}


def _today():
    override = os_environ_date("BROWSER_HARNESS_TODAY")
    return override or date.today()


def os_environ_date(name):
    raw = os.environ.get(name)
    if not raw:
        return None
    try:
        return datetime.strptime(raw, "%Y-%m-%d").date()
    except ValueError:
        return None


def private_memory_root():
    raw = os.environ.get("BROWSER_HARNESS_PRIVATE_MEMORY_DIR")
    return Path(raw).expanduser() if raw else Path.home() / ".browser-harness" / "memory"


def private_domain_skills():
    return private_memory_root() / "domain-skills"


def project_memory_root(cwd=None):
    raw = os.environ.get("BROWSER_HARNESS_PROJECT_MEMORY_DIR")
    if raw:
        return Path(raw).expanduser()
    cwd = Path(cwd or os.getcwd()).resolve()
    name = _slugify(cwd.name, "project")
    return private_memory_root() / "projects" / name


def project_domain_skills(cwd=None):
    return project_memory_root(cwd) / "domain-skills"


def outcomes_path():
    return private_memory_root() / "outcomes.jsonl"


def profile_path():
    return private_memory_root() / "profile.json"


def journals_root():
    return private_memory_root() / "journals"


def memory_drafts_root():
    raw = os.environ.get("BROWSER_HARNESS_MEMORY_DRAFTS_DIR")
    return Path(raw).expanduser() if raw else Path.home() / ".browser-harness" / "memory-drafts" / "browser-harness"


def _slugify(value, fallback="memory"):
    value = (value or "").lower()
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    return value[:80] or fallback


def _parse_scalar(value):
    value = value.strip().strip('"').strip("'")
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [x.strip().strip('"').strip("'") for x in inner.split(",") if x.strip()]
    return value


def _parse_frontmatter(text):
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    meta = {}
    current = None
    for raw in text[4:end].splitlines():
        line = raw.rstrip()
        if not line or line.lstrip().startswith("#"):
            continue
        if line.startswith("  - ") and current:
            meta.setdefault(current, []).append(line[4:].strip().strip('"').strip("'"))
            continue
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        current = key
        meta[key] = [] if value == "" else _parse_scalar(value)
    return meta, text[end + 5:]


def _dump_frontmatter(meta):
    lines = ["---"]
    for key, value in meta.items():
        if value is None or value == "":
            continue
        if isinstance(value, (list, tuple)):
            lines.append(f"{key}:")
            for item in value:
                lines.append(f"  - {item}")
        else:
            lines.append(f"{key}: {value}")
    lines.append("---")
    return "\n".join(lines) + "\n\n"


def _first_heading(body):
    for line in body.splitlines():
        if line.startswith("#"):
            return line.lstrip("#").strip()
    return ""


def _first_sentence(body):
    for line in body.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("```") or line.startswith("|"):
            continue
        line = re.sub(r"`([^`]+)`", r"\1", line)
        return line[:220]
    return ""


def _date_from_text(body):
    patterns = [
        r"last_verified:\s*([0-9]{4}-[0-9]{2}-[0-9]{2})",
        r"Field-tested[^0-9]*([0-9]{4}-[0-9]{2}-[0-9]{2})",
        r"Tested\s+([0-9]{4}-[0-9]{2}-[0-9]{2})",
        r"verified\s+([0-9]{4}-[0-9]{2}-[0-9]{2})",
    ]
    for pattern in patterns:
        match = re.search(pattern, body, re.I)
        if match:
            return match.group(1)
    return None


def _parse_date(value):
    if not value:
        return None
    try:
        return datetime.strptime(str(value), "%Y-%m-%d").date()
    except ValueError:
        return None


def _load_json(path, default):
    try:
        return json.loads(Path(path).read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def _write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def host_from_query(query):
    parsed = urlparse(query if "://" in query else f"https://{query}")
    host = parsed.hostname or ""
    return host.lower().removeprefix("www.")


def host_candidates(host):
    host = (host or "").lower().removeprefix("www.")
    out = []
    if host:
        out.append(host)
    if host in COMMON_HOST_ALIASES:
        out.append(COMMON_HOST_ALIASES[host])
    parts = host.split(".") if host else []
    for prefix in ("m", "mobile", "old", "new", "api", "docs", "raw", "store"):
        if parts and parts[0] == prefix and len(parts) > 1:
            out.append(".".join(parts[1:]))
    for part in parts:
        out.append(part)
    seen = set()
    return [x for x in out if x and not (x in seen or seen.add(x))]


def _source_root(source, skills_dir=None):
    if skills_dir:
        skills_dir = Path(skills_dir)
        return skills_dir.parent if skills_dir.name == "domain-skills" else skills_dir
    if source == "shared":
        return ROOT
    if source == "project":
        return project_memory_root()
    return private_memory_root()


def _decay_days_for(meta, folder=""):
    kind = str(meta.get("kind") or "").lower()
    scope = str(meta.get("scope") or "").lower()
    text = " ".join([kind, scope, folder]).lower()
    if any(x in text for x in ("auth", "login", "account", "payment", "stripe")):
        return DECAY_DAYS["auth"] if "payment" not in text and "stripe" not in text else DECAY_DAYS["payment"]
    if any(x in text for x in ("selector", "dom", "browser", "upload")):
        return DECAY_DAYS["selector"]
    if any(x in text for x in ("facebook", "reddit", "linkedin", "tiktok", "social")):
        return DECAY_DAYS["social"]
    if any(x in text for x in ("api", "http", "public")):
        return DECAY_DAYS["api"]
    return DECAY_DAYS.get(kind, STALE_DAYS)


def read_skill(path, root=None, source="shared"):
    path = Path(path)
    root = Path(root) if root else _source_root(source)
    text = path.read_text()
    meta, body = _parse_frontmatter(text)
    try:
        rel = str(path.relative_to(root))
    except ValueError:
        rel = str(path)
    title = meta.get("title") or _first_heading(body) or path.stem
    summary = meta.get("summary") or _first_sentence(body)
    last_verified = meta.get("last_verified") or _date_from_text(text)
    verified_date = _parse_date(last_verified)
    age_days = (_today() - verified_date).days if verified_date else None
    decay_days = _decay_days_for(meta, path.parent.name)
    return {
        "path": path,
        "relative_path": rel,
        "folder": path.parent.name,
        "filename": path.name,
        "title": title,
        "summary": summary,
        "hosts": meta.get("hosts") or [],
        "aliases": meta.get("aliases") or [],
        "last_verified": last_verified,
        "age_days": age_days,
        "decay_days": decay_days,
        "stale": bool(age_days is not None and age_days > decay_days),
        "metadata": meta,
        "body": body,
        "text": text,
        "source": source,
        "root": root,
    }


def iter_skills(skills_dir=None, source="shared"):
    skills_dir = Path(skills_dir) if skills_dir else (
        DOMAIN_SKILLS if source == "shared" else project_domain_skills() if source == "project" else private_domain_skills()
    )
    if not skills_dir.is_dir():
        return
    root = skills_dir.parent if skills_dir.name == "domain-skills" else _source_root(source, skills_dir)
    for path in sorted(skills_dir.rglob("*.md")):
        if path.name == "index.md":
            continue
        yield read_skill(path, root=root, source=source)


def _host_match_score(skill, host, candidates):
    score = 0
    reasons = []
    hosts = [h.lower().removeprefix("www.") for h in skill["hosts"]]
    for skill_host in hosts:
        if host == skill_host or host.endswith("." + skill_host):
            score = max(score, 120)
            reasons.append(f"host:{skill_host}")
        elif skill_host in candidates:
            score = max(score, 100)
            reasons.append(f"host-alias:{skill_host}")
    if skill["folder"] in candidates:
        score = max(score, 90)
        reasons.append(f"folder:{skill['folder']}")
    if any(alias.lower() in candidates for alias in skill["aliases"]):
        score = max(score, 80)
        reasons.append("alias")
    if score and skill["source"] == "private":
        score += 6
        reasons.append("private-boost")
    if score and skill["source"] == "project":
        score += 12
        reasons.append("project-boost")
    return score, reasons


def _iter_sources(source="all", skills_dir=None, private_skills_dir=None):
    if skills_dir:
        yield "shared", Path(skills_dir)
        return
    if source in ("all", "shared"):
        yield "shared", DOMAIN_SKILLS
    if source in ("all", "project"):
        yield "project", project_domain_skills()
    if source in ("all", "private"):
        yield "private", Path(private_skills_dir) if private_skills_dir else private_domain_skills()


def _outcome_stats():
    stats = {}
    try:
        lines = outcomes_path().read_text().splitlines()
    except FileNotFoundError:
        return stats
    for line in lines:
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        path = event.get("path")
        outcome = event.get("outcome")
        if path not in stats:
            stats[path] = {k: 0 for k in OUTCOMES}
            stats[path]["score"] = 0
        if outcome in OUTCOMES:
            stats[path][outcome] += 1
            stats[path]["score"] += OUTCOME_WEIGHTS[outcome]
    return stats


def recall(query, limit=5, include_content=False, source="all", skills_dir=None, private_skills_dir=None):
    """Return ranked domain-skill memories for a URL, host, or text query."""
    text = (query or "").lower()
    host = host_from_query(query) if "." in query or "://" in query else ""
    candidates = host_candidates(host)
    results = []
    outcomes = _outcome_stats()
    for src, directory in _iter_sources(source, skills_dir, private_skills_dir):
        for skill in iter_skills(directory, source=src):
            score, reasons = _host_match_score(skill, host, candidates) if host else (0, [])
            hay = " ".join([
                skill["folder"],
                skill["filename"],
                skill["title"],
                skill["summary"],
                " ".join(skill["aliases"]),
                " ".join(skill["hosts"]),
            ]).lower()
            if score or not host:
                for token in re.findall(r"[a-z0-9][a-z0-9-]{2,}", text):
                    if token in {"http", "https", "www", "com", "org", "net", "api"}:
                        continue
                    if token in hay:
                        score += 8
                        reasons.append(f"text:{token}")
            if score:
                outcome = outcomes.get(skill["relative_path"], {})
                if outcome.get("score"):
                    score += outcome["score"]
                    reasons.append(f"outcomes:{outcome['score']:+d}")
                if skill["stale"]:
                    score -= 8
                    reasons.append(f"stale:{skill['age_days']}d>{skill['decay_days']}d")
                item = {
                    "path": skill["relative_path"],
                    "title": skill["title"],
                    "summary": skill["summary"],
                    "hosts": skill["hosts"],
                    "last_verified": skill["last_verified"],
                    "stale": skill["stale"],
                    "age_days": skill["age_days"],
                    "decay_days": skill["decay_days"],
                    "score": score,
                    "source": skill["source"],
                    "reasons": sorted(set(reasons)),
                    "outcomes": outcome,
                }
                if include_content:
                    item["content"] = skill["body"]
                results.append(item)
    results.sort(key=lambda x: (-x["score"], x["stale"], x["source"] not in ("project", "private"), x["path"]))
    results = results[:limit]
    if results and results[0]["stale"]:
        results[0]["warning"] = "top memory is stale; verify selectors, timings, and undocumented endpoints before relying on it"
    return results


def _lint_text(text, path="<memory>", source="shared", stale_days=STALE_DAYS):
    findings = []
    meta, _body = _parse_frontmatter(text)
    for pattern, label in PRIVATE_PATTERNS:
        for match in pattern.finditer(text):
            if "<" in match.group(0) or text[match.end():match.end() + 1] == "<":
                continue
            line = text[:match.start()].count("\n") + 1
            findings.append({
                "level": "error",
                "kind": "privacy",
                "path": path,
                "line": line,
                "source": source,
                "message": f"{label}: {match.group(0)[:80]}",
            })
    last_verified = meta.get("last_verified") or _date_from_text(text)
    if last_verified:
        verified_date = _parse_date(last_verified)
        if verified_date and (_today() - verified_date).days > stale_days:
            findings.append({
                "level": "warning",
                "kind": "stale",
                "path": path,
                "line": 1,
                "source": source,
                "message": f"last verified {last_verified} ({(_today() - verified_date).days} days ago)",
            })
    elif not meta.get("freshness"):
        findings.append({
            "level": "info",
            "kind": "unverified",
            "path": path,
            "line": 1,
            "source": source,
            "message": "no last_verified metadata or field-tested date",
        })
    return findings


def lint_memory(skills_dir=None, stale_days=STALE_DAYS, source="all", private_skills_dir=None):
    """Return hygiene findings for shared and/or private domain skills."""
    findings = []
    for src, directory in _iter_sources(source, skills_dir, private_skills_dir):
        for skill in iter_skills(directory, source=src):
            findings.extend(_lint_text(skill["text"], skill["relative_path"], src, stale_days))
    return findings


def record_memory_outcome(path, outcome, query="", notes=""):
    """Record whether a recalled memory helped. Stored outside the repo."""
    if outcome not in OUTCOMES:
        raise RuntimeError(f"unknown outcome {outcome!r}; expected one of {sorted(OUTCOMES)}")
    event = {
        "date": _today().isoformat(),
        "path": path,
        "outcome": outcome,
        "query": query,
        "notes": notes,
    }
    dest = outcomes_path()
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("a") as f:
        f.write(json.dumps(event, sort_keys=True) + "\n")
    return event


def list_memory_outcomes(path=None):
    events = []
    try:
        lines = outcomes_path().read_text().splitlines()
    except FileNotFoundError:
        return events
    for line in lines:
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if path is None or event.get("path") == path:
            events.append(event)
    return events


def set_preference(key, value):
    profile = _load_json(profile_path(), {"preferences": {}})
    profile.setdefault("preferences", {})[key] = value
    profile["updated_at"] = _today().isoformat()
    _write_json(profile_path(), profile)
    return {"key": key, "value": value}


def list_preferences():
    return _load_json(profile_path(), {"preferences": {}}).get("preferences", {})


def write_task_journal(title, summary="", outcome="", durable_lessons=None, details=""):
    """Write a private task journal. Use durable lessons to draft memory later."""
    today = _today().isoformat()
    root = journals_root()
    root.mkdir(parents=True, exist_ok=True)
    path = root / f"{today}-{_slugify(title, 'task')}.md"
    i = 2
    while path.exists():
        path = root / f"{today}-{_slugify(title, 'task')}-{i}.md"
        i += 1
    lessons = durable_lessons or []
    text = [
        _dump_frontmatter({"title": title, "date": today, "outcome": outcome}),
        f"# {title}",
        "",
        "## Summary",
        "",
        summary or "(add summary)",
        "",
        "## Durable lessons",
        "",
    ]
    text.extend([f"- {lesson}" for lesson in lessons] or ["- (none)"])
    text.extend(["", "## Details", "", details or "(add details)", ""])
    path.write_text("\n".join(text))
    return {"path": str(path)}


def distill_journal(ref, site=None, url=None, visibility="draft", drafts_dir=None):
    """Turn durable lessons from a private journal into a reviewable memory draft."""
    path = Path(ref).expanduser()
    if not path.exists():
        matches = sorted(journals_root().glob(f"*{_slugify(ref)}*.md"))
        if not matches:
            raise RuntimeError(f"journal not found: {ref}")
        if len(matches) > 1:
            raise RuntimeError(f"journal reference is ambiguous: {ref}")
        path = matches[0]
    text = path.read_text()
    meta, body = _parse_frontmatter(text)
    lessons_match = re.search(r"## Durable lessons\n\n(.*?)(?:\n## |\Z)", body, re.S)
    lessons = lessons_match.group(1).strip() if lessons_match else ""
    lessons = "\n".join(line for line in lessons.splitlines() if "(none)" not in line)
    title = f"Lessons from {meta.get('title') or _first_heading(body) or path.stem}"
    return learn(site=site, url=url, title=title, finding=lessons or body[:500], evidence=f"Distilled from journal {path}", visibility=visibility, drafts_dir=drafts_dir)


def learn_change(site=None, url=None, title=None, old=None, new=None, symptom=None, evidence=None,
                 confidence="medium", visibility="draft", drafts_dir=None):
    """Draft a structured memory update for changed selectors, waits, APIs, or flows."""
    title = title or "Behavior changed"
    finding = "\n".join([
        f"Old: {old or '(unknown)'}",
        f"Symptom: {symptom or '(describe failure)'}",
        f"New: {new or '(describe replacement)'}",
    ])
    return learn(site=site, url=url, title=title, finding=finding, evidence=evidence or "", confidence=confidence, visibility=visibility, kind="change", drafts_dir=drafts_dir)


def _site_from(site=None, url=None):
    if site:
        return _slugify(site)
    host = host_from_query(url or "")
    candidates = host_candidates(host)
    for candidate in candidates:
        if candidate in COMMON_HOST_ALIASES.values():
            return _slugify(candidate)
    return _slugify(candidates[0].split(".")[0] if candidates else "memory")


def _target_path(site, title, visibility, target_path=None):
    if target_path:
        return target_path.strip().lstrip("/")
    folder = _slugify(site)
    existing = sorted((DOMAIN_SKILLS / folder).glob("*.md"))
    if visibility == "shared" and len(existing) == 1:
        return f"domain-skills/{folder}/{existing[0].name}"
    return f"domain-skills/{folder}/{_slugify(title, 'learned-note')}.md"


def learn(site=None, url=None, title=None, finding=None, evidence=None, hosts=None, aliases=None,
          scope="public", confidence="medium", visibility="draft", kind="note",
          target_path=None, drafts_dir=None):
    """Create a reviewable memory draft. Does not publish to trusted memory."""
    site = _site_from(site, url)
    title = title or f"Learned note for {site}"
    finding = finding or ""
    evidence = evidence or ""
    host = host_from_query(url or "")
    hosts = list(hosts or ([host] if host else []))
    aliases = list(aliases or [])
    publish_visibility = visibility if visibility in ("private", "project") else "shared"
    today = _today().isoformat()
    summary = _first_sentence(finding) or title
    meta = {
        "status": "draft",
        "target_path": _target_path(site, title, publish_visibility, target_path),
        "hosts": hosts,
        "aliases": aliases,
        "scope": scope,
        "confidence": confidence,
        "kind": kind,
        "visibility": publish_visibility,
        "created_at": today,
        "last_verified": today,
        "source_url": url or "",
        "summary": summary,
    }
    body = f"# {title}\n\n## Finding\n\n{finding.strip() or '(add finding)'}\n\n## Evidence\n\n{evidence.strip() or '(add evidence)'}\n"
    text = _dump_frontmatter(meta) + body
    findings = _lint_text(text, path="<draft>", source="draft")
    root = Path(drafts_dir) if drafts_dir else memory_drafts_root()
    root.mkdir(parents=True, exist_ok=True)
    base = f"{today}-{site}-{_slugify(title)}"
    path = root / f"{base}.md"
    i = 2
    while path.exists():
        path = root / f"{base}-{i}.md"
        i += 1
    path.write_text(text)
    return {
        "id": path.stem,
        "path": str(path),
        "target_path": meta["target_path"],
        "visibility": publish_visibility,
        "lint": findings,
    }


def _draft_files(drafts_dir=None):
    root = Path(drafts_dir) if drafts_dir else memory_drafts_root()
    if not root.is_dir():
        return []
    return sorted(p for p in root.glob("*.md") if p.is_file())


def _resolve_draft(ref, drafts_dir=None):
    ref_path = Path(ref).expanduser()
    if ref_path.exists():
        return ref_path
    root = Path(drafts_dir) if drafts_dir else memory_drafts_root()
    matches = [p for p in _draft_files(root) if p.stem == ref or p.name == ref or p.stem.startswith(ref)]
    if not matches:
        raise RuntimeError(f"memory draft not found: {ref}")
    if len(matches) > 1:
        raise RuntimeError(f"memory draft is ambiguous: {ref}")
    return matches[0]


def list_memory_drafts(drafts_dir=None):
    out = []
    for path in _draft_files(drafts_dir):
        text = path.read_text()
        meta, body = _parse_frontmatter(text)
        findings = _lint_text(text, path.name, source="draft")
        out.append({
            "id": path.stem,
            "path": str(path),
            "title": meta.get("title") or _first_heading(body) or path.stem,
            "target_path": meta.get("target_path"),
            "visibility": meta.get("visibility", "shared"),
            "lint_errors": len([f for f in findings if f["level"] == "error"]),
            "lint_warnings": len([f for f in findings if f["level"] == "warning"]),
        })
    return out


def show_memory_draft(ref, drafts_dir=None):
    path = _resolve_draft(ref, drafts_dir)
    return path.read_text()


def _safe_target_path(target_path, visibility):
    target_path = (target_path or "").strip().lstrip("/")
    if not target_path.startswith("domain-skills/") or ".." in Path(target_path).parts:
        raise RuntimeError(f"unsafe target_path: {target_path}")
    root = project_memory_root() if visibility == "project" else private_memory_root() if visibility == "private" else ROOT
    return root / target_path


def _accepted_dir(drafts_dir=None):
    root = Path(drafts_dir) if drafts_dir else memory_drafts_root()
    return root / "accepted"


def _rejected_dir(drafts_dir=None):
    root = Path(drafts_dir) if drafts_dir else memory_drafts_root()
    return root / "rejected"


def _publish_body(title, body, last_verified):
    body = body.strip()
    body = re.sub(r"^# .+\n+", "", body)
    return f"### {title} ({last_verified})\n\n{body}\n"


def accept_memory(ref, drafts_dir=None):
    path = _resolve_draft(ref, drafts_dir)
    text = path.read_text()
    findings = _lint_text(text, path.name, source="draft")
    errors = [f for f in findings if f["level"] == "error"]
    if errors:
        raise RuntimeError(f"refusing to accept draft with privacy errors: {errors[0]['message']}")
    meta, body = _parse_frontmatter(text)
    visibility = meta.get("visibility") if meta.get("visibility") in ("private", "project") else "shared"
    dest = _safe_target_path(meta.get("target_path"), visibility)
    title = meta.get("title") or _first_heading(body) or path.stem
    last_verified = meta.get("last_verified") or _today().isoformat()
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        current = dest.read_text().rstrip()
        heading = "\n\n## Learned notes\n\n" if "\n## Learned notes" not in current else "\n\n"
        dest.write_text(current + heading + _publish_body(title, body, last_verified))
    else:
        new_meta = {
            "hosts": meta.get("hosts") or [],
            "aliases": meta.get("aliases") or [],
            "scope": meta.get("scope") or "public",
            "confidence": meta.get("confidence") or "medium",
            "kind": meta.get("kind") or "note",
            "last_verified": last_verified,
            "summary": meta.get("summary") or _first_sentence(body) or title,
        }
        dest.write_text(_dump_frontmatter(new_meta) + body.strip() + "\n")
    archive = _accepted_dir(drafts_dir)
    archive.mkdir(parents=True, exist_ok=True)
    moved = archive / path.name
    if moved.exists():
        moved = archive / f"{path.stem}-{datetime.now().strftime('%H%M%S')}.md"
    shutil.move(str(path), str(moved))
    return {"published_path": str(dest), "archived_draft": str(moved), "visibility": visibility}


def reject_memory(ref, drafts_dir=None):
    path = _resolve_draft(ref, drafts_dir)
    rejected = _rejected_dir(drafts_dir)
    rejected.mkdir(parents=True, exist_ok=True)
    moved = rejected / path.name
    if moved.exists():
        moved = rejected / f"{path.stem}-{datetime.now().strftime('%H%M%S')}.md"
    shutil.move(str(path), str(moved))
    return {"rejected_draft": str(moved)}


def _update_last_verified(path, value):
    text = path.read_text()
    meta, body = _parse_frontmatter(text)
    if meta:
        meta["last_verified"] = value
        path.write_text(_dump_frontmatter(meta) + body.lstrip())
    else:
        path.write_text(_dump_frontmatter({"last_verified": value}) + text)


def _fetch_url(url, timeout=12):
    req = urllib.request.Request(url, headers={"User-Agent": "browser-harness-memory-check/1.0 by local user"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", "replace")


def verify_memory(site="all", write=False, fetcher=None):
    fetcher = fetcher or _fetch_url
    names = sorted(CANARIES) if site in (None, "all") else [site]
    results = []
    for name in names:
        canary = CANARIES.get(name)
        if not canary:
            results.append({"site": name, "ok": False, "message": "no canary configured"})
            continue
        try:
            body = fetcher(canary["url"])
            ok = canary["contains"] in body
            message = "ok" if ok else f"missing marker {canary['contains']!r}"
        except Exception as e:
            ok = False
            message = str(e)
        target = ROOT / canary["target"]
        if ok and write and target.exists():
            _update_last_verified(target, _today().isoformat())
        results.append({"site": name, "ok": ok, "url": canary["url"], "target": canary["target"], "message": message})
    return results


def skill_index(skills_dir=None):
    """Return a generated markdown index of shared domain skills."""
    skills_dir = Path(skills_dir) if skills_dir else DOMAIN_SKILLS
    skills = list(iter_skills(skills_dir, source="shared"))
    lines = [
        "# Domain Skills Index",
        "",
        "Generated from `domain-skills/*/*.md`. Run `browser-harness --skills --write` to refresh.",
        "",
        f"Total skills: {len(skills)}",
        "",
        "| Skill | Hosts | Freshness | Summary |",
        "| --- | --- | --- | --- |",
    ]
    for skill in skills:
        hosts = ", ".join(skill["hosts"]) if skill["hosts"] else skill["folder"]
        if skill["last_verified"]:
            freshness = f"{skill['last_verified']}"
            if skill["stale"]:
                freshness += " (stale)"
        else:
            freshness = skill["metadata"].get("freshness") or "unverified"
        summary = (skill["summary"] or "").replace("\n", " ").replace("|", "\\|")
        lines.append(f"| `{skill['relative_path']}` | {hosts} | {freshness} | {summary} |")
    lines.append("")
    return "\n".join(lines)


def write_skill_index(path=None, skills_dir=None):
    """Write the generated shared domain-skill index."""
    dest = Path(path) if path else DOMAIN_SKILLS / "index.md"
    dest.parent.mkdir(parents=True, exist_ok=True)
    text = skill_index(skills_dir=skills_dir)
    dest.write_text(text)
    return {"path": str(dest), "skills": sum(1 for _ in iter_skills(skills_dir or DOMAIN_SKILLS, "shared"))}


def _memory_flags(skill):
    text = (skill["summary"] + "\n" + skill["body"]).lower()
    flags = set()
    pairs = [
        ("use_browser", ("browser required", "requires browser", "use the browser when")),
        ("avoid_browser", ("never use the browser", "no browser needed", "without a browser")),
        ("requires_auth", ("requires login", "requires auth", "requires an authenticated", "logged-in session required")),
        ("no_auth", ("no auth required", "no login required", "without auth", "no API key required")),
    ]
    for flag, needles in pairs:
        if any(needle in text for needle in needles):
            flags.add(flag)
    return flags


def detect_memory_conflicts(source="all"):
    skills = list(iter_skills(DOMAIN_SKILLS, "shared"))
    if source in ("all", "private") and private_domain_skills().is_dir():
        skills += list(iter_skills(private_domain_skills(), "private"))
    if source in ("all", "project") and project_domain_skills().is_dir():
        skills += list(iter_skills(project_domain_skills(), "project"))
    by_host = {}
    for skill in skills:
        keys = skill["hosts"] or [skill["folder"]]
        flags = _memory_flags(skill)
        for key in keys:
            by_host.setdefault(str(key).lower().removeprefix("www."), []).append((skill, flags))
    conflicts = []
    opposing = [("use_browser", "avoid_browser"), ("requires_auth", "no_auth")]
    for host, items in by_host.items():
        for left, right in opposing:
            left_items = [s for s, flags in items if left in flags]
            right_items = [s for s, flags in items if right in flags]
            left_paths = {s["relative_path"] for s in left_items}
            right_paths = {s["relative_path"] for s in right_items}
            if left_paths and right_paths and left_paths.isdisjoint(right_paths):
                conflicts.append({
                    "host": host,
                    "type": f"{left}_vs_{right}",
                    "left": sorted(left_paths),
                    "right": sorted(right_paths),
                })
    return conflicts


def reflect_memory():
    findings = lint_memory(source="all")
    stale = [f for f in findings if f["kind"] == "stale"]
    drafts = list_memory_drafts()
    conflicts = detect_memory_conflicts()
    outcomes = _outcome_stats()
    bad_outcomes = [
        {"path": path, **stats}
        for path, stats in outcomes.items()
        if stats.get("stale", 0) or stats.get("misleading", 0)
    ]
    private_candidates = []
    for skill in iter_skills(private_domain_skills(), "private"):
        if skill["metadata"].get("scope") == "public" and skill["metadata"].get("confidence") in ("high", "medium"):
            private_candidates.append(skill["relative_path"])
    return {
        "stale": stale,
        "drafts": drafts,
        "conflicts": conflicts,
        "bad_outcomes": bad_outcomes,
        "private_candidates": private_candidates,
        "preferences": list_preferences(),
    }


def print_reflect_memory(out=None):
    import sys
    out = out or sys.stdout
    report = reflect_memory()
    print("browser-harness memory reflection", file=out)
    print(f"  stale memories       {len(report['stale'])}", file=out)
    print(f"  pending drafts       {len(report['drafts'])}", file=out)
    print(f"  possible conflicts   {len(report['conflicts'])}", file=out)
    print(f"  bad outcomes         {len(report['bad_outcomes'])}", file=out)
    print(f"  promote candidates   {len(report['private_candidates'])}", file=out)
    print(f"  preferences          {len(report['preferences'])}", file=out)
    for item in report["stale"][:10]:
        print(f"  [stale] {item['source']}:{item['path']} - {item['message']}", file=out)
    for item in report["conflicts"][:10]:
        print(f"  [conflict] {item['host']} {item['type']}", file=out)
    for item in report["bad_outcomes"][:10]:
        print(f"  [outcome] {item['path']} stale={item.get('stale', 0)} misleading={item.get('misleading', 0)}", file=out)
    return 0


def print_recall(query, out=None):
    import sys
    out = out or sys.stdout
    matches = recall(query, limit=10)
    for m in matches:
        stale = " stale" if m["stale"] else ""
        reasons = ",".join(m.get("reasons") or [])
        print(f"{m['score']:>3} {m['source']:<7}{stale:<7} {m['path']} - {m['summary']} [{reasons}]", file=out)
    if not matches:
        print("no memory found", file=out)
    return 0


def print_memory_drafts(out=None):
    import sys
    out = out or sys.stdout
    drafts = list_memory_drafts()
    if not drafts:
        print("no memory drafts", file=out)
        return 0
    for d in drafts:
        lint = f"errors={d['lint_errors']} warnings={d['lint_warnings']}"
        print(f"{d['id']} [{d['visibility']}] {d['target_path']} {lint} - {d['title']}", file=out)
    return 0


def print_memory_doctor(out=None):
    import sys
    out = out or sys.stdout
    shared = lint_memory(source="shared")
    private = lint_memory(source="private")
    shared_errors = [f for f in shared if f["level"] == "error"]
    private_errors = [f for f in private if f["level"] == "error"]
    all_findings = shared + private
    warnings = [f for f in all_findings if f["level"] == "warning"]
    infos = [f for f in all_findings if f["level"] == "info"]
    shared_count = sum(1 for _ in iter_skills(DOMAIN_SKILLS, "shared"))
    private_count = sum(1 for _ in iter_skills(private_domain_skills(), "private"))
    print("browser-harness memory doctor", file=out)
    print(f"  shared skills     {shared_count}", file=out)
    print(f"  private skills    {private_count}", file=out)
    print(f"  shared errors     {len(shared_errors)}", file=out)
    print(f"  private errors    {len(private_errors)}", file=out)
    print(f"  warnings          {len(warnings)}", file=out)
    print(f"  unverified        {len(infos)}", file=out)
    for finding in shared_errors + private_errors + warnings + infos[:20]:
        print(
            f"  [{finding['level']}] {finding['source']}:{finding['path']}:{finding['line']} - {finding['message']}",
            file=out,
        )
    if len(infos) > 20:
        print(f"  ... {len(infos) - 20} more unverified skills", file=out)
    return 1 if shared_errors else 0


def print_verify_memory(site="all", write=False, out=None):
    import sys
    out = out or sys.stdout
    results = verify_memory(site, write=write)
    for result in results:
        mark = "ok" if result["ok"] else "FAIL"
        suffix = " updated" if result["ok"] and write else ""
        print(f"[{mark}] {result['site']} - {result['message']}{suffix}", file=out)
    return 0 if all(r["ok"] for r in results) else 1


def print_skill_index(write=False, out=None):
    import sys
    out = out or sys.stdout
    if write:
        result = write_skill_index()
        print(f"wrote {result['skills']} skills to {result['path']}", file=out)
    else:
        print(skill_index(), file=out)
    return 0


def print_outcome(path, outcome, query="", notes="", out=None):
    import sys
    out = out or sys.stdout
    event = record_memory_outcome(path, outcome, query=query, notes=notes)
    print(f"recorded {event['outcome']} for {event['path']}", file=out)
    return 0


def print_preferences(out=None):
    import sys
    out = out or sys.stdout
    prefs = list_preferences()
    if not prefs:
        print("no preferences", file=out)
        return 0
    for key in sorted(prefs):
        print(f"{key}: {prefs[key]}", file=out)
    return 0


def print_set_preference(key, value, out=None):
    import sys
    out = out or sys.stdout
    set_preference(key, value)
    print(f"set {key}", file=out)
    return 0
