"""
╔══════════════════════════════════════════════════════════════════════╗
║   SMART CITY INFRASTRUCTURE ANALYSER  ·  JIIT NOIDA  ·  CP LAB     ║
║   Premium GUI — Neural Grid Edition  v2.0                           ║
╚══════════════════════════════════════════════════════════════════════╝
"""

import tkinter as tk
from tkinter import messagebox
import subprocess, os, sys, time, math, random

# ═══════════════════════════════════════════════════════════════════════════════
#   DESIGN TOKENS  —  "Deep Space Command"
# ═══════════════════════════════════════════════════════════════════════════════
BG_VOID   = "#010810"   # absolute void
BG_DEEP   = "#030d1a"   # deepest bg
BG_DARK   = "#060f1c"   # main bg
BG_PANEL  = "#080e1a"   # sidebar / navbar bg
BG_CARD   = "#0a1628"   # card surfaces
BG_CARD2  = "#0d1e35"   # elevated card
BG_INPUT  = "#04090f"   # terminal bg

C_CYAN    = "#00e5ff"   # primary electric
C_CYAN2   = "#00b8d4"   # cyan mid
C_GREEN   = "#00e676"   # success neon
C_RED     = "#ff1744"   # danger hot
C_AMBER   = "#ffd740"   # warning
C_PURPLE  = "#e040fb"   # special violet
C_BLUE    = "#448aff"   # info blue
C_BRIDGE  = "#2979ff"   # bridge highlight
C_TEAL    = "#1de9b6"   # teal accent
C_PINK    = "#f50057"   # critical pink

T_BRIGHT  = "#e8f4ff"
T_MID     = "#4a6a8a"
T_DIM     = "#122030"
BORDER    = "#0f1e30"
BORDER_HI = "#1e3a5a"

# Fonts
F_HERO    = ("Consolas", 22, "bold")
F_TITLE   = ("Consolas", 11, "bold")
F_BADGE   = ("Consolas",  8, "bold")
F_MONO    = ("Consolas",  9)
F_MONO_S  = ("Consolas",  8)
F_BODY    = ("Segoe UI",  9)
F_BTN     = ("Consolas", 10, "bold")
F_STAT    = ("Consolas", 28, "bold")
F_STAT_M  = ("Consolas", 18, "bold")
F_STATLBL = ("Consolas",  7, "bold")

# ═══════════════════════════════════════════════════════════════════════════════
#   DATA  (unchanged)
# ═══════════════════════════════════════════════════════════════════════════════
NODES = [
    (0, "62 Police Chowki",  "Government",   40),
    (1, "Corenthum",         "Commercial",   90),
    (2, "Devasthali Tower",  "Industrial",   60),
    (3, "Shipra Sun City",   "Residential",  30),
    (4, "Fortis Hospital",   "Medical",      50),
    (5, "Jaypee University", "Educational",  70),
    (6, "Electronic City",   "Transport",    80),
    (7, "TimeZone",          "Recreational", 55),
    (8, "Humayun's Tomb",    "Heritage",     20),
    (9, "Saya",              "Residential",  15),
]

ROADS = [
    (0, 1, 4, 500, 65, "Vishvas Marg"),
    (0, 3, 6, 300, 30, "Sushil Marg"),
    (1, 2, 3, 400, 75, "Sector 62 Road"),
    (1, 4, 5, 350, 70, "Hathras Highway"),
    (2, 5, 2, 450, 55, "Lohia Road"),
    (3, 8, 7, 200, 20, "Tulsi Marg"),
    (4, 5, 4, 300, 60, "Indrapuram Road"),
    (4, 6, 8, 600, 85, "Airport Road"),
    (5, 7, 3, 250, 62, "Stadium Street"),
    (6, 7, 5, 500, 75, "NH 24"),
    (7, 9, 6, 150, 35, "Oshi Marg"),
    (8, 9, 4, 100, 17, "East Lane"),
    (2, 6, 9, 400, 70, "Industrial Bypass"),
    (0, 4, 7, 300, 45, "B Block Road"),
]

# Node type → color mapping
TYPE_COLORS = {
    "Government":   C_AMBER,
    "Commercial":   C_CYAN,
    "Industrial":   "#ff9100",
    "Residential":  C_GREEN,
    "Medical":      "#ff80ab",
    "Educational":  C_BLUE,
    "Transport":    C_PURPLE,
    "Recreational": C_TEAL,
    "Heritage":     "#ffcc02",
}

# ═══════════════════════════════════════════════════════════════════════════════
#   GRAPH LOGIC  (unchanged)
# ═══════════════════════════════════════════════════════════════════════════════
def find_bridges():
    n = len(NODES)
    adj = {i: [] for i in range(n)}
    for idx, (u, v, *_) in enumerate(ROADS):
        adj[u].append((v, idx)); adj[v].append((u, idx))
    visited = [False]*n; disc = [-1]*n; low = [-1]*n
    bridges = []; timer = [0]
    def dfs(u, eidx):
        visited[u] = True
        disc[u] = low[u] = timer[0]; timer[0] += 1
        for v, ei in adj[u]:
            if not visited[v]:
                dfs(v, ei); low[u] = min(low[u], low[v])
                if low[v] > disc[u]: bridges.append((u, v, ei))
            elif ei != eidx:
                low[u] = min(low[u], disc[v])
    for i in range(n):
        if not visited[i]: dfs(i, -1)
    return bridges

def find_articulation_points():
    n = len(NODES)
    adj = {i: [] for i in range(n)}
    for idx, (u, v, *_) in enumerate(ROADS):
        adj[u].append((v, idx)); adj[v].append((u, idx))
    visited = [False]*n; disc = [-1]*n; low = [-1]*n
    parent = [-1]*n; ap = [False]*n; timer = [0]
    def dfs(u):
        visited[u] = True
        disc[u] = low[u] = timer[0]; timer[0] += 1
        cc = 0
        for v, ei in adj[u]:
            if not visited[v]:
                cc += 1; parent[v] = u; dfs(v)
                low[u] = min(low[u], low[v])
                if parent[u] == -1 and cc > 1: ap[u] = True
                if parent[u] != -1 and low[v] >= disc[u]: ap[u] = True
            elif v != parent[u]:
                low[u] = min(low[u], disc[v])
    for i in range(n):
        if not visited[i]: dfs(i)
    return [i for i in range(n) if ap[i]]

BRIDGES  = find_bridges()
ART_PTS  = find_articulation_points()

# ═══════════════════════════════════════════════════════════════════════════════
#   HELPERS
# ═══════════════════════════════════════════════════════════════════════════════
def _load_color(load):
    return C_RED if load > 70 else (C_AMBER if load > 40 else C_GREEN)

