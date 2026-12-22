
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
from importlib import import_module


def _load(symbol, module):
    """Load a helper from this module or its containing package."""
    candidates = [module]
    if __package__:
        candidates.insert(0, f"{__package__}.{module}")

    last_error = None
    for candidate in candidates:
        try:
            return getattr(import_module(candidate), symbol)
        except (ImportError, AttributeError) as exc:
            last_error = exc
    raise ImportError(f"Could not load {symbol} from {module}") from last_error


fetch_all = _load("fetch_all", "fetch")
cluster_articles = _load("cluster_articles", "cluster")
analyze = _load("analyze", "analyze")

CACHE = Path(__file__).with_name("feed.json")

# Query params that identify a click, not an article — safe to strip so two
# links to the same piece compare equal.
_TRACKING = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content",
             "fbclid", "gclid", "mc_cid", "mc_eid", "ref", "ref_src", "spm"}


def _norm_link(url):
    """Return a canonicalized version of the URL, or empty string if it can't be parsed."""
    if not url:
        return ""
    try:
        parts = urlsplit(url.strip())
    except ValueError:
        return url.strip()
    host = parts.netloc.lower()
    query = urlencode([(k, v) for k, v in parse_qsl(parts.query)
                       if k.lower() not in _TRACKING])
    path = parts.path.rstrip("/") or "/"
    return urlunsplit((parts.scheme.lower(), host, path, query, ""))


def dedup(articles):
    """Return a list of articles with duplicates removed (by normalized link)."""
    seen = {}
    for a in articles:
        key = _norm_link(a["link"])
        if key and key not in seen:
            seen[key] = a
    return list(seen.values())


def _json_default(o):
    if isinstance(o, datetime):
        return o.isoformat()
    raise TypeError(f"not JSON serializable: {type(o)}")


def build(window_days=14):
    """Fetch everything and return the finished payload (no file written)."""
    raw = fetch_all()
    articles = dedup(raw)
    stories = analyze(cluster_articles(articles, window_days=window_days))
    return {
        "generated": datetime.now(timezone.utc).isoformat(),
        "fetched": len(raw),
        "dropped_duplicates": len(raw) - len(articles),
        "articles": len(articles),
        "story_count": len(stories),
        "stories": stories,
    }


def save(payload, path=CACHE):
    path.write_text(
        json.dumps(payload, default=_json_default, ensure_ascii=False),
        encoding="utf-8",
    )
    return path


def load(path=CACHE):
    """Read the cached payload, or None if it hasn't been built yet."""
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def build_and_save(window_days=14, path=CACHE):
    payload = build(window_days=window_days)
    save(payload, path)
    return payload


if __name__ == "__main__":
    t0 = time.time()
    payload = build_and_save()
    took = time.time() - t0

    counts = {}
    for s in payload["stories"]:
        counts[s["blindspot"]] = counts.get(s["blindspot"], 0) + 1

    kb = CACHE.stat().st_size / 1024
    print(f"\nfetched {payload['fetched']} articles, "
          f"dropped {payload['dropped_duplicates']} duplicates "
          f"-> {payload['articles']} unique")
    print(f"{payload['story_count']} stories  blindspots: {counts}")
    print(f"written to {CACHE.name} ({kb:.0f} KB) in {took:.1f}s\n")

    multi = [s for s in payload["stories"] if s["source_count"] >= 2]
    print(f"Top stories by independent sources ({len(multi)} multi-source):")
    for s in multi[:12]:
        tag = f"P{s['tiers']['primary']}/J{s['tiers']['press']}"
        print(f"  [{s['source_count']} src · {tag} · {s['blindspot']}] {s['headline']}")
