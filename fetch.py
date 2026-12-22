import re
import socket
import ssl
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from importlib import import_module
from urllib.request import Request, urlopen
from xml.etree import ElementTree

sources = import_module("sources")

SOURCES = sources.SOURCES

# A plain feed-reader User-Agent. (A fake browser UA actually triggers MORE
# Cloudflare 403s, because it then expects a JS challenge we can't answer.)
USER_AGENT = "astro-ground/0.1 (+personal astronomy news reader)"
socket.setdefaulttimeout(20)

# Verify TLS with certifi's CA bundle when available (fixes some SSL cert errors).
try:
    import certifi
    _SSL_CTX = ssl.create_default_context(cafile=certifi.where())
except Exception:
    _SSL_CTX = ssl.create_default_context()


class ParsedFeed:
    def __init__(self, entries, bozo=False, bozo_exception=None):
        self.entries = entries
        self.bozo = bozo
        self.bozo_exception = bozo_exception


def _local_name(tag):
    return tag.rsplit("}", 1)[-1]


def _child(element, name):
    for child in element:
        if _local_name(child.tag) == name:
            return child
    return None


def _text(element, name):
    child = _child(element, name)
    return (child.text or "") if child is not None else ""


def _entry_date(value):
    if not value:
        return None
    value = value.strip()
    parsed = None
    try:
        parsed = parsedate_to_datetime(value)          # RSS pubDate (RFC-822)
    except (TypeError, ValueError, OverflowError):
        parsed = None
    if parsed is None:
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))  # Atom ISO-8601
        except ValueError:
            return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _fetch_bytes(url, agent):
    request = Request(url, headers={
        "User-Agent": agent,
        "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml, */*",
        "Accept-Language": "en",
    })
    with urlopen(request, timeout=20, context=_SSL_CTX) as response:
        return response.read()


def _sanitize(raw):
    # Make slightly-broken feeds parseable: drop the encoding declaration,
    # escape bare & characters, and strip control chars that are illegal in XML.
    text = raw.decode("utf-8", "replace").lstrip("\ufeff")
    text = re.sub(r"<\?xml[^>]*\?>", "", text, count=1)
    text = re.sub(r"&(?!#?\w+;)", "&amp;", text)
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
    return text.encode("utf-8")


def parse_feed(url, agent):
    try:
        raw = _fetch_bytes(url, agent)
        try:
            root = ElementTree.fromstring(raw)
        except ElementTree.ParseError:
            root = ElementTree.fromstring(_sanitize(raw))   

        entries = []
        for item in root.iter():
            kind = _local_name(item.tag)
            if kind not in ("item", "entry"):
                continue

            title = _text(item, "title")
            summary = _text(item, "description") or _text(item, "summary")
            link = ""
            link_node = _child(item, "link")
            if link_node is not None:
                link = link_node.attrib.get("href", "") or (link_node.text or "")

            if kind == "item" and not link:
                link = _text(item, "guid")

            entries.append({
                "title": title,
                "link": link,
                "summary": summary,
                "published_parsed": _entry_date(
                    _text(item, "pubDate") or _text(item, "published") or _text(item, "updated")
                ).timetuple() if _entry_date(
                    _text(item, "pubDate") or _text(item, "published") or _text(item, "updated")
                ) else None,
            })
        return ParsedFeed(entries)
    except Exception as err:
        return ParsedFeed([], bozo=True, bozo_exception=err)


def clean(s=""):
    s = re.sub(r"<[^>]*>", " ", s or "")
    return re.sub(r"\s+", " ", s).strip()


def _parsed_date(entry):
    t = entry.get("published_parsed") or entry.get("updated_parsed")
    if t:
        return datetime(*t[:6], tzinfo=timezone.utc)
    return datetime.now(timezone.utc)

def fetch_source(src):
    try:
        feed = parse_feed(src["url"], USER_AGENT)
        # A broken feed is exposed through .bozo by the local parser.
        if feed.bozo and not feed.entries:
            print(f"  ! {src['name']} failed: {feed.bozo_exception}")
            return []

        articles = []
        for item in feed.entries:
            title = clean(item.get("title", ""))
            link = item.get("link") or item.get("id", "")
            summary = clean(item.get("summary", ""))[:300]
            if title and link:
                articles.append({
                    "source": src["name"],
                    "tier": src["tier"],
                    "category": src.get("category", "news"),
                    "title": title,
                    "link": link,
                    "summary": summary,
                    "published": _parsed_date(item),
                })
        return articles
    except Exception as err:
        print(f"  ! {src['name']} failed: {err}")
        return []


# Fetch every source in parallel and flatten into one article list.
def fetch_all():
    print(f"Fetching {len(SOURCES)} sources…")
    with ThreadPoolExecutor(max_workers=min(12, len(SOURCES))) as pool:
        results = pool.map(fetch_source, SOURCES)
    articles = [a for sub in results for a in sub]
    print(f"Got {len(articles)} articles.")
    return articles


if __name__ == "__main__":
    for a in fetch_all()[:15]:
        print(f"[{a['tier']}/{a['category']}] {a['source']}: {a['title']}")