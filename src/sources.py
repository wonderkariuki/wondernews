# AstroGround sources — vetted, reliable astronomy/space outlets.
#   tier     = "primary" (agency / observatory / journal / preprint — the originator)
#              "press"   (journalism reporting on primary work)
#   category = "news" | "papers" | "stargazing" | "media" | "african" | "industry"
# Notes: "# gnews" = Google News feed for a reliable org with no native feed.
#        "# verify" = open it in a browser once to confirm it's live.
# A dead feed is skipped automatically, so a stale URL never breaks the app.

SOURCES = [
    # ================= PRIMARY · space agencies =================
    {"name": "NASA",              "tier": "primary", "category": "news", "url": "https://www.nasa.gov/feed/"},
    {"name": "NASA JPL",          "tier": "primary", "category": "news", "url": "https://www.nasa.gov/centers-and-facilities/jpl/feed/"},
    {"name": "NASA Goddard",      "tier": "primary", "category": "news", "url": "https://www.nasa.gov/centers-and-facilities/goddard/feed/"},  # verify
    {"name": "ESA Top News",      "tier": "primary", "category": "news", "url": "https://www.esa.int/rssfeed/TopNews"},
    {"name": "ESA Space Science", "tier": "primary", "category": "news", "url": "https://www.esa.int/rssfeed/Our_Activities/Space_Science"},  # verify
    {"name": "Canadian Space Agency", "tier": "primary", "category": "news", "url": "https://www.asc-csa.gc.ca/rss/default_eng.xml"},
    {"name": "JAXA",              "tier": "primary", "category": "news", "url": "https://global.jaxa.jp/rss/press.rdf"},  # verify
    {"name": "ISRO",              "tier": "primary", "category": "news", "url": "https://news.google.com/rss/search?q=site:isro.gov.in&hl=en-US&gl=US&ceid=US:en"},  # gnews
    {"name": "UAE MBRSC",         "tier": "primary", "category": "news", "url": "https://news.google.com/rss/search?q=site:mbrsc.ae&hl=en-US&gl=US&ceid=US:en"},  # gnews
    {"name": "UK Space Agency",   "tier": "press",   "category": "news", "url": "https://news.google.com/rss/search?q=%22UK+Space+Agency%22&hl=en-GB&gl=GB&ceid=GB:en"},  # gnews
    {"name": "DLR (Germany)",     "tier": "press",   "category": "news", "url": "https://news.google.com/rss/search?q=%22German+Aerospace+Center%22+OR+DLR+space&hl=en-US&gl=US&ceid=US:en"},  # gnews
    {"name": "CNES (France)",     "tier": "press",   "category": "news", "url": "https://news.google.com/rss/search?q=CNES+space&hl=en-US&gl=US&ceid=US:en"},  # gnews

    # ================= PRIMARY · observatories & institutes =================
    {"name": "ESO",               "tier": "primary", "category": "news", "url": "https://www.eso.org/public/news/feed/"},
    {"name": "NOIRLab",           "tier": "primary", "category": "news", "url": "https://noirlab.edu/public/news/feed/"},
    {"name": "ESA/Hubble",        "tier": "primary", "category": "media", "url": "https://feeds.feedburner.com/esahubble/announcements"},
    {"name": "ESA/Webb",          "tier": "primary", "category": "media", "url": "https://feeds.feedburner.com/esawebb/news/"},
    {"name": "Hubble POTW",       "tier": "primary", "category": "media", "url": "https://feeds.feedburner.com/hubble_potw/"},
    {"name": "ALMA",              "tier": "primary", "category": "news", "url": "https://www.hq.eso.org/sci/facilities/alma/news/rss.xml"},
    {"name": "NRAO",              "tier": "primary", "category": "news", "url": "https://public.nrao.edu/feed/"},  # verify
    {"name": "SETI Institute",    "tier": "primary", "category": "news", "url": "https://phys.org/rss-feed/partners/seti-institute/"},
    {"name": "Rubin Observatory", "tier": "primary", "category": "news", "url": "https://news.google.com/rss/search?q=site:rubinobservatory.org&hl=en-US&gl=US&ceid=US:en"},  # gnews
    {"name": "SKA Observatory",   "tier": "primary", "category": "news", "url": "https://news.google.com/rss/search?q=site:skao.int&hl=en-US&gl=US&ceid=US:en"},  # gnews
    {"name": "Keck Observatory",  "tier": "primary", "category": "news", "url": "https://news.google.com/rss/search?q=site:keckobservatory.org&hl=en-US&gl=US&ceid=US:en"},  # gnews
    {"name": "Subaru Telescope",  "tier": "primary", "category": "news", "url": "https://news.google.com/rss/search?q=site:subarutelescope.org&hl=en-US&gl=US&ceid=US:en"},  # gnews
    {"name": "Event Horizon Telescope", "tier": "primary", "category": "news", "url": "https://news.google.com/rss/search?q=%22Event+Horizon+Telescope%22&hl=en-US&gl=US&ceid=US:en"},  # gnews
    {"name": "LIGO",              "tier": "primary", "category": "news", "url": "https://news.google.com/rss/search?q=LIGO+gravitational+waves&hl=en-US&gl=US&ceid=US:en"},  # gnews
    {"name": "Chandra X-ray",     "tier": "primary", "category": "news", "url": "https://news.google.com/rss/search?q=site:chandra.harvard.edu&hl=en-US&gl=US&ceid=US:en"},  # gnews
    {"name": "Royal Astronomical Society", "tier": "primary", "category": "news", "url": "https://news.google.com/rss/search?q=site:ras.ac.uk&hl=en-GB&gl=GB&ceid=GB:en"},  # gnews
    {"name": "IAU",               "tier": "primary", "category": "news", "url": "https://news.google.com/rss/search?q=site:iau.org&hl=en-US&gl=US&ceid=US:en"},  # gnews

    # ================= PRIMARY · papers & journals =================
    {"name": "arXiv astro-ph",        "tier": "primary", "category": "papers", "url": "https://rss.arxiv.org/rss/astro-ph"},
    {"name": "arXiv astro-ph.GA",     "tier": "primary", "category": "papers", "url": "https://rss.arxiv.org/rss/astro-ph.GA"},
    {"name": "arXiv astro-ph.CO",     "tier": "primary", "category": "papers", "url": "https://rss.arxiv.org/rss/astro-ph.CO"},
    {"name": "arXiv astro-ph.EP",     "tier": "primary", "category": "papers", "url": "https://rss.arxiv.org/rss/astro-ph.EP"},
    {"name": "arXiv astro-ph.HE",     "tier": "primary", "category": "papers", "url": "https://rss.arxiv.org/rss/astro-ph.HE"},
    {"name": "arXiv astro-ph.SR",     "tier": "primary", "category": "papers", "url": "https://rss.arxiv.org/rss/astro-ph.SR"},
    {"name": "arXiv astro-ph.IM",     "tier": "primary", "category": "papers", "url": "https://rss.arxiv.org/rss/astro-ph.IM"},
    {"name": "arXiv gr-qc",           "tier": "primary", "category": "papers", "url": "https://rss.arxiv.org/rss/gr-qc"},
    {"name": "Nature Astronomy",      "tier": "primary", "category": "papers", "url": "https://www.nature.com/natastron.rss"},
    {"name": "AAS Nova",              "tier": "primary", "category": "papers", "url": "https://aasnova.org/feed/"},

    # ================= PRESS · paper digests =================
    {"name": "Astrobites",            "tier": "press",   "category": "papers", "url": "https://news.google.com/rss/search?q=site:astrobites.org&hl=en-US&gl=US&ceid=US:en"},  # gnews (Cloudflare blocks native feed)

    # ================= PRESS · science journalism =================
    {"name": "Space.com",             "tier": "press", "category": "news", "url": "https://www.space.com/feeds/all"},
    {"name": "Phys.org Astronomy",    "tier": "press", "category": "news", "url": "https://phys.org/rss-feed/space-news/astronomy/"},
    {"name": "Phys.org Space",        "tier": "press", "category": "news", "url": "https://phys.org/rss-feed/space-news/"},
    {"name": "Phys.org Planetary",    "tier": "press", "category": "news", "url": "https://phys.org/rss-feed/space-news/planetary-sciences/"},
    {"name": "Universe Today",        "tier": "press", "category": "news", "url": "https://www.universetoday.com/feed/"},
    {"name": "ScienceDaily Space",    "tier": "press", "category": "news", "url": "https://www.sciencedaily.com/rss/space_time.xml"},
    {"name": "ScienceDaily Astronomy","tier": "press", "category": "news", "url": "https://www.sciencedaily.com/rss/space_time/astronomy.xml"},
    {"name": "New Scientist Space",   "tier": "press", "category": "news", "url": "https://www.newscientist.com/subject/space/feed/"},
    {"name": "Science News",          "tier": "press", "category": "news", "url": "https://www.sciencenews.org/feed"},
    {"name": "Quanta Magazine",       "tier": "press", "category": "news", "url": "https://api.quantamagazine.org/feed/"},
    {"name": "Ars Technica Science",  "tier": "press", "category": "news", "url": "https://feeds.arstechnica.com/arstechnica/science"},
    {"name": "Live Science Space",    "tier": "press", "category": "news", "url": "https://www.livescience.com/feeds/all"},
    {"name": "Cosmos Magazine",       "tier": "press", "category": "news", "url": "https://news.google.com/rss/search?q=site:cosmosmagazine.com&hl=en-US&gl=US&ceid=US:en"},  # gnews (Cloudflare blocks native feed)
    {"name": "Astronomy.com",         "tier": "press", "category": "news", "url": "https://www.astronomy.com/feed/"},
    {"name": "Physics World",         "tier": "press", "category": "news", "url": "https://physicsworld.com/c/astronomy-space/feed/"},  # verify
    {"name": "Planetary Society",     "tier": "press", "category": "news", "url": "https://www.planetary.org/rss/articles"},
    {"name": "Scientific American",   "tier": "press", "category": "news", "url": "https://news.google.com/rss/search?q=site:scientificamerican.com+space+OR+astronomy&hl=en-US&gl=US&ceid=US:en"},  # gnews
    {"name": "The Conversation",      "tier": "press", "category": "news", "url": "https://news.google.com/rss/search?q=site:theconversation.com+astronomy+OR+space&hl=en-US&gl=US&ceid=US:en"},  # gnews

    # ================= PRESS · spaceflight / industry =================
    {"name": "SpaceNews",             "tier": "press", "category": "industry", "url": "https://spacenews.com/feed/"},
    {"name": "Spaceflight Now",       "tier": "press", "category": "industry", "url": "https://spaceflightnow.com/feed/"},
    {"name": "NASASpaceflight",       "tier": "press", "category": "industry", "url": "https://www.nasaspaceflight.com/feed/"},
    {"name": "The Space Review",      "tier": "press", "category": "industry", "url": "https://www.thespacereview.com/articles.xml"},
    {"name": "SpaceDaily",            "tier": "press", "category": "industry", "url": "http://www.spacedaily.com/spacedaily.xml"},  # verify

    # ================= PRESS · stargazing / observing =================
    {"name": "Sky & Telescope",       "tier": "press", "category": "stargazing", "url": "https://skyandtelescope.org/feed/"},
    {"name": "EarthSky",              "tier": "press", "category": "stargazing", "url": "https://earthsky.org/feed/"},
    {"name": "Astronomy Now",         "tier": "press", "category": "stargazing", "url": "https://astronomynow.com/feed/"},  # verify
    {"name": "BBC Sky at Night",      "tier": "press", "category": "stargazing", "url": "https://news.google.com/rss/search?q=site:skyatnightmagazine.com&hl=en-GB&gl=GB&ceid=GB:en"},  # gnews

    # ================= PRIMARY · media / imagery =================
    {"name": "APOD",                  "tier": "primary", "category": "media", "url": "https://science.nasa.gov/feed/apod-basic/"},  # verify

    # ================= AFRICAN space =================
    {"name": "Space in Africa",       "tier": "press",   "category": "african", "url": "https://spaceinafrica.com/feed/"},  # verify
    {"name": "Kenya Space Agency",    "tier": "primary", "category": "african", "url": "https://news.google.com/rss/search?q=site:ksa.go.ke&hl=en-KE&gl=KE&ceid=KE:en"},  # gnews
    {"name": "KSA coverage",          "tier": "press",   "category": "african", "url": "https://news.google.com/rss/search?q=%22Kenya+Space+Agency%22&hl=en-KE&gl=KE&ceid=KE:en"},  # gnews
    {"name": "SANSA (S. Africa)",     "tier": "primary", "category": "african", "url": "https://news.google.com/rss/search?q=site:sansa.org.za&hl=en-US&gl=US&ceid=US:en"},  # gnews
    {"name": "African Space Agency",  "tier": "primary", "category": "african", "url": "https://news.google.com/rss/search?q=%22African+Space+Agency%22&hl=en-US&gl=US&ceid=US:en"},  # gnews
    {"name": "NASRDA (Nigeria)",      "tier": "primary", "category": "african", "url": "https://news.google.com/rss/search?q=NASRDA+OR+%22Nigeria+space+agency%22&hl=en-US&gl=US&ceid=US:en"},  # gnews
    {"name": "Egyptian Space Agency", "tier": "primary", "category": "african", "url": "https://news.google.com/rss/search?q=%22Egyptian+Space+Agency%22&hl=en-US&gl=US&ceid=US:en"},  # gnews
]
