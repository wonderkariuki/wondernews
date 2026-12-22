
import re

# Sensational / tabloid framing + stargazing FOMO. Tuned for astronomy so words
# that are legitimately descriptive here (monster black hole, supernova
# explosion, the mystery of dark matter) are NOT flagged as hype.
HYPE_WORDS = {
    # tabloid sensationalism
    "shocking", "shock", "mind-blowing", "mindblowing", "unbelievable",
    "jaw-dropping", "terrifying", "horrifying", "nightmare", "doomsday",
    "apocalypse", "apocalyptic", "miracle", "miraculous", "insane",
    "epic", "wow", "game-changing", "gamechanger", "bombshell",
    # "scientists are baffled" theatrics
    "baffled", "baffles", "baffling", "stumped", "puzzled",
    "defy", "defies", "defying", "impossible", "unexplained",
    "rewrite", "rewrites", "rewriting",
    # overcooked scare / life angle
    "killer", "catastrophic", "swallow", "devour", "aliens",
    # stargazing FOMO / "look up tonight!" promo
    "spectacular", "dazzling", "breathtaking", "must-see", "mustsee", "unmissable",
}

# Multi-word hype phrases, caught by a substring check.
HYPE_PHRASES = (
    "you won't believe", "you wont believe", "will blow your mind",
    "wait until you see", "what happens next", "here's why", "this is why",
    "could change everything", "scientists can't explain", "scientists cant explain",
    "defies physics", "breaks physics", "shouldn't exist", "should not exist",
    "end of the world", "too good to be true",
    # stargazing FOMO
    "don't miss", "dont miss", "can't miss", "cant miss", "do not miss",
    "once in a lifetime", "once-in-a-lifetime", "once in a generation",
    "last chance", "need to see", "you need to see",
    "light up the sky", "light up the night", "best of the year",
)


def _hype_hits(title):
    """How many sensational cues are in one headline."""
    low = title.lower()
    words = set(re.sub(r"[^a-z0-9\s-]", " ", low).split())
    hits = len(words & HYPE_WORDS)
    hits += sum(1 for p in HYPE_PHRASES if p in low)
    return hits


def _hype_score(titles):
    """0.0 (sober) to 1.0 (tabloid). Average cues per headline, capped at ~2."""
    if not titles:
        return 0.0
    avg = sum(_hype_hits(t) for t in titles) / len(titles)
    return round(min(avg / 2.0, 1.0), 2)


def _classify(primary_srcs, press_srcs, source_count):
    """The blindspot label — our astronomy analog of Ground News' lean blindspot."""
    if source_count < 2:
        return "single"              
    if press_srcs == 0:
        return "blindspot-science"  
    if primary_srcs == 0:
        return "press-only"     
    return "well-covered"      


def _representative(items):
    """Pick the headline to show: the least sensational one, preferring a
    primary (originator) source, then the shorter title as a tie-break."""
    def rank(a):
        return (_hype_hits(a["title"]),              
                0 if a["tier"] == "primary" else 1,  
                len(a["title"]))                  
    return min(items, key=rank)


def _public_article(a):
    """A clean copy for output — drop the internal clustering token sets."""
    return {
        "source": a["source"],
        "tier": a["tier"],
        "category": a.get("category", "news"),
        "title": a["title"],
        "link": a["link"],
        "summary": a.get("summary", ""),
        "published": a["published"],
    }


def analyze_cluster(cluster):
    items = cluster["items"]
   
    primary_srcs = {a["source"] for a in items if a["tier"] == "primary"}
    press_srcs = {a["source"] for a in items if a["tier"] == "press"}
    all_srcs = primary_srcs | press_srcs

    categories = {}
    for a in items:
        cat = a.get("category", "news")
        categories[cat] = categories.get(cat, 0) + 1

    rep = _representative(items)

    return {
        "headline": rep["title"],
        "link": rep["link"],
        "lead_source": rep["source"],
        "published": cluster["latest"],
        "sources": sorted(all_srcs),
        "source_count": len(all_srcs),
        "tiers": {"primary": len(primary_srcs), "press": len(press_srcs)},
        "categories": categories,
        "blindspot": _classify(len(primary_srcs), len(press_srcs), len(all_srcs)),
        "hype": _hype_score([a["title"] for a in items]),
        "articles": sorted(
            (_public_article(a) for a in items),
            key=lambda a: a["published"], reverse=True,
        ),
    }


def analyze(clusters):
    """Label every cluster and sort: broadest coverage first, newest as tie-break."""
    stories = [analyze_cluster(c) for c in clusters]
    stories.sort(key=lambda s: (s["source_count"], s["published"]), reverse=True)
    return stories


if __name__ == "__main__":
    import time
    from fetch import fetch_all
    from cluster import cluster_articles

    articles = fetch_all()
    t0 = time.time()
    stories = analyze(cluster_articles(articles))
    took = time.time() - t0

    counts = {}
    for s in stories:
        counts[s["blindspot"]] = counts.get(s["blindspot"], 0) + 1

    print(f"\n{len(articles)} articles -> {len(stories)} stories in {took:.2f}s")
    print(f"blindspots: {counts}\n")

    # Show the blindspots first — that's the whole point of the tool.
    def show(title, kind, limit):
        picks = [s for s in stories if s["blindspot"] == kind][:limit]
        if not picks:
            return
        print(title)
        for s in picks:
            tag = f"P{s['tiers']['primary']}/J{s['tiers']['press']}"
            hype = f"hype {s['hype']:.2f}" if s["hype"] else ""
            print(f"  [{s['source_count']} src · {tag}] {s['headline']}  {hype}")
            print(f"     {', '.join(s['sources'])}")
        print()

    show("SCIENCE BLINDSPOTS (originators only — press ignored it):", "blindspot-science", 8)
    show("PRESS-ONLY (no original source behind it):", "press-only", 8)
    print("WELL-COVERED (top by sources):")
    for s in [s for s in stories if s["blindspot"] == "well-covered"][:8]:
        tag = f"P{s['tiers']['primary']}/J{s['tiers']['press']}"
        print(f"  [{s['source_count']} src · {tag}] {s['headline']}")