def _is_bridge(u, v):
    return any((a==u and b==v) or (a==v and b==u) for a, b, _ in BRIDGES)

def _hex_to_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def _blend(c1, c2, t):
    r1,g1,b1 = _hex_to_rgb(c1); r2,g2,b2 = _hex_to_rgb(c2)
    return "#{:02x}{:02x}{:02x}".format(
        int(r1+(r2-r1)*t), int(g1+(g2-g1)*t), int(b1+(b2-b1)*t))


# ═══════════════════════════════════════════════════════════════════════════════
#   PARTICLE SYSTEM  (background)
# ═══════════════════════════════════════════════════════════════════════════════
class Particle:
    def __init__(self, w, h):
        self.reset(w, h)

    def reset(self, w, h):
        self.x   = random.uniform(0, w)
        self.y   = random.uniform(0, h)
        self.vx  = random.uniform(-0.3, 0.3)
        self.vy  = random.uniform(-0.2, -0.6)
        self.life= random.uniform(0, 1)
        self.max = random.uniform(0.5, 1.0)
        self.r   = random.uniform(0.5, 2.0)
        self.w   = w; self.h = h
        self.col = random.choice([C_CYAN, C_BLUE, C_TEAL, C_GREEN])

    def update(self):
        self.x  += self.vx
        self.y  += self.vy
        self.life += 0.004
        if self.life > self.max or self.y < 0 or self.x < 0 or self.x > self.w:
            self.reset(self.w, self.h)
            self.y = self.h + 5


# ═══════════════════════════════════════════════════════════════════════════════
#   ANIMATED LOGO ORB
# ═══════════════════════════════════════════════════════════════════════════════
class LogoOrb(tk.Canvas):
    def __init__(self, master, size=70, **kw):
        super().__init__(master, bg=BG_PANEL, highlightthickness=0,
                         width=size, height=size, **kw)
        self.sz = size; self.cx = self.cy = size//2
        self._a1=0; self._a2=0; self._a3=90; self._phase=0.0
        self._draw_static()
        self._animate()

    def _draw_static(self):
        cx = cy = self.cx
        # Concentric background rings
        for r, c in [(self.cx-2, "#020b16"), (self.cx-8, "#04111e"),
                     (self.cx-14, "#061522"), (self.cx-18, "#081d2c")]:
            self.create_oval(cx-r, cy-r, cx+r, cy+r, fill=c, outline="")
        # Core hexagon-ish shape (using rectangle + oval)
        self.create_oval(cx-10, cy-10, cx+10, cy+10,
                         fill="#0a2540", outline=C_CYAN, width=1)
        self.create_oval(cx-4, cy-4, cx+4, cy+4,
                         fill=C_CYAN, outline="")

    def _animate(self):
        self.delete("anim")
        cx = cy = self.cx
        R = self.cx - 4
        pulse = 2 * abs(math.sin(self._phase * 0.7))

        # Outermost pulsing ring
        pr = R + int(pulse)
        self.create_oval(cx-pr, cy-pr, cx+pr, cy+pr,
                         outline=C_CYAN2, width=1, tags="anim")

        # Outer rotating arc triple
        for offset, ext, col, w in [
            (self._a1,       120, C_CYAN,  2),
            (self._a1 + 180,  50, C_CYAN,  1),
            (self._a1 + 240,  20, C_CYAN2, 1),
        ]:
            self.create_arc(cx-(R-1), cy-(R-1), cx+(R-1), cy+(R-1),
                            start=offset, extent=ext,
                            style=tk.ARC, outline=col, width=w, tags="anim")

        # Middle ring (counter-rotate)
        R2 = R - 8
        for offset, ext, col in [
            (-self._a2,      80, C_GREEN),
            (-self._a2+160,  40, C_TEAL),
        ]:
            self.create_arc(cx-R2, cy-R2, cx+R2, cy+R2,
                            start=offset, extent=ext,
                            style=tk.ARC, outline=col, width=1, tags="anim")

        # Inner ring
        R3 = R - 16
        self.create_arc(cx-R3, cy-R3, cx+R3, cy+R3,
                        start=self._a3, extent=100,
                        style=tk.ARC, outline=C_PURPLE, width=1, tags="anim")

        # 6 orbital dots
        for i in range(6):
            angle = math.radians(self._a1 * 1.5 + i * 60)
            dx = int((R-3) * math.cos(angle))
            dy = int((R-3) * math.sin(angle))
            dot_r = 1 if i % 2 else 2
            self.create_oval(cx+dx-dot_r, cy+dy-dot_r,
                             cx+dx+dot_r, cy+dy+dot_r,
                             fill=C_CYAN, outline="", tags="anim")

        self._a1  = (self._a1  + 2.5) % 360
        self._a2  = (self._a2  + 3.5) % 360
        self._a3  = (self._a3  + 1.5) % 360
        self._phase += 0.08
        self.after(25, self._animate)


# ═══════════════════════════════════════════════════════════════════════════════
#   GLOWING STAT CARD
# ═══════════════════════════════════════════════════════════════════════════════
class StatCard(tk.Canvas):
    """Animated stat card with border glow effect."""
    def __init__(self, master, label, value, color, subtitle="", **kw):
        super().__init__(master, bg=BG_DARK, highlightthickness=0,
                         width=155, height=105, **kw)
        self._color = color
        self._phase = random.uniform(0, math.pi * 2)
        self._build(label, value, color, subtitle)
        self._pulse()

    def _build(self, label, value, color, subtitle):
        # Background card
        self.create_rectangle(4, 4, 151, 101,
                               fill=BG_CARD2, outline=BORDER_HI, width=1)
        # Top color bar
        self.create_rectangle(4, 4, 151, 7, fill=color, outline="")
        # Value
        self.create_text(78, 45, text=value, font=F_STAT,
                          fill=color, anchor="center", tags="val")
        # Label
        self.create_text(78, 75, text=label, font=F_STATLBL,
                          fill=T_MID, anchor="center", tags="lbl")
        if subtitle:
            self.create_text(78, 88, text=subtitle, font=("Consolas", 6),
                              fill=T_DIM, anchor="center")

    def _pulse(self):
        self._phase += 0.06
        alpha = 0.4 + 0.3 * abs(math.sin(self._phase))
        glow = _blend(BG_CARD2, self._color, alpha * 0.15)
        self.itemconfig("val", fill=_blend(self._color, "#ffffff",
                                           0.1 * abs(math.sin(self._phase))))
        self.after(50, self._pulse)


