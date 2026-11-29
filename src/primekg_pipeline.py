# ============================================================
# PrimeKG + Google KG PIPELINE  (Step 1 -> Step 4)
# 1) Knowledge Graph   2) Google KG matching
# 3) Match charts           4)  graph
# ============================================================
import os, json, math, random, time, textwrap
import requests
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, RegularPolygon, FancyArrowPatch

# ---------------- CONFIG ----------------
IN_COLAB = os.path.exists("/content")
DATA_DIR = os.environ.get("DATA_DIR", "/content" if IN_COLAB else "data")        # nodes.csv, edges.csv
OUT_DIR = os.environ.get("OUT_DIR", "/content" if IN_COLAB else "outputs")        # results, charts, graphs
os.makedirs(OUT_DIR, exist_ok=True)

# PrimeKG files on Harvard Dataverse (https://doi.org/10.7910/DVN/IXA7BM)
PRIMEKG_URLS = {
    "nodes.tab": "https://dataverse.harvard.edu/api/access/datafile/6180617",   # ~9 MB
    "edges.csv": "https://dataverse.harvard.edu/api/access/datafile/6180616",   # ~390 MB
}

def ensure_data():
    """Download PrimeKG automatically if nodes/edges files are missing from DATA_DIR."""
    os.makedirs(DATA_DIR, exist_ok=True)
    todo = {}
    if not any(os.path.exists(os.path.join(DATA_DIR, f)) for f in ("nodes.csv", "nodes.tab")):
        todo["nodes.tab"] = PRIMEKG_URLS["nodes.tab"]
    if not os.path.exists(os.path.join(DATA_DIR, "edges.csv")):
        todo["edges.csv"] = PRIMEKG_URLS["edges.csv"]
    for name, url in todo.items():
        dest = os.path.join(DATA_DIR, name)
        print(f"⬇️ Downloading {name} from Harvard Dataverse (first run only)...")
        with requests.get(url, stream=True, timeout=60) as r:
            r.raise_for_status()
            with open(dest + ".part", "wb") as f:
                for chunk in r.iter_content(1 << 20):
                    f.write(chunk)
        os.replace(dest + ".part", dest)

def read_nodes():
    """Read nodes.csv or nodes.tab; the separator is detected automatically."""
    path = next(os.path.join(DATA_DIR, f) for f in ("nodes.csv", "nodes.tab")
                if os.path.exists(os.path.join(DATA_DIR, f)))
    with open(path, encoding="utf-8") as f:
        sep = "\t" if "\t" in f.readline() else ","
    return pd.read_csv(path, sep=sep)
API_KEY = os.environ.get("GOOGLE_API_KEY", "")   # never hard-code your key; set it as an environment variable
SAMPLE_SIZE = 1000
RESULTS_FILE = os.path.join(OUT_DIR, "google_match_results.json")

# ============================================================
# STEP 1: KNOWLEDGE GRAPH BUILDER
# ============================================================
print("📂 Dataset load ho raha hai...")
ensure_data()
nodes_df = read_nodes()
edges_df = pd.read_csv(os.path.join(DATA_DIR, "edges.csv"),
                       usecols=["x_index", "y_index", "relation", "display_relation"])
print(f"✅ Total Nodes: {len(nodes_df):,}")
print(f"✅ Total Edges: {len(edges_df):,}")

print("\n🏗️ Knowledge Graph ban raha hai...")
kg = nx.DiGraph()
srcs = nodes_df["node_source"] if "node_source" in nodes_df.columns else ["unknown"] * len(nodes_df)
kg.add_nodes_from(
    (i, {"name": n, "type": t, "source": s})
    for i, n, t, s in zip(nodes_df["node_index"], nodes_df["node_name"], nodes_df["node_type"], srcs)
)
kg.add_edges_from(
    (x, y, {"label": r, "display": d})
    for x, y, r, d in zip(edges_df["x_index"], edges_df["y_index"],
                          edges_df["relation"], edges_df["display_relation"])
)
print(f"✅ Graph Ready: {kg.number_of_nodes():,} nodes, {kg.number_of_edges():,} edges")
del edges_df

