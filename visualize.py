import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
import numpy as np
from matplotlib.patches import FancyBboxPatch
from matplotlib.lines import Line2D

# ══════════════════════════════════════════════════════════════════════════════
#  DESIGN SYSTEM  —  Enterprise / Data-Analytics Aesthetic
#  Inspired by: Vercel, Linear, Figma, Bloomberg dashboards
# ══════════════════════════════════════════════════════════════════════════════
BG        = "#0f1117"   # near-black — deep background
SURFACE   = "#1a2035"   # card / panel surface
SURFACE_2 = "#232d45"   # elevated layer
BORDER    = "#2e3f5c"   # subtle border
TEXT_HI   = "#e8edf5"   # primary text
TEXT_MED  = "#8899b4"   # secondary / label text
TEXT_LO   = "#4a5a77"   # muted / placeholder

ACCENT    = "#3b82f6"   # blue-500  — primary action / accent
ACCENT_2  = "#6366f1"   # indigo-500 — secondary accent

TRAFFIC = {
    "low":    "#22c55e",   # green-500   — free-flowing
    "medium": "#f59e0b",   # amber-500   — moderate congestion
    "high":   "#ef4444",   # red-500     — heavy congestion
    "bridge": "#818cf8",   # indigo-400  — critical infrastructure
}

# ── Load graph data (ORIGINAL LOGIC — UNCHANGED) ─────────────────────────────
G = nx.Graph()

with open("graph.txt", "r") as f:
    lines = f.readlines()

n = int(lines[0])
node_names = []
for i in range(1, n + 1):
    node_names.append(lines[i].strip())

bridges = []
reading_bridges = False


for line in lines[n + 1:]:
    line = line.strip()
    if line == "BRIDGES":
        reading_bridges = True
        continue
    if reading_bridges:
        u, v = map(int, line.split())
        bridges.append((u, v))
    else:
        u, v, w, load = map(int, line.split())
        if load > 70:
            color = TRAFFIC["high"]
        elif load > 40:
            color = TRAFFIC["medium"]
        else:
            color = TRAFFIC["low"]
        G.add_edge(u, v, weight=w, load=load, color=color)

# ── Derive per-edge display properties (ORIGINAL LOGIC — UNCHANGED) ───────────
edge_colors = []
edge_widths = []
for u, v in G.edges():
    is_bridge = (u, v) in bridges or (v, u) in bridges
    edge_colors.append(TRAFFIC["bridge"] if is_bridge else G[u][v]["color"])
    edge_widths.append(max(1.2, G[u][v]["load"] / 18.0))

labels          = {i: node_names[i] for i in G.nodes()}
edge_label_data = nx.get_edge_attributes(G, "weight")
pos             = nx.spring_layout(G, k=0.6, iterations=50, seed=42)

# ── Compute stats for the sidebar ─────────────────────────────────────────────
all_loads  = [G[u][v]["load"] for u, v in G.edges()] or [0]
avg_load   = float(np.mean(all_loads))
max_load   = float(np.max(all_loads))
n_critical = sum(1 for l in all_loads if l > 70)
n_bridges  = len(bridges)

# ══════════════════════════════════════════════════════════════════════════════
#  FIGURE  —  18 × 11 inches, manually placed axes for precise control
# ══════════════════════════════════════════════════════════════════════════════
fig = plt.figure(figsize=(18, 11), facecolor=BG)

# ── Header bar (title region) ──────────────────────────────────────────────────
ax_hdr = fig.add_axes([0.0, 0.91, 1.0, 0.09], facecolor=SURFACE)
ax_hdr.set_xlim(0, 1); ax_hdr.set_ylim(0, 1); ax_hdr.axis("off")

# Vertical accent stripe on the left of the header
ax_hdr.add_patch(FancyBboxPatch(
    (0.0, 0.0), 0.004, 1.0,
    boxstyle="square,pad=0", facecolor=ACCENT,
    edgecolor="none", transform=ax_hdr.transAxes, zorder=3
))

ax_hdr.text(0.018, 0.68, "Smart City Infrastructure Analyzer",
            ha="left", va="top", fontsize=17, fontweight="bold",
            color=TEXT_HI, transform=ax_hdr.transAxes)
ax_hdr.text(0.018, 0.26, "Urban Traffic Network  ·  Graph Analysis Dashboard  ·  Real-Time Load Monitoring",
            ha="left", va="bottom", fontsize=9, color=TEXT_MED,
            transform=ax_hdr.transAxes)

# Separator line below header
fig.add_artist(plt.Line2D([0, 1], [0.91, 0.91],
               transform=fig.transFigure,
               color=BORDER, linewidth=1.2))