# ═══════════════════════════════════════════════════════════════════════════════
#   CITY MAP CANVAS  —  full premium rewrite
# ═══════════════════════════════════════════════════════════════════════════════
class CityMapCanvas(tk.Canvas):
    # Optimized node layout
    POS = [
        (170, 80),  (330, 55),  (485, 120), (95,  175),  (280, 195),
        (435, 245), (545, 75),  (480, 325), (80,  305),  (255, 375),
    ]
    W, H = 720, 440

    def __init__(self, master, **kw):
        super().__init__(master, bg=BG_VOID, highlightthickness=0,
                         width=self.W, height=self.H, **kw)
        self._phases    = [i * (2*math.pi/len(NODES)) for i in range(len(NODES))]
        self._scan_y    = 0
        self._scan_dir  = 1
        self._hover_node= None
        self._data_pkts = []   # animated data packets on edges
        self._init_packets()
        self._draw_grid()
        self._draw_static_roads()
        self._draw_node_bases()
        self._draw_legend()
        self._animate_nodes()
        self._animate_scan()
        self._animate_packets()
        self.bind("<Motion>",   self._on_motion)
        self.bind("<Leave>",    lambda e: self._clear_hover())

    def _init_packets(self):
        """Create animated data packets travelling along roads."""
        for eidx, (u, v, w, dist, load, name) in enumerate(ROADS):
            if random.random() > 0.3:
                self._data_pkts.append({
                    'u': u, 'v': v, 't': random.uniform(0, 1),
                    'speed': random.uniform(0.004, 0.010),
                    'dir': 1, 'col': _load_color(load), 'eidx': eidx
                })

    def _draw_grid(self):
        """Dot matrix background."""
        for x in range(0, self.W+1, 35):
            for y in range(0, self.H+1, 35):
                self.create_rectangle(x-1, y-1, x+1, y+1,
                                      fill="#0a1828", outline="", tags="grid")
        # Faint grid lines
        for x in range(0, self.W+1, 140):
            self.create_line(x, 0, x, self.H,
                             fill="#070e1a", width=1, tags="grid")
        for y in range(0, self.H+1, 140):
            self.create_line(0, y, self.W, y,
                             fill="#070e1a", width=1, tags="grid")

    def _draw_static_roads(self):
        """Roads with glow effects."""
        for u, v, w, dist, load, name in ROADS:
            x1,y1 = self.POS[u]; x2,y2 = self.POS[v]
            is_br = _is_bridge(u, v)
            col   = C_BRIDGE if is_br else _load_color(load)

            # Shadow layer
            shadow = "#010810" if not is_br else "#001030"
            self.create_line(x1,y1,x2,y2, fill=shadow, width=9,
                             tags="roads_bg")
            # Glow halo for bridges
            if is_br:
                self.create_line(x1,y1,x2,y2, fill="#001840",
                                 width=7, tags="roads_bg")
                self.create_line(x1,y1,x2,y2, fill="#002a7a",
                                 width=4, tags="roads_bg")
            else:
                self.create_line(x1,y1,x2,y2, fill=T_DIM,
                                 width=4, tags="roads_bg")
            # Main road line
            dash = () if is_br else (8,5)
            self.create_line(x1,y1,x2,y2, fill=col, width=2,
                             dash=dash, tags="roads")

            # Road weight label (midpoint)
            mx, my = (x1+x2)//2, (y1+y2)//2
            self.create_rectangle(mx-12, my-7, mx+12, my+7,
                                   fill=BG_DEEP, outline=T_DIM, width=1,
                                   tags="road_labels")
            self.create_text(mx, my, text=f"w:{w}", font=("Consolas", 6),
                              fill=T_MID, anchor="center", tags="road_labels")

    def _draw_node_bases(self):
        """Static node base circles (animated layer drawn separately)."""
        for i, (nx, ny) in enumerate(self.POS):
            is_ap = i in ART_PTS
            col   = C_RED if is_ap else TYPE_COLORS.get(NODES[i][2], C_CYAN)
            # Outer static ring
            self.create_oval(nx-20, ny-20, nx+20, ny+20,
                             fill=BG_VOID, outline=_blend(col, BG_VOID, 0.5),
                             width=1, tags="node_base")
            # ID badge
            self.create_oval(nx-6, ny-6, nx+6, ny+6,
                             fill=_blend(col, BG_VOID, 0.6),
                             outline=col, width=1, tags="node_base")
            self.create_text(nx, ny, text=str(i), font=("Consolas", 6, "bold"),
                              fill=col, anchor="center", tags="node_base")
            # Name label
            name_short = NODES[i][1].split()[0]
            self.create_text(nx, ny+28, text=name_short,
                              font=("Consolas", 7), fill=col,
                              anchor="center", tags="node_labels")

    def _draw_legend(self):
        """Bottom legend."""
        items = [
            ("● Low traffic",  C_GREEN),  ("● Med traffic",  C_AMBER),
            ("● High traffic", C_RED),    ("━ Bridge road",  C_BRIDGE),
            ("◎ Crit. node",   C_RED),    ("○ AP node",     C_PURPLE),
        ]
        lx, ly = 8, self.H - 18
        for lbl, col in items:
            w = self.create_text(lx, ly, text=lbl, font=("Consolas", 6),
                                  fill=col, anchor="w", tags="legend")
            bb = self.bbox(w)
            lx = bb[2] + 12

    def _animate_nodes(self):
        self.delete("nodes_anim")
        for i, (nx, ny) in enumerate(self.POS):
            is_ap = i in ART_PTS
            col   = C_RED if is_ap else TYPE_COLORS.get(NODES[i][2], C_CYAN)
            phase = self._phases[i]
            pr    = 13 + int(5 * abs(math.sin(phase)))
            pr2   = 17 + int(3 * abs(math.sin(phase * 0.7)))

            # Double pulse ring
            alpha_outer = abs(math.sin(phase)) * 0.7
            ring_col = _blend(col, BG_VOID, 1 - alpha_outer * 0.6)
            self.create_oval(nx-pr2, ny-pr2, nx+pr2, ny+pr2,
                             outline=ring_col, width=1, tags="nodes_anim")
            self.create_oval(nx-pr, ny-pr, nx+pr, ny+pr,
                             outline=col, width=2, tags="nodes_anim")

            # Hover highlight
            if self._hover_node == i:
                self.create_oval(nx-25, ny-25, nx+25, ny+25,
                                 outline=col, width=1, dash=(3,3),
                                 tags="nodes_anim")
                # Type badge
                self.create_rectangle(nx-35, ny-45, nx+35, ny-32,
                                      fill=BG_DEEP, outline=col, width=1,
                                      tags="nodes_anim")
                self.create_text(nx, ny-38, text=NODES[i][2],
                                  font=("Consolas", 7, "bold"),
                                  fill=col, anchor="center", tags="nodes_anim")

            # AP special effect: extra outer ring
            if is_ap:
                self.create_oval(nx-23, ny-23, nx+23, ny+23,
                                 outline=C_PURPLE, width=1,
                                 dash=(4,4), tags="nodes_anim")

            self._phases[i] += 0.07

        self.after(35, self._animate_nodes)

    def _animate_scan(self):
        """Horizontal scan line."""
        self.delete("scan")
        y = self._scan_y
        self.create_rectangle(0, y-1, self.W, y+3,
                               fill="#071830", outline="", tags="scan")
        self.create_rectangle(0, y, self.W, y+1,
                               fill="#0d2840", outline="", tags="scan")
        self._scan_y += 2 * self._scan_dir
        if self._scan_y >= self.H or self._scan_y <= 0:
            self._scan_dir *= -1
        self.after(18, self._animate_scan)

    def _animate_packets(self):
        """Animated data packets travelling along roads."""
        self.delete("packets")
        for pkt in self._data_pkts:
            u, v = pkt['u'], pkt['v']
            x1,y1 = self.POS[u]; x2,y2 = self.POS[v]
            t = pkt['t']
            px = x1 + (x2-x1)*t; py = y1 + (y2-y1)*t
            # Glow dot
            r = 3
            self.create_oval(px-r-2, py-r-2, px+r+2, py+r+2,
                             fill=_blend(pkt['col'], BG_VOID, 0.6),
                             outline="", tags="packets")
            self.create_oval(px-r, py-r, px+r, py+r,
                             fill=pkt['col'], outline="", tags="packets")
            # Update
            pkt['t'] += pkt['speed'] * pkt['dir']
            if pkt['t'] >= 1.0 or pkt['t'] <= 0.0:
                pkt['dir'] *= -1
        self.after(40, self._animate_packets)

    def _on_motion(self, e):
        closest = None; best = 9999
        for i, (nx, ny) in enumerate(self.POS):
            d = math.hypot(e.x - nx, e.y - ny)
            if d < best: best = d; closest = i
        self._hover_node = closest if best < 30 else None

    def _clear_hover(self):
        self._hover_node = None