# ============================================================
# STEP 2: GOOGLE KNOWLEDGE GRAPH MATCHING
# ============================================================
try:
    _HERE = os.path.dirname(os.path.abspath(__file__))
except NameError:                       # running inside a notebook cell
    _HERE = os.getcwd()
PRECOMPUTED = [os.path.join(d, "results", "google_match_results.json")
               for d in (os.getcwd(), os.path.dirname(_HERE))]
URL = "https://kgsearch.googleapis.com/v1/entities:search"

def search_google_kg(query, node_type):
    params = {"query": query, "key": API_KEY, "limit": 1, "indent": True,
              "types": {"drug": "Drug", "disease": "MedicalCondition"}.get(node_type)}
    try:
        resp = requests.get(URL, params=params, timeout=10)
        if resp.status_code == 200:
            items = resp.json().get("itemListElement", [])
            if items:
                res = items[0]["result"]
                return {"matched": True, "google_name": res.get("name", ""),
                        "google_types": res.get("@type", [])}
        elif resp.status_code in (400, 403):
            print("⚠️ API key problem:", resp.status_code)
    except requests.RequestException:
        pass
    return {"matched": False}

if os.path.exists(RESULTS_FILE):
    print(f"\n♻️ Existing Google results found, skipping re-matching: {RESULTS_FILE}")
    results = json.load(open(RESULTS_FILE))
elif any(os.path.exists(c) for c in PRECOMPUTED):
    ready = next(c for c in PRECOMPUTED if os.path.exists(c))
    print(f"\n✅ Using ready Google match results from the repository: {ready}")
    results = json.load(open(ready))
elif not API_KEY:
    print("\n⚠️ GOOGLE_API_KEY not set: skipping Google matching (graph visuals are still created)")
    results = []
else:
    cand = nodes_df[nodes_df["node_type"].isin(["drug", "disease"])][["node_name", "node_type"]].to_dict("records")
    random.seed(42)
    if len(cand) >= SAMPLE_SIZE:
        cand = random.sample(cand, SAMPLE_SIZE)
    print(f"\n🔍 {len(cand)} nodes match kiye jayenge...")
    results = []
    for c in cand:
        name, ntype = c["node_name"], c["node_type"]
        if not name:
            continue
        r = search_google_kg(name, ntype)
        rec = {"primekg_name": name, "primekg_type": ntype, "matched": r["matched"]}
        if r["matched"]:
            rec.update(google_name=r["google_name"], google_types=r["google_types"])
        results.append(rec)
        time.sleep(0.1)
    with open(RESULTS_FILE, "w") as f:
        json.dump(results, f, indent=2)
    print("✅ File Saved:", RESULTS_FILE)

# ============================================================
# STEP 3: MATCH CHARTS
# ============================================================
if results:
    total = len(results)
    matched = sum(r["matched"] for r in results)
    d_tot = sum(r["primekg_type"] == "drug" for r in results)
    d_mat = sum(r["primekg_type"] == "drug" and r["matched"] for r in results)
    s_tot = sum(r["primekg_type"] == "disease" for r in results)
    s_mat = sum(r["primekg_type"] == "disease" and r["matched"] for r in results)
    print(f"\n📊 Matched: {matched}/{total} ({matched / total * 100:.1f}%)  "
          f"💊 Drugs: {d_mat}  🦠 Diseases: {s_mat}")

    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    axes[0].pie([matched, total - matched],
                labels=[f"Matched\n({matched})", f"Not Matched\n({total - matched})"],
                colors=["#4CAF50", "#F44336"], autopct="%1.1f%%", startangle=90,
                textprops={"fontsize": 12})
    axes[0].set_title("Overall Google KG Match Rate", fontsize=15, fontweight="bold")
    x = range(2)
    axes[1].bar(x, [d_mat, s_mat], label="Matched", color="#4CAF50")
    axes[1].bar(x, [d_tot - d_mat, s_tot - s_mat], bottom=[d_mat, s_mat],
                label="Not Matched", color="#F44336")
    axes[1].set_xticks(x); axes[1].set_xticklabels(["Drugs", "Diseases"], fontsize=12)
    axes[1].set_ylabel("Number of Nodes", fontsize=12)
    axes[1].set_title("Drugs vs Diseases Match", fontsize=15, fontweight="bold")
    axes[1].legend()
    plt.tight_layout()
    chart_path = os.path.join(OUT_DIR, "final_match_charts.png")
    plt.savefig(chart_path, dpi=150)
    plt.show()
    print("✅ Chart Saved:", chart_path)

