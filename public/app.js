
const state = { data: null, cat: "all", cov: "all", q: "" };
const LIMIT = 250;

// On your computer, server.py answers /api/feed. Online there is no Python server:
// GitHub rebuilds feed.json on a schedule and the page just reads that file.
const LOCAL = ["127.0.0.1", "localhost"].includes(location.hostname);

// Your three headline categories, in order, plus any extras you tagged.
const CAT_LABELS = {
  news: "Main articles", papers: "Papers", stargazing: "Stargazing",
  media: "Media", african: "African space", industry: "Industry",
};
const CAT_ORDER = ["news", "papers", "stargazing"];

const esc = (s = "") => s.replace(/[&<>"']/g, c =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

// A story's single "home" category = the one most of its articles share.
function dominant(cats) {
  let best = "news", n = -1;
  for (const [k, v] of Object.entries(cats || {})) if (v > n) { n = v; best = k; }
  return best;
}

async function load(refresh = false) {
  const status = document.getElementById("status");
  status.textContent = refresh
    ? "Re-crawling every feed… this takes about a minute."
    : "Loading…";
  try {
    const res = await fetch(LOCAL ? "/api/feed" + (refresh ? "?refresh=1" : "") : "feed.json");
    const data = await res.json();
    if (data.error) { status.textContent = "Error: " + data.error; return; }
    state.data = data;
    buildCategoryTabs();
    render();
  } catch (e) {
    status.textContent = LOCAL
      ? "Could not reach the server. Is server.py running?"
      : "Could not load the news. Please try again later.";
  }
}

function matches(s) {
  if (state.q) {
    const hay = (s.headline + " " + s.sources.join(" ")).toLowerCase();
    if (!hay.includes(state.q.toLowerCase())) return false;
  }
  if (state.cat !== "all" && dominant(s.categories) !== state.cat) return false;
  switch (state.cov) {
    case "blindspot": return s.blindspot === "blindspot-science" || s.blindspot === "press-only";
    case "covered":   return s.blindspot === "well-covered";
    default:          return true;
  }
}

const BADGE = {
  "blindspot-science": { label: "🔭 Science blindspot", cls: "b-science" },
  "press-only":        { label: "📰 Press-only",        cls: "b-press" },
  "well-covered":      { label: "✅ Well covered",       cls: "b-ok" },
  "single":            { label: "• Single source",      cls: "b-single" },
};

function cardHTML(s) {
  const b = BADGE[s.blindspot];
  const date = new Date(s.published).toLocaleDateString();
  const cat = dominant(s.categories);
  const catTag = `<span class="cat-tag">${esc(CAT_LABELS[cat] || cat)}</span>`;
  const hype = s.hype >= 0.3
    ? `<span class="hype">⚠ hype ${Math.round(s.hype * 100)}%</span>` : "";
  const tier = `<span class="tier">${s.tiers.primary} primary · ${s.tiers.press} press</span>`;
  const chips = s.articles.map(i =>
    `<a class="src ${i.tier}" href="${esc(i.link)}" target="_blank" rel="noopener"
        title="${esc(CAT_LABELS[i.category] || i.category)} — ${esc(i.title)}">${esc(i.source)}</a>`
  ).join("");
  return `<article class="card">
    <div class="meta">
      ${b ? `<span class="badge ${b.cls}">${b.label}</span>` : ""}
      ${catTag}
      <span>${s.source_count} source${s.source_count > 1 ? "s" : ""}</span>
      ${tier}
      ${hype}
      <span style="margin-left:auto">${date}</span>
    </div>
    <h2><a href="${esc(s.link)}" target="_blank" rel="noopener">${esc(s.headline)}</a></h2>
    <div class="sources">${chips}</div>
  </article>`;
}

function render() {
  const d = state.data;
  if (!d) return;
  const all = d.stories.filter(matches);
  const shown = all.slice(0, LIMIT);
  const extra = all.length - shown.length;
  document.getElementById("status").textContent =
    `${all.length} stories · ${d.articles} articles · ${d.dropped_duplicates} duplicates removed · ` +
    `updated ${new Date(d.generated).toLocaleString()}`;
  document.getElementById("feed").innerHTML =
    (shown.map(cardHTML).join("") || `<p class="empty">No stories match.</p>`) +
    (extra > 0 ? `<p class="empty">+${extra} more — narrow with search or a filter.</p>` : "");
}

// Category tabs: All, then your three in order, then any other tags present.
function buildCategoryTabs() {
  const present = new Set();
  for (const s of state.data.stories) present.add(dominant(s.categories));
  const ordered = [...CAT_ORDER.filter(c => present.has(c)),
                   ...[...present].filter(c => !CAT_ORDER.includes(c)).sort()];
  const nav = document.getElementById("cats");
  nav.innerHTML =
    `<button data-cat="all" class="active">All</button>` +
    ordered.map(c => `<button data-cat="${esc(c)}">${esc(CAT_LABELS[c] || c)}</button>`).join("");
  nav.querySelectorAll("[data-cat]").forEach(btn =>
    btn.addEventListener("click", () => {
      state.cat = btn.dataset.cat;
      nav.querySelectorAll("[data-cat]").forEach(b => b.classList.toggle("active", b === btn));
      render();
    }));
}

document.querySelectorAll("#cov [data-cov]").forEach(btn =>
  btn.addEventListener("click", () => {
    state.cov = btn.dataset.cov;
    document.querySelectorAll("#cov [data-cov]")
      .forEach(b => b.classList.toggle("active", b === btn));
    render();
  }));
document.getElementById("search")
  .addEventListener("input", e => { state.q = e.target.value; render(); });
const refreshBtn = document.getElementById("refresh");
if (LOCAL) refreshBtn.addEventListener("click", () => load(true));
else refreshBtn.remove();   // visitors cannot start a crawl

load();