# ═══════════════════════════════════════════════════════════════════════════════
#   CRITICAL ANALYSIS PANEL
# ═══════════════════════════════════════════════════════════════════════════════
class CriticalPanel(tk.Frame):
    def __init__(self, master, **kw):
        super().__init__(master, bg=BG_DARK, **kw)
        self._build()

    def _build(self):
        # ── Left: Bridges ────────────────────────────────────────────────────
        left = tk.Frame(self, bg=BG_CARD2,
                         highlightbackground=C_RED, highlightthickness=1)
        left.pack(side="left", fill="both", expand=True, padx=(0,6))

        # Header
        hdr = tk.Frame(left, bg="#150610")
        hdr.pack(fill="x")
        tk.Canvas(hdr, width=3, height=28, bg="#150610",
                  highlightthickness=0).pack(side="left")
        tk.Label(hdr, text="⚠ BRIDGE ROADS",
                 font=F_BADGE, bg="#150610", fg=C_RED,
                 pady=8).pack(side="left", padx=8)
        badge = tk.Label(hdr, text=f" {len(BRIDGES)} CRITICAL ",
                         font=F_BADGE, bg=C_RED, fg=BG_VOID)
        badge.pack(side="right", padx=10, pady=5)
        tk.Frame(left, bg=C_RED, height=1).pack(fill="x")

        if not BRIDGES:
            tk.Label(left, text="✓  Robust — no single points of failure",
                     font=F_BODY, bg=BG_CARD2, fg=C_GREEN, pady=12).pack()
        else:
            for u, v, eidx in BRIDGES:
                row = tk.Frame(left, bg=BG_CARD2)
                row.pack(fill="x", padx=10, pady=4)

                # Status indicator
                ind = tk.Canvas(row, width=12, height=12,
                                bg=BG_CARD2, highlightthickness=0)
                ind.create_oval(2,2,10,10, fill=C_RED, outline="")
                ind.pack(side="left", padx=(0,8))

                lf = tk.Frame(row, bg=BG_CARD2)
                lf.pack(side="left", fill="x", expand=True)
                tk.Label(lf, text=ROADS[eidx][5],
                         font=("Consolas", 9, "bold"),
                         bg=BG_CARD2, fg=T_BRIGHT, anchor="w").pack(anchor="w")
                tk.Label(lf,
                         text=f"{NODES[u][1].split()[0]} ↔ {NODES[v][1].split()[0]}",
                         font=F_MONO_S, bg=BG_CARD2, fg=T_MID, anchor="w").pack(anchor="w")

                risk = tk.Label(row, text="CRITICAL",
                                font=("Consolas", 6, "bold"),
                                bg="#2a0510", fg=C_RED, padx=6, pady=2)
                risk.pack(side="right", padx=4)

        # ── Right: Articulation Points ────────────────────────────────────────
        right = tk.Frame(self, bg=BG_CARD2,
                          highlightbackground=C_PURPLE, highlightthickness=1)
        right.pack(side="left", fill="both", expand=True)

        hdr2 = tk.Frame(right, bg="#120820")
        hdr2.pack(fill="x")
        tk.Canvas(hdr2, width=3, height=28, bg="#120820",
                  highlightthickness=0).pack(side="left")
        tk.Label(hdr2, text="◈ CRITICAL NODES",
                 font=F_BADGE, bg="#120820", fg=C_PURPLE,
                 pady=8).pack(side="left", padx=8)
        badge2 = tk.Label(hdr2, text=f" {len(ART_PTS)} FOUND ",
                          font=F_BADGE, bg=C_PURPLE, fg=BG_VOID)
        badge2.pack(side="right", padx=10, pady=5)
        tk.Frame(right, bg=C_PURPLE, height=1).pack(fill="x")

        if not ART_PTS:
            tk.Label(right, text="✓  No critical intersections found",
                     font=F_BODY, bg=BG_CARD2, fg=C_GREEN, pady=12).pack()
        else:
            for idx in ART_PTS:
                row = tk.Frame(right, bg=BG_CARD2)
                row.pack(fill="x", padx=10, pady=4)

                ind = tk.Canvas(row, width=12, height=12,
                                bg=BG_CARD2, highlightthickness=0)
                ind.create_oval(2,2,10,10, fill=C_PURPLE, outline="")
                ind.pack(side="left", padx=(0,8))

                lf = tk.Frame(row, bg=BG_CARD2)
                lf.pack(side="left", fill="x", expand=True)
                tk.Label(lf, text=NODES[idx][1],
                         font=("Consolas", 9, "bold"),
                         bg=BG_CARD2, fg=T_BRIGHT, anchor="w").pack(anchor="w")
                tk.Label(lf, text=f"{NODES[idx][2].upper()}  ·  Node #{idx}",
                         font=F_MONO_S, bg=BG_CARD2, fg=T_MID, anchor="w").pack(anchor="w")

                tc = tk.Label(row, text=f"  load:{NODES[idx][3]}%  ",
                              font=("Consolas", 6, "bold"),
                              bg="#1a0828", fg=C_PURPLE, padx=4, pady=2)
                tc.pack(side="right", padx=4)