# ============================================================
# STEP 4:  VISUALIZATION
# ============================================================
gmatch = {r["primekg_name"]: r for r in results}
name_to_id = {d.get("name"): n for n, d in kg.nodes(data=True)}

BG = "#0b1220"
COLORS = {
    "drug": "#00e5ff", "disease": "#ff4d6d", "gene/protein": "#a78bfa",
    "effect/phenotype": "#ffd166", "anatomy": "#06d6a0", "pathway": "#f78c6b",
    "biological_process": "#4cc9f0", "molecular_function": "#b5e48c",
    "cellular_component": "#f72585", "exposure": "#ff9f1c",
}
def col(t): return COLORS.get(t, "#9aa5b1")
def short(t, n=34):
    t = str(t); return t if len(t) <= n else t[:n - 1] + "…"
def wrap(t, w=16): return textwrap.fill(short(t), w)

def glow(ax, xy, r, color):
    for s, a in [(1.9, .07), (1.5, .12), (1.2, .22)]:
        ax.add_patch(Circle(xy, r * s, color=color, alpha=a, zorder=3, lw=0))
    ax.add_patch(Circle(xy, r, facecolor=BG, edgecolor=color, lw=3, zorder=4))

def cloud(ax, xy):
    x, y = xy
    for dx, dy, r in [(-.25, 0, .28), (.05, .12, .34), (.3, 0, .27), (0, -.1, .3)]:
        ax.add_patch(Circle((x + dx, y + dy), r, color="#5c6b80", alpha=.55, zorder=2, lw=0))