# ── Main graph panel ───────────────────────────────────────────────────────────
ax = fig.add_axes([0.01, 0.04, 0.63, 0.86], facecolor=SURFACE)
ax.set_xlim(-1.15, 1.15); ax.set_ylim(-1.15, 1.15)
ax.axis("off")

# Subtle dot-grid background texture
gx = np.linspace(-1.1, 1.1, 28)
gy = np.linspace(-1.1, 1.1, 18)
for xi in gx:
    for yi in gy:
        ax.plot(xi, yi, ".", color=BORDER, markersize=1.0, alpha=0.5, zorder=0)

# Panel border
for spine in ax.spines.values():
    spine.set_visible(True)
    spine.set_edgecolor(BORDER)
    spine.set_linewidth(1.2)

# ── Draw edges ────────────────────────────────────────────────────────────────
for (u, v), col, w in zip(G.edges(), edge_colors, edge_widths):
    xs = [pos[u][0], pos[v][0]]
    ys = [pos[u][1], pos[v][1]]
    # Subtle soft shadow pass
    ax.plot(xs, ys, color=col, linewidth=w + 3, alpha=0.08, solid_capstyle="round", zorder=1)
    # Main edge line
    ax.plot(xs, ys, color=col, linewidth=w,     alpha=0.85, solid_capstyle="round", zorder=2)

# ── Draw nodes ────────────────────────────────────────────────────────────────
node_list = list(G.nodes())
nx_vals   = [pos[nd][0] for nd in node_list]
ny_vals   = [pos[nd][1] for nd in node_list]

# Outer ring (depth / shadow)
ax.scatter(nx_vals, ny_vals, s=820, color=SURFACE_2,
           edgecolors=BORDER, linewidths=1.8, zorder=3, alpha=0.9)
# Inner fill
ax.scatter(nx_vals, ny_vals, s=500, color=SURFACE,
           edgecolors=ACCENT, linewidths=1.6, zorder=4)

# ── Node labels ───────────────────────────────────────────────────────────────
for nd in node_list:
    x, y = pos[nd]
    ax.text(x, y, labels[nd],
            fontsize=7.5, fontweight="semibold",
            color=TEXT_HI, ha="center", va="center", zorder=5,
            path_effects=[pe.withStroke(linewidth=3, foreground=SURFACE)])

# ── Edge weight labels (badge-style) ─────────────────────────────────────────
for (u, v), wt in edge_label_data.items():
    mx = (pos[u][0] + pos[v][0]) / 2
    my = (pos[u][1] + pos[v][1]) / 2
    ax.text(mx, my, str(wt),
            fontsize=7, color=TEXT_MED, ha="center", va="center", zorder=6,
            bbox=dict(boxstyle="round,pad=0.22", fc=SURFACE_2,
                      ec=BORDER, lw=0.8, alpha=0.95))

# ── Panel label (top-left watermark) ──────────────────────────────────────────
ax.text(0.012, 0.988, "NETWORK TOPOLOGY",
        fontsize=7.5, color=TEXT_LO, fontweight="bold",
        ha="left", va="top", transform=ax.transAxes, zorder=7)

# ══════════════════════════════════════════════════════════════════════════════
#  SIDEBAR  —  Metric cards + legend
# ══════════════════════════════════════════════════════════════════════════════
ax_s = fig.add_axes([0.655, 0.04, 0.335, 0.86], facecolor=BG)
ax_s.set_xlim(0, 1); ax_s.set_ylim(0, 1); ax_s.axis("off")

# Separator line between graph and sidebar
fig.add_artist(plt.Line2D([0.653, 0.653], [0.04, 0.91],
               transform=fig.transFigure,
               color=BORDER, linewidth=1.0))

# ── Helper: draw a metric card ────────────────────────────────────────────────
def metric_card(ax, x, y, w, h, title, value, subtitle, bar_color=ACCENT):
    # Card background
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.008",
        facecolor=SURFACE, edgecolor=BORDER,
        linewidth=0.9, transform=ax.transAxes, zorder=2
    ))
    # Left accent bar
    ax.add_patch(FancyBboxPatch(
        (x, y + 0.012), 0.009, h - 0.024,
        boxstyle="round,pad=0",
        facecolor=bar_color, edgecolor="none",
        transform=ax.transAxes, zorder=3
    ))
    # Title
    ax.text(x + 0.04, y + h - 0.014, title.upper(),
            fontsize=6.8, color=TEXT_MED, fontweight="normal",
            ha="left", va="top", transform=ax.transAxes)
    # Value
    ax.text(x + 0.04, y + h * 0.46, str(value),
            fontsize=20, color=TEXT_HI, fontweight="bold",
            ha="left", va="center", transform=ax.transAxes)
    # Subtitle
    ax.text(x + 0.04, y + 0.014, subtitle,
            fontsize=6.8, color=TEXT_LO,
            ha="left", va="bottom", transform=ax.transAxes)