# ═══════════════════════════════════════════════════════════════════════════════
#   ACTION CARD  (premium hover version)
# ═══════════════════════════════════════════════════════════════════════════════
class ActionCard(tk.Frame):
    def __init__(self, master, icon, label, sublabel, color, command, **kw):
        super().__init__(master, bg=BG_CARD,
                         highlightbackground=BORDER, highlightthickness=1, **kw)
        self._color = color; self._cmd = command
        self._normal_bg = BG_CARD; self._hover_bg = BG_CARD2
        self._build(icon, label, sublabel, color)
        self._bind_all(self)

    def _build(self, icon, label, sublabel, color):
        # Left accent bar
        bar = tk.Canvas(self, width=4, bg=BG_CARD, highlightthickness=0)
        bar.pack(side="left", fill="y")
        bar.bind("<Configure>", lambda e, b=bar, c=color:
                 (b.delete("all"),
                  b.create_rectangle(0, 0, 4, e.height, fill=c, outline="")))

        # Icon area (canvas with rounded bg)
        ic = tk.Canvas(self, width=50, height=50, bg=BG_CARD,
                       highlightthickness=0)
        ic.pack(side="left", padx=(14,12), pady=12)
        ic.create_rectangle(2,2,48,48, fill=BG_VOID, outline=color, width=1)
        # Corner accent marks
        for (x1,y1,x2,y2) in [(2,2,10,2),(2,2,2,10),(40,2,48,2),(48,2,48,10),
                                (2,40,2,48),(2,48,10,48),(40,48,48,48),(48,40,48,48)]:
            ic.create_line(x1,y1,x2,y2, fill=color, width=2)
        ic.create_text(25, 25, text=icon,
                       font=("Segoe UI Emoji", 16), fill=color, anchor="center")

        # Text block
        txt = tk.Frame(self, bg=BG_CARD)
        txt.pack(side="left", fill="both", expand=True, pady=12)
        tk.Label(txt, text=label, font=F_BTN, bg=BG_CARD,
                 fg=T_BRIGHT, anchor="w").pack(anchor="w")
        tk.Label(txt, text=sublabel, font=F_BODY, bg=BG_CARD,
                 fg=T_MID, anchor="w").pack(anchor="w")

        # Right: status badge + chevron
        rb = tk.Frame(self, bg=BG_CARD)
        rb.pack(side="right", padx=14)
        status = tk.Label(rb, text=" READY ",
                          font=("Consolas", 6, "bold"),
                          bg=_blend(color, BG_VOID, 0.8), fg=color,
                          padx=6, pady=2)
        status.pack(pady=(0,6))
        tk.Label(rb, text="›", font=("Consolas", 18, "bold"),
                 bg=BG_CARD, fg=T_DIM).pack()

    def _bind_all(self, w):
        w.bind("<Enter>",    self._on_enter)
        w.bind("<Leave>",    self._on_leave)
        w.bind("<Button-1>", lambda e: self._cmd())
        for c in w.winfo_children(): self._bind_all(c)

    def _set_bg(self, col):
        def _s(w):
            try: w.config(bg=col)
            except: pass
            for c in w.winfo_children(): _s(c)
        _s(self)

    def _on_enter(self, _=None):
        self.config(highlightbackground=self._color, highlightthickness=2)
        self._set_bg(BG_CARD2)

    def _on_leave(self, _=None):
        self.config(highlightbackground=BORDER, highlightthickness=1)
        self._set_bg(BG_CARD)


# ═══════════════════════════════════════════════════════════════════════════════
#   NODE INFO SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════
class NodeInfoPanel(tk.Frame):
    """Sidebar showing all node details in a table."""
    def __init__(self, master, **kw):
        super().__init__(master, bg=BG_CARD, **kw)
        self._build()

    def _build(self):
        # Header
        hdr = tk.Frame(self, bg=BG_PANEL)
        hdr.pack(fill="x")
        tk.Label(hdr, text="NODE REGISTRY",
                 font=F_BADGE, bg=BG_PANEL, fg=C_CYAN,
                 pady=8, padx=12).pack(side="left")
        tk.Frame(self, bg=C_CYAN, height=1).pack(fill="x")

        # Scrollable node list
        for i, (_, name, ntype, load) in enumerate(NODES):
            is_ap  = i in ART_PTS
            col    = C_RED if is_ap else TYPE_COLORS.get(ntype, C_CYAN)
            row_bg = BG_CARD2 if i % 2 == 0 else BG_CARD

            row = tk.Frame(self, bg=row_bg)
            row.pack(fill="x")

            # Node ID badge
            id_badge = tk.Canvas(row, width=24, height=24,
                                 bg=row_bg, highlightthickness=0)
            id_badge.create_oval(2,2,22,22, fill=_blend(col, BG_VOID, 0.7),
                                 outline=col, width=1)
            id_badge.create_text(12,12, text=str(i),
                                 font=("Consolas", 7, "bold"), fill=col)
            id_badge.pack(side="left", padx=(8,6), pady=5)

            # Name + type
            info = tk.Frame(row, bg=row_bg)
            info.pack(side="left", fill="x", expand=True)
            tk.Label(info, text=name, font=("Consolas", 8, "bold"),
                     bg=row_bg, fg=T_BRIGHT, anchor="w").pack(anchor="w")
            tk.Label(info, text=ntype, font=("Consolas", 7),
                     bg=row_bg, fg=col, anchor="w").pack(anchor="w")

            # Load bar
            bar_frame = tk.Frame(row, bg=row_bg)
            bar_frame.pack(side="right", padx=8)
            tk.Label(bar_frame, text=f"{load}%",
                     font=("Consolas", 7), bg=row_bg,
                     fg=_load_color(load)).pack()
            # Mini load bar
            bar_cv = tk.Canvas(bar_frame, width=40, height=4,
                               bg=BG_VOID, highlightthickness=0)
            bar_cv.pack()
            bw = int(40 * load / 100)
            bar_cv.create_rectangle(0,0,bw,4, fill=_load_color(load), outline="")

            # AP flag
            if is_ap:
                tk.Label(bar_frame, text="AP",
                         font=("Consolas", 6, "bold"),
                         bg=_blend(C_RED, BG_VOID, 0.8), fg=C_RED,
                         padx=3).pack()