def draw_hub(cid, max_neigh=8, fname=None):
    cd = kg.nodes[cid]
    nbrs = set(kg.successors(cid)) | set(kg.predecessors(cid))
    groups = {}
    for n in nbrs:
        groups.setdefault(kg.nodes[n].get("type", "?"), []).append(n)
    rng = random.Random(42)
    for g in groups.values():
        rng.shuffle(g)
    picked = []                      # alag-alag types barabar chuno
    while len(picked) < max_neigh and any(groups.values()):
        for t in list(groups):
            if groups[t] and len(picked) < max_neigh:
                picked.append(groups[t].pop())

    fig, ax = plt.subplots(figsize=(14, 14))
    fig.patch.set_facecolor(BG); ax.set_facecolor(BG); ax.axis("off")
    R1, R2, n = 4.8, 7.6, len(picked)

    cc = col(cd.get("type"))                       # centre hexagon
    for s, a in [(2.0, .06), (1.6, .1), (1.3, .18)]:
        ax.add_patch(RegularPolygon((0, 0), 6, radius=1.5 * s, color=cc, alpha=a, zorder=3, lw=0))
    ax.add_patch(RegularPolygon((0, 0), 6, radius=1.5, facecolor=BG, edgecolor=cc, lw=4, zorder=4))
    ax.text(0, 0.08, wrap(cd.get("name"), 13), ha="center", va="center", color="white",
            fontsize=11, fontweight="bold", zorder=6)
    ax.text(0, -0.95, cd.get("type", ""), ha="center", color=cc, fontsize=9, zorder=6)

    for i, nb in enumerate(picked):
        ang = 2 * math.pi * i / n + math.pi / n
        p1 = (R1 * math.cos(ang), R1 * math.sin(ang))
        p2 = (R2 * math.cos(ang), R2 * math.sin(ang))
        nd = kg.nodes[nb]; c = col(nd.get("type"))

        cloud(ax, p2)                              # source cloud -> node
        ax.add_patch(FancyArrowPatch(p2, p1, arrowstyle="-|>", mutation_scale=14, color="#7f8fa6",
                     lw=1.3, ls="--", shrinkA=22, shrinkB=30, zorder=1))
        ax.text(p2[0], p2[1] + .75, f"Source: {nd.get('source', 'unknown')}",
                ha="center", color="#9fb0c3", fontsize=8.5, zorder=6)

        fwd = kg.has_edge(cid, nb)                 # centre <-> node (relation label)
        a, b = ((0, 0), p1) if fwd else (p1, (0, 0))
        ed = kg.edges[(cid, nb)] if fwd else kg.edges[(nb, cid)]
        rel = ed.get("display") or ed.get("label") or "related"
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=22, color=c, lw=2.6,
                     shrinkA=50 if fwd else 30, shrinkB=30 if fwd else 50, zorder=2))
        ax.text(p1[0] * .6, p1[1] * .6, short(rel, 22), ha="center", va="center", fontsize=9,
                color="white", zorder=7, bbox=dict(boxstyle="round,pad=0.25", fc=BG, ec=c, lw=1.2))

        glow(ax, p1, .55, c)                       # neighbor node
        ax.text(p1[0], p1[1] - .95, wrap(nd.get("name"), 16), ha="center", va="top",
                color="white", fontsize=10, fontweight="bold", zorder=6)
        ax.text(p1[0], p1[1], nd.get("type", "?")[:3].upper(), ha="center", va="center",
                color=c, fontsize=9, fontweight="bold", zorder=6)

    g = gmatch.get(cd.get("name"))                 # Google KG badge
    if g and g["matched"]:
        txt = f"✔ Google KG match: {short(g.get('google_name'), 40)}\n{', '.join(g.get('google_types', [])[:3])}"
        gc = "#4CAF50"
    else:
        txt, gc = "✘ not found in Google KG", "#F44336"
    ax.text(0, -R2 - 1.8, txt, ha="center", va="center", color="white", fontsize=11, zorder=7,
            bbox=dict(boxstyle="round,pad=0.5", fc=BG, ec=gc, lw=2))

    for t in sorted({kg.nodes[x].get("type", "?") for x in picked} | {cd.get("type")}):
        ax.scatter([], [], s=140, color=col(t), label=t)
    ax.legend(loc="upper left", facecolor=BG, edgecolor="#2a3a55", labelcolor="white", fontsize=10)
    ax.set_title(f"PrimeKG Knowledge Graph  |  {cd.get('name')}", color="white",
                 fontsize=20, fontweight="bold", pad=20)
    lim = R2 + 2.5
    ax.set_xlim(-lim, lim); ax.set_ylim(-lim - 1.5, lim); ax.set_aspect("equal")

    safe = "".join(ch if ch.isalnum() else "_" for ch in str(cd.get("name"))[:20])
    fname = fname or os.path.join(OUT_DIR, f"hub_{safe}.png")
    plt.savefig(fname, dpi=200, facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.show()
    print("✅ Saved:", fname)
    return fname

def best(ntype):
    c = [name_to_id[r["primekg_name"]] for r in results
         if r["matched"] and r["primekg_type"] == ntype and r["primekg_name"] in name_to_id]
    if not c:   # Google results na hon to sirf sabse zyada connected node
        c = [n for n, d in kg.nodes(data=True) if d.get("type") == ntype]
    return max(c, key=kg.degree) if c else None

files_made = []
for t in ["drug", "disease"]:
    cid = best(t)
    if cid is not None:
        files_made.append(draw_hub(cid))

# Kisi khaas node ke liye:  draw_hub(name_to_id["Aspirin"])

try:                                                # Colab mein auto download
    from google.colab import files
    for p in files_made + ([chart_path] if results else []):
        files.download(p)
except ImportError:
    pass
