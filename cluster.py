import re

STOPWORDS = set((
    "the a an and or of to in on for with from by at as is are was were be been being this that "
    "these those it its new study finds find how why what when who will can could may might over "
    "under into out about more most first after before using used use research scientists team "
    "space star stars planet planets galaxy galaxies universe cosmos astronomers astronomer "
    "observations observation discovery telescope mission nasa esa says could help reveals"
).split())


def _entity_tokens(title):
    """Rare, specific tokens — mission names, designations, acronyms, years.
    e.g. JWST, TOI-700, LIGO, M87, 2026. These are the strongest 'same story' clue."""
    out = set()
    for raw in re.split(r"[\s,.;:()\"'’]+", title):
        w = re.sub(r"[^A-Za-z0-9-]", "", raw)
        if not w:
            continue
        has_alpha = bool(re.search(r"[A-Za-z]", w))
        has_digit = bool(re.search(r"\d", w))
        all_caps = bool(re.fullmatch(r"[A-Z]{2,}", w))   # JWST, LIGO, NASA
        designation = has_alpha and has_digit            # M87, NGC1300, TOI-700, K2-18b
        # plain numbers (2026, 19, 120) are too weak — they merge unrelated daily posts
        if all_caps or designation:
            out.add(w.lower())
    return out


def _keyword_tokens(title):
    """Ordinary topic words, lowercased, minus stopwords and short noise."""
    words = re.sub(r"[^a-z0-9\s-]", " ", title.lower()).split()
    return {w for w in words if len(w) >= 4 and w not in STOPWORDS}


def _same_story(a_kw, a_ent, c_kw, c_ent):
    """Does an article (a_*) belong with a cluster (c_*)?"""
    shared_ent = len(a_ent & c_ent)
    shared_kw = len(a_kw & c_kw)
    if shared_ent >= 1 and shared_ent + shared_kw >= 2: 
        return True
    if shared_kw >= 3:                              
        return True
    return False


def cluster_articles(articles, window_days=14):
    """Group articles that are the same story.

    Greedy, time-windowed, single-link clustering. To stay fast on thousands of
    articles we keep an inverted index (token -> clusters that contain it), so each
    new article is only compared against clusters it shares a word with, not all.
    """
    window_s = window_days * 86400

    # enrich each article with its keyword / entity token sets
    items = [
        {**a, "_kw": _keyword_tokens(a["title"]), "_ent": _entity_tokens(a["title"])}
        for a in articles
    ]
    items.sort(key=lambda x: x["published"], reverse=True)   # newest first

    clusters = []       
    index = {}          

    for art in items:
        tokens = art["_kw"] | art["_ent"]

        # candidate clusters = those sharing at least one token (fast path)
        candidates = set()
        for t in tokens:
            candidates |= index.get(t, set())

        placed = None
        for ci in candidates:
            c = clusters[ci]
            if abs((c["latest"] - art["published"]).total_seconds()) > window_s:
                continue
            if _same_story(art["_kw"], art["_ent"], c["kw"], c["ent"]):
                placed = ci
                break

        if placed is None:                              # start a new cluster
            placed = len(clusters)
            # Match against the SEED article's tokens (fixed), NOT a growing union —
            # a union makes clusters drift and snowball into false mega-merges.
            clusters.append({"items": [], "kw": art["_kw"], "ent": art["_ent"],
                             "latest": art["published"]})
            for t in tokens:                            # index the seed's tokens only
                index.setdefault(t, set()).add(placed)

        c = clusters[placed]
        c["items"].append(art)
        if art["published"] > c["latest"]:
            c["latest"] = art["published"]

    return clusters


if __name__ == "__main__":
    import time
    from importlib import import_module

    try:
        fetch_all = import_module("fetch").fetch_all
    except (ImportError, AttributeError) as exc:
        raise RuntimeError("Could not load fetch_all from the fetch module") from exc

    articles = fetch_all()
    t0 = time.time()
    clusters = cluster_articles(articles)
    clusters.sort(key=lambda c: len({i["source"] for i in c["items"]}), reverse=True)

    multi = [c for c in clusters if len({i["source"] for i in c["items"]}) > 1]
    print(f"\n{len(articles)} articles -> {len(clusters)} clusters "
          f"({len(multi)} with 2+ sources) in {time.time() - t0:.2f}s\n")

    print("Top multi-source stories:")
    for c in clusters[:15]:
        srcs = sorted({i["source"] for i in c["items"]})
        if len(srcs) < 2:
            continue
        print(f"  [{len(srcs)} sources] {c['items'][0]['title']}")
        print(f"     {', '.join(srcs)}")