# ═══════════════════════════════════════════════════════════════════════════════
#   LOG PANEL
# ═══════════════════════════════════════════════════════════════════════════════
class LogPanel(tk.Frame):
    def __init__(self, master, **kw):
        super().__init__(master, bg=BG_CARD,
                         highlightbackground=BORDER, highlightthickness=1, **kw)
        hdr = tk.Frame(self, bg=BG_PANEL)
        hdr.pack(fill="x")

        # Status dots
        dots = tk.Canvas(hdr, width=50, height=14,
                         bg=BG_PANEL, highlightthickness=0)
        dots.create_oval(6, 3, 14, 11,   fill=C_RED,   outline="")
        dots.create_oval(20, 3, 28, 11,  fill=C_AMBER, outline="")
        dots.create_oval(34, 3, 42, 11,  fill=C_GREEN, outline="")
        dots.pack(side="left", padx=(8,0), pady=8)

        tk.Label(hdr, text="SYSTEM LOG · JIIT CP LAB 2024",
                 font=F_BADGE, bg=BG_PANEL, fg=C_GREEN).pack(side="left", padx=8)

        clr = tk.Label(hdr, text="[ CLEAR ]", font=F_BADGE,
                        bg=BG_PANEL, fg=T_MID, cursor="hand2")
        clr.pack(side="right", padx=12)
        clr.bind("<Button-1>", lambda e: self.clear())
        clr.bind("<Enter>", lambda e: clr.config(fg=C_CYAN))
        clr.bind("<Leave>", lambda e: clr.config(fg=T_MID))

        tk.Frame(self, bg=BORDER_HI, height=1).pack(fill="x")

        self._txt = tk.Text(self, font=("Consolas", 9), bg=BG_INPUT,
                            fg=C_GREEN, relief="flat", state="disabled",
                            height=6, bd=0, selectbackground="#1a3a55",
                            insertbackground=C_GREEN)
        self._txt.pack(fill="both", padx=0, pady=0)
        self._txt.config(padx=12, pady=8)

    def log(self, msg, color=None):
        self._txt.config(state="normal")
        ts_tag = f"ts{time.time_ns()}"
        msg_tag = f"m{time.time_ns()}"
        self._txt.tag_config(ts_tag, foreground=T_MID)
        self._txt.tag_config(msg_tag, foreground=color or C_GREEN)
        self._txt.insert("end", f"[{time.strftime('%H:%M:%S')}] ", ts_tag)
        self._txt.insert("end", f"› {msg}\n", msg_tag)
        self._txt.see("end")
        self._txt.config(state="disabled")

    def clear(self):
        self._txt.config(state="normal")
        self._txt.delete("1.0","end")
        self._txt.config(state="disabled")