# ── Section header helper ──────────────────────────────────────────────────────
def section_label(ax, y, text):
    ax.text(0.04, y, text.upper(),
            fontsize=7, color=TEXT_LO, fontweight="bold",
            ha="left", va="top", transform=ax.transAxes)
    ax.plot([0.04, 0.96], [y - 0.012, y - 0.012],
            color=BORDER, linewidth=0.7, transform=ax.transAxes)

# ── Metric cards ──────────────────────────────────────────────────────────────
section_label(ax_s, 0.975, "Network Overview")

card_w = 0.42
card_h = 0.135
gap    = 0.04

cards = [
    (0.03, 0.805, "Total Nodes",   str(G.number_of_nodes()), "Intersections / Zones",   ACCENT),
    (0.55, 0.805, "Total Edges",   str(G.number_of_edges()), "Road Segments",            ACCENT_2),
    (0.03, 0.645, "Avg Load",      f"{avg_load:.1f}%",       "Network-wide average",     TRAFFIC["medium"]),
    (0.55, 0.645, "Peak Load",     f"{max_load:.0f}%",       "Highest congestion",       TRAFFIC["high"]),
    (0.03, 0.485, "Critical Roads",str(n_critical),          "Load > 70% threshold",     TRAFFIC["high"]),
    (0.55, 0.485, "Bridges",       str(n_bridges),           "Critical infrastructure",  TRAFFIC["bridge"]),
]

for cx, cy, title, val, sub, col in cards:
    metric_card(ax_s, cx, cy, card_w, card_h, title, val, sub, bar_color=col)

# ── Traffic Legend ─────────────────────────────────────────────────────────────
section_label(ax_s, 0.445, "Traffic Status Legend")

legend_items = [
    (TRAFFIC["low"],    "Low Traffic",           "Load ≤ 40%"),
    (TRAFFIC["medium"], "Moderate Congestion",   "Load 41–70%"),
    (TRAFFIC["high"],   "Heavy Congestion",      "Load > 70%"),
    (TRAFFIC["bridge"], "Critical Bridge Roads", "Structural bridge"),
]

for idx, (col, label, desc) in enumerate(legend_items):
    row_y = 0.385 - idx * 0.082
    # Colored indicator pill
    ax_s.add_patch(FancyBboxPatch(
        (0.04, row_y + 0.008), 0.08, 0.034,
        boxstyle="round,pad=0.005",
        facecolor=col, edgecolor="none", alpha=0.85,
        transform=ax_s.transAxes, zorder=2
    ))
    ax_s.text(0.155, row_y + 0.026, label,
              fontsize=8.5, color=TEXT_HI, fontweight="semibold",
              ha="left", va="center", transform=ax_s.transAxes)
    ax_s.text(0.155, row_y + 0.007, desc,
              fontsize=7, color=TEXT_LO,
              ha="left", va="bottom", transform=ax_s.transAxes)

# ── Node Legend ────────────────────────────────────────────────────────────────
section_label(ax_s, 0.09, "Node / Edge Symbols")

node_legend = [
    (ACCENT,   "●", "City Node / District Hub"),
    (TEXT_MED, "—", "Edge weight = road distance (km)"),
]
for idx, (col, sym, desc) in enumerate(node_legend):
    ry = 0.032 - idx * 0.040
    ax_s.text(0.06, ry + 0.055, sym,
              fontsize=12, color=col, ha="left", va="center",
              transform=ax_s.transAxes)
    ax_s.text(0.17, ry + 0.055, desc,
              fontsize=7.5, color=TEXT_MED, ha="left", va="center",
              transform=ax_s.transAxes)

# ── Footer ─────────────────────────────────────────────────────────────────────
fig.add_artist(plt.Line2D([0, 1], [0.04, 0.04],
               transform=fig.transFigure,
               color=BORDER, linewidth=0.8))
fig.text(0.012, 0.022, "Smart City Infrastructure Analyzer  ·  Graph Theory Engine  ·  Powered by NetworkX",
         ha="left", va="center", fontsize=7.5, color=TEXT_LO)
fig.text(0.988, 0.022, "© 2025  Urban Planning Systems",
         ha="right", va="center", fontsize=7.5, color=TEXT_LO)

plt.show()