# ═══════════════════════════════════════════════════════════════════════════════
#   ROAD TABLE PANEL
# ═══════════════════════════════════════════════════════════════════════════════
class RoadTablePanel(tk.Frame):
    def __init__(self, master, **kw):
        super().__init__(master, bg=BG_CARD, **kw)
        self._build()

    def _build(self):
        hdr = tk.Frame(self, bg=BG_PANEL)
        hdr.pack(fill="x")
        tk.Label(hdr, text="ROAD NETWORK  —  ALL EDGES",
                 font=F_BADGE, bg=BG_PANEL, fg=C_CYAN,
                 pady=8, padx=12).pack(side="left")
        tk.Label(hdr, text=f" {len(ROADS)} ROADS ",
                 font=F_BADGE, bg=C_CYAN2, fg=BG_VOID).pack(side="right", padx=10, pady=5)
        tk.Frame(self, bg=C_CYAN, height=1).pack(fill="x")

        # Column headers
        cols_hdr = tk.Frame(self, bg=BG_PANEL)
        cols_hdr.pack(fill="x")
        for txt, w in [("ROAD NAME",165),("FROM",90),("TO",90),
                        ("WEIGHT",55),("DIST",50),("LOAD%",50),("TYPE",65)]:
            tk.Label(cols_hdr, text=txt, font=F_MONO_S,
                     bg=BG_PANEL, fg=T_MID,
                     width=w//6, anchor="w", padx=4, pady=4).pack(side="left")
        tk.Frame(self, bg=BORDER, height=1).pack(fill="x")

        for i, (u, v, w, dist, load, name) in enumerate(ROADS):
            is_br  = _is_bridge(u, v)
            row_bg = BG_CARD2 if i%2==0 else BG_CARD
            row    = tk.Frame(self, bg=row_bg)
            row.pack(fill="x")

            # Bridge indicator
            br_ind = tk.Canvas(row, width=6, height=28,
                               bg=row_bg, highlightthickness=0)
            if is_br:
                br_ind.create_rectangle(0,0,6,28, fill=C_BRIDGE, outline="")
            br_ind.pack(side="left")

            load_col = _load_color(load)
            for val, ww in [
                (name,               165), (NODES[u][1].split()[0], 90),
                (NODES[v][1].split()[0], 90), (str(w), 55), (str(dist), 50)
            ]:
                tk.Label(row, text=val, font=F_MONO_S, bg=row_bg,
                         fg=T_BRIGHT, width=ww//6, anchor="w",
                         padx=4, pady=3).pack(side="left")

            # Load with color
            tk.Label(row, text=f"{load}%", font=("Consolas", 8, "bold"),
                     bg=row_bg, fg=load_col, width=5,
                     anchor="w", padx=4).pack(side="left")

            # Type badge
            type_text = "BRIDGE" if is_br else ("HIGH" if load>70 else ("MED" if load>40 else "LOW"))
            type_col  = C_BRIDGE if is_br else load_col
            tk.Label(row, text=f" {type_text} ",
                     font=("Consolas", 6, "bold"),
                     bg=_blend(type_col, BG_VOID, 0.85), fg=type_col,
                     padx=4).pack(side="left", padx=6, pady=3)


# ═══════════════════════════════════════════════════════════════════════════════
#   SECTION HEADER
# ═══════════════════════════════════════════════════════════════════════════════
def _section_label(parent, text, color=C_CYAN):
    row = tk.Frame(parent, bg=BG_DARK)
    row.pack(fill="x", padx=16, pady=(18, 5))
    # Accent left bar
    tk.Frame(row, bg=color, width=3, height=16).pack(side="left", padx=(0,8))
    tk.Label(row, text=text, font=F_BADGE,
             bg=BG_DARK, fg=color).pack(side="left")
    tk.Frame(row, bg=T_DIM, height=1).pack(
        side="left", fill="x", expand=True, padx=(10,0), pady=7)


# ═══════════════════════════════════════════════════════════════════════════════
#   MAIN APPLICATION
# ═══════════════════════════════════════════════════════════════════════════════
class SmartCityApp:
    def __init__(self, root):
        self.root = root
        root.title("Smart City Infrastructure Analyser  ·  JIIT Noida")
        root.geometry("1020x960")
        root.resizable(True, True)
        root.configure(bg=BG_DARK)
        root.protocol("WM_DELETE_WINDOW", root.destroy)
        self._build()

    def _build(self):
        self._build_header()
        self._build_main_area()
        self._build_footer()

    # ── HEADER ────────────────────────────────────────────────────────────────
    def _build_header(self):
        bar = tk.Frame(self.root, bg=BG_PANEL, height=72)
        bar.pack(fill="x"); bar.pack_propagate(False)

        # Left: Orb + Title
        left = tk.Frame(bar, bg=BG_PANEL)
        left.pack(side="left", fill="y")
        LogoOrb(left, size=68).pack(side="left", padx=(10,12), pady=2)

        title_blk = tk.Frame(left, bg=BG_PANEL)
        title_blk.pack(side="left", pady=10)
        tk.Label(title_blk, text="SMART CITY  INFRASTRUCTURE  ANALYSER",
                 font=("Consolas", 13, "bold"), bg=BG_PANEL, fg=T_BRIGHT).pack(anchor="w")
        sub_row = tk.Frame(title_blk, bg=BG_PANEL)
        sub_row.pack(anchor="w")
        for txt, col in [("JIIT SECTOR 62", C_CYAN), ("·", T_DIM),
                          ("NOIDA", C_CYAN), ("·", T_DIM), ("CP LAB", C_CYAN),
                          ("·", T_DIM), ("TARJAN'S ALGORITHM ENGINE", T_MID)]:
            tk.Label(sub_row, text=txt, font=F_BADGE,
                     bg=BG_PANEL, fg=col, padx=2).pack(side="left")

        # Right: system stats
        right = tk.Frame(bar, bg=BG_PANEL)
        right.pack(side="right", padx=20)

        self._clock_lbl = tk.Label(right, text="", font=("Consolas", 12, "bold"),
                                    bg=BG_PANEL, fg=T_BRIGHT)
        self._clock_lbl.pack(anchor="e")
        self._tick_clock()

        status_row = tk.Frame(right, bg=BG_PANEL)
        status_row.pack(anchor="e")
        for lbl, col in [("◉ ONLINE", C_GREEN), ("  |  ", T_DIM),
                          (f"N:{len(NODES)}", C_CYAN), ("E:", T_DIM),
                          (f"{len(ROADS)}", C_CYAN), ("  |  ", T_DIM),
                          (f"BRIDGES:{len(BRIDGES)}", C_RED), ("AP:", T_DIM),
                          (f"{len(ART_PTS)}", C_PURPLE)]:
            tk.Label(status_row, text=lbl, font=F_BADGE,
                     bg=BG_PANEL, fg=col).pack(side="left")

        # Cyan separator line
        tk.Frame(self.root, bg=C_CYAN, height=2).pack(fill="x")

    def _tick_clock(self):
        self._clock_lbl.config(text=time.strftime("%H:%M:%S"))
        self.root.after(1000, self._tick_clock)

    # ── MAIN AREA  (left sidebar + right scrollable content) ─────────────────
    def _build_main_area(self):
        container = tk.Frame(self.root, bg=BG_DARK)
        container.pack(fill="both", expand=True)

        # ── Left sidebar (node registry) ─────────────────────────────────────
        sidebar = tk.Frame(container, bg=BG_PANEL, width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        tk.Frame(sidebar, bg=BORDER_HI, width=1).pack(side="right", fill="y")

        NodeInfoPanel(sidebar).pack(fill="both", expand=True)

        # ── Right: scrollable content ─────────────────────────────────────────
        right = tk.Frame(container, bg=BG_DARK)
        right.pack(side="left", fill="both", expand=True)

        cv = tk.Canvas(right, bg=BG_DARK, highlightthickness=0)
        sb = tk.Scrollbar(right, orient="vertical", command=cv.yview,
                          bg=BG_PANEL, troughcolor=BG_DARK)
        cv.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        cv.pack(side="left", fill="both", expand=True)

        body = tk.Frame(cv, bg=BG_DARK)
        win  = cv.create_window((0,0), window=body, anchor="nw")
        cv.bind("<Configure>", lambda e: cv.itemconfig(win, width=e.width))
        body.bind("<Configure>",
                  lambda e: cv.configure(scrollregion=cv.bbox("all")))
        cv.bind_all("<MouseWheel>",
                    lambda e: cv.yview_scroll(int(-1*(e.delta/120)), "units"))

        self._build_content(body)

    def _build_content(self, body):
        # ── Stat Cards ────────────────────────────────────────────────────────
        _section_label(body, "◆  NETWORK OVERVIEW")
        stat_row = tk.Frame(body, bg=BG_DARK)
        stat_row.pack(fill="x", padx=16, pady=(0,4))
        for lbl, val, col, sub in [
            ("INTERSECTIONS",  "10",              C_CYAN,   "TOTAL NODES"),
            ("ACTIVE ROADS",   "14",              C_GREEN,  "TOTAL EDGES"),
            ("BRIDGE ROADS",   str(len(BRIDGES)), C_RED,    "CRITICAL LINKS"),
            ("CRIT. NODES",    str(len(ART_PTS)), C_PURPLE, "ARTICU. POINTS"),
            ("AVG LOAD",       f"{sum(n[3] for n in NODES)//len(NODES)}%",
                               C_AMBER, "TRAFFIC LOAD"),
        ]:
            StatCard(stat_row, lbl, val, col, sub).pack(
                side="left", expand=True, fill="x", padx=3)

        # ── City Map ──────────────────────────────────────────────────────────
        _section_label(body, "◆  LIVE CITY NETWORK  —  hover nodes for details",
                       C_CYAN)
        mf = tk.Frame(body, bg=BG_PANEL,
                       highlightbackground=BORDER_HI, highlightthickness=1)
        mf.pack(fill="x", padx=16, pady=(0,4))
        # Map sub-header
        map_hdr = tk.Frame(mf, bg=BG_PANEL)
        map_hdr.pack(fill="x")
        for txt, col in [("◉", C_GREEN), (" LIVE", T_BRIGHT), ("  ·  ", T_DIM),
                          ("●", C_BRIDGE), (" BRIDGES", T_BRIGHT), ("  ·  ", T_DIM),
                          ("◎", C_RED), (" CRITICAL NODES", T_BRIGHT), ("  ·  ", T_DIM),
                          ("→", C_AMBER), (" DATA PACKETS", T_BRIGHT)]:
            tk.Label(map_hdr, text=txt, font=F_BADGE,
                     bg=BG_PANEL, fg=col, padx=2, pady=6).pack(side="left")
        tk.Frame(mf, bg=BORDER, height=1).pack(fill="x")
        CityMapCanvas(mf).pack(padx=4, pady=4)

        # ── Critical Analysis ─────────────────────────────────────────────────
        _section_label(body,
            "◆  TARJAN'S ALGORITHM  —  BRIDGES & ARTICULATION POINTS", C_RED)
        CriticalPanel(body).pack(fill="x", padx=16, pady=(0,4))

        # ── Road Table ────────────────────────────────────────────────────────
        _section_label(body, "◆  ROAD NETWORK DATABASE", C_BLUE)
        RoadTablePanel(body).pack(fill="x", padx=16, pady=(0,4))

        # ── Actions ───────────────────────────────────────────────────────────
        _section_label(body, "◆  CONTROL PANEL", C_TEAL)
        for icon, lbl, sub, col, cmd in [
            ("⚙", "Run Backend Engine",
             "Launches C++ terminal process — full 13-option menu",
             C_GREEN, self._run_cpp),
            ("◎", "Visualize Graph",
             "Opens matplotlib network diagram with full annotations",
             C_BLUE,  self._visualize),
            ("↺", "Export & Visualize",
             "Run backend → option [12] to export → then visualize",
             C_AMBER, self._export_info),
        ]:
            ActionCard(body, icon, lbl, sub, col, cmd).pack(
                fill="x", padx=16, pady=4)

        # ── Log ───────────────────────────────────────────────────────────────
        _section_label(body, "◆  SYSTEM LOG", C_GREEN)
        self.log = LogPanel(body)
        self.log.pack(fill="x", padx=16, pady=(0,20))
        self.log.log(
            f"Tarjan's algorithm: {len(BRIDGES)} bridge(s), "
            f"{len(ART_PTS)} articulation point(s) detected.")
        self.log.log(f"City graph loaded — {len(NODES)} nodes, {len(ROADS)} roads.")
        self.log.log("GUI v2.0 initialised — Neural Grid Edition.", C_CYAN)

    # ── FOOTER ────────────────────────────────────────────────────────────────
    def _build_footer(self):
        tk.Frame(self.root, bg=C_CYAN, height=1).pack(fill="x", side="bottom")
        footer = tk.Frame(self.root, bg=BG_PANEL, height=32)
        footer.pack(fill="x", side="bottom"); footer.pack_propagate(False)

        # Left: algorithm tags
        left = tk.Frame(footer, bg=BG_PANEL)
        left.pack(side="left", padx=12)
        for tag, col in [("DFS", C_CYAN), ("TARJAN", C_GREEN),
                          ("BRIDGES", C_RED), ("ART.POINTS", C_PURPLE)]:
            tk.Label(left, text=f" {tag} ", font=("Consolas", 6, "bold"),
                     bg=_blend(col, BG_VOID, 0.85), fg=col,
                     padx=4, pady=2).pack(side="left", padx=2, pady=7)

        # Center: credit
        tk.Label(footer,
                 text="Built with ❤  for Amitesh Sir  ·  JIIT CP Lab 2026 Sem 4 · by Priyanshu, Jahnavi,Shambhavi,Anika ",
                 font=F_BADGE, bg=BG_PANEL, fg=T_MID).pack(expand=True)

        # Right: uptime
        self._uptime_lbl = tk.Label(footer, text="UPTIME: 00:00:00",
                                     font=F_BADGE, bg=BG_PANEL, fg=T_MID)
        self._uptime_lbl.pack(side="right", padx=12)
        self._start_time = time.time()
        self._tick_uptime()

    def _tick_uptime(self):
        elapsed = int(time.time() - self._start_time)
        h = elapsed // 3600; m = (elapsed % 3600) // 60; s = elapsed % 60
        self._uptime_lbl.config(text=f"UPTIME: {h:02d}:{m:02d}:{s:02d}")
        self.root.after(1000, self._tick_uptime)

    # ── BACKEND ACTIONS (unchanged) ──────────────────────────────────────────
    def _run_cpp(self):
        exe = "smart.exe"
        if not os.path.exists(exe):
            exe = os.path.join(os.path.dirname(os.path.abspath(__file__)), "smart.exe")
        if not os.path.exists(exe):
            messagebox.showerror("Not Found",
                "smart.exe not found.\nCompile:\n  g++ -o smart main.cpp smartcity.cpp",
                parent=self.root)
            self.log.log("ERROR: smart.exe not found.", C_RED); return
        self.log.log("Launching smart.exe…", C_GREEN)
        try:
            subprocess.Popen([exe], creationflags=subprocess.CREATE_NEW_CONSOLE)
        except Exception as ex:
            self.log.log(f"Error: {ex}", C_RED)

    def _visualize(self):
        script = "visualize.py"
        if not os.path.exists(script):
            script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "visualize.py")
        if not os.path.exists("graph.txt"):
            messagebox.showwarning("Missing",
                "Run backend → option [13] first.", parent=self.root)
            self.log.log("WARNING: graph.txt missing.", C_AMBER); return
        self.log.log("Opening visualizer…", C_BLUE)
        try:
            subprocess.Popen([sys.executable, script])
        except Exception as ex:
            self.log.log(f"Error: {ex}", C_RED)

    def _export_info(self):
        self.log.log("Run backend → type 13 → press Enter to export graph.txt.", C_AMBER)
        messagebox.showinfo("Export Steps",
            "1. Click 'Run Backend Engine'\n"
            "2. Type: 13  then Enter\n"
            "3. graph.txt is saved\n"
            "4. Click 'Visualize Graph'",
            parent=self.root)


# ═══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    root = tk.Tk()
    SmartCityApp(root)
    root.mainloop()