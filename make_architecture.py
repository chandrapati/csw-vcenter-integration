#!/usr/bin/env python3
"""Render the CSW <-> VMware vCenter integration architecture diagram.

Produces ``csw-vcenter-architecture.png`` in the same visual language as the
other connector guides (F5, Infoblox, NetScaler): Cisco navy/blue palette,
rounded panels, labelled data-flow arrows. Text is drawn as real vector text
so every label stays crisp and accurate.

Run:  python3 make_architecture.py
Requires: matplotlib
"""
from matplotlib import pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle, Polygon, Rectangle

# ---- Cisco / VMware palette -------------------------------------------------
NAVY = "#00205B"
BLUE = "#007BC7"
CYAN = "#00BCEB"
VMGREEN = "#5A9E2F"      # VMware-esque green accent for the vCenter side
VMGREEN_D = "#3C6B1F"
INK = "#1A1A2E"
GREY = "#555555"
LIGHT = "#F5F8FC"
GREENBG = "#F1F7EC"
BLUEBG = "#EAF4FB"
RED = "#B52C2C"

fig, ax = plt.subplots(figsize=(12.8, 8.0), dpi=100)
ax.set_xlim(0, 128)
ax.set_ylim(0, 80)
ax.axis("off")


def panel(x, y, w, h, edge, fc="white", lw=2.2, rounding=1.4, z=1):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={rounding}",
        linewidth=lw, edgecolor=edge, facecolor=fc, zorder=z))


def box(x, y, w, h, edge, fc="white", lw=1.4, rounding=0.9, z=2):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0,rounding_size={rounding}",
        linewidth=lw, edgecolor=edge, facecolor=fc, zorder=z))


def text(x, y, s, size=11, color=INK, weight="normal", ha="center", va="center", z=5):
    ax.text(x, y, s, fontsize=size, color=color, fontweight=weight,
            ha=ha, va=va, zorder=z,
            fontfamily=["Helvetica Neue", "Arial", "DejaVu Sans"])


# ---- Title + Cisco wordmark -------------------------------------------------
text(58, 76, "Cisco Secure Workload  \u2013  VMware vCenter Integration",
     size=21, color=NAVY, weight="bold")

# stylized Cisco "bars" logo (top-right)
lx = 112.0
heights = [1.6, 2.6, 3.6, 2.6, 1.6, 2.6, 3.6, 4.6, 3.6, 2.6, 1.6]
for i, hh in enumerate(heights):
    ax.add_patch(Rectangle((lx + i * 0.75, 75.5 - hh / 2), 0.32, hh,
                 facecolor=NAVY, edgecolor="none", zorder=5))
text(lx + len(heights) * 0.375, 71.4, "CISCO", size=10, color=NAVY, weight="bold")

# =============================================================================
# LEFT PANEL  --  VMware vCenter
# =============================================================================
panel(4, 20, 34, 46, VMGREEN)
text(21, 62.5, "VMware vCenter", size=15, color=VMGREEN_D, weight="bold")
text(21, 59.4, "(vSphere / ESXi estate)", size=10, color=GREY)

# inner: Virtual machines & hosts
box(7, 50, 28, 7.3, VMGREEN, GREENBG)
# small VM grid icon
for r in range(2):
    for c in range(2):
        ax.add_patch(Rectangle((9.1 + c * 1.7, 52.0 + r * 1.7), 1.3, 1.3,
                     facecolor=VMGREEN, edgecolor="white", lw=0.6, zorder=4))
text(24.5, 53.6, "Virtual machines & hosts\n(VM inventory)", size=10, color=INK)

# inner: tags & categories
box(7, 41.5, 28, 7.3, VMGREEN, GREENBG)
tag = Polygon([(9.0, 45.1), (12.4, 45.1), (13.6, 43.8),
               (12.4, 42.5), (9.0, 42.5)], closed=True,
              facecolor=VMGREEN, edgecolor="white", lw=0.6, zorder=4)
ax.add_patch(tag)
ax.add_patch(Circle((10.0, 43.8), 0.35, facecolor="white", zorder=5))
text(24.5, 45.1, "Tags & categories", size=10, color=INK)
text(24.5, 43.0, "orchestrator_<Category>=<Tag>", size=8.3, color=GREY)

# inner: identity attributes
box(7, 33, 28, 7.3, VMGREEN, GREENBG)
ax.add_patch(FancyBboxPatch((9.0, 34.3), 3.4, 2.6,
             boxstyle="round,pad=0,rounding_size=0.4",
             facecolor=VMGREEN, edgecolor="white", lw=0.6, zorder=4))
text(24.5, 36.5, "Hostname / IP / BIOS UUID", size=9.6, color=INK)
text(24.5, 34.4, "(imported via VMware Tools)", size=8.3, color=GREY)

# bottom pill: clusters / esxi
box(9, 23, 24, 5, VMGREEN_D, "#EDF3E7")
text(21, 25.5, "ESXi hosts / clusters / datacenters", size=9.3, color=VMGREEN_D, weight="bold")

# connector line from panel to pill
ax.plot([21, 21], [33, 28], color=VMGREEN_D, lw=1.6, zorder=1)

# =============================================================================
# MIDDLE  --  External Orchestrator flow
# =============================================================================
text(64, 63.5, "External Orchestrator", size=14, color=NAVY, weight="bold")
text(64, 60.6, "(type: vcenter)", size=12, color=NAVY, weight="bold")

text(64, 52.5, "vSphere API over HTTPS (TCP/443)", size=10.5, color=NAVY, weight="bold")
text(64, 49.4, "Import VM inventory, tags & categories", size=9.7, color=GREY)
text(64, 47.4, "\u2192 orchestrator labels (read-only)", size=9.7, color=GREY)

# single (import-only) arrow  vCenter -> CSW
ax.add_patch(FancyArrowPatch((41, 44.5), (86.5, 44.5),
             arrowstyle="-|>", mutation_scale=26,
             linewidth=4, color=BLUE, zorder=3))

# "no enforcement back" indicator
text(64, 40.8, "No policy enforcement pushed to vCenter", size=9.2, color=RED)
text(64, 38.9, "(enforce on the VMs via CSW agents)", size=8.6, color=GREY)

# Secure Connector tunnel (dashed)
ax.add_patch(FancyBboxPatch((46, 29), 36, 6,
             boxstyle="round,pad=0,rounding_size=0.8",
             linewidth=1.6, edgecolor=BLUE, facecolor="white",
             linestyle=(0, (4, 3)), zorder=2))
# padlock glyph: shackle (arc) + body
from matplotlib.patches import Arc
ax.add_patch(Arc((49.6, 32.9), 1.5, 1.7, theta1=0, theta2=180,
             linewidth=1.5, edgecolor=BLUE, zorder=4))
ax.add_patch(FancyBboxPatch((48.55, 30.5), 2.1, 2.0,
             boxstyle="round,pad=0,rounding_size=0.25",
             facecolor=BLUE, edgecolor="none", zorder=4))
ax.add_patch(Circle((49.6, 31.5), 0.32, facecolor="white", zorder=5))
text(66.5, 33.1, "Secure Connector Tunnel", size=9.4, color=NAVY, weight="bold")
text(66.5, 31.0, "(SaaS / non-routable vCenter)", size=8.6, color=GREY)

# =============================================================================
# RIGHT PANEL  --  Cisco Secure Workload
# =============================================================================
panel(90, 20, 34, 46, BLUE)
text(107, 62.5, "Cisco Secure Workload", size=14, color=BLUE, weight="bold")

# External orchestrator (gear) box
box(93.5, 55.5, 27, 5.6, BLUE, BLUEBG)
ax.add_patch(Circle((97.0, 58.3), 1.5, facecolor=BLUE, edgecolor="white", lw=0.8, zorder=4))
ax.add_patch(Circle((97.0, 58.3), 0.55, facecolor="white", zorder=5))
text(109.5, 58.9, "External Orchestrator", size=9.6, color=NAVY, weight="bold")
text(109.5, 57.2, "(vcenter)", size=8.8, color=GREY)

# arrow into inventory DB
ax.add_patch(FancyArrowPatch((107, 55.3), (107, 52.3),
             arrowstyle="-|>", mutation_scale=16, linewidth=2, color=NAVY, zorder=3))

# inventory database cylinder
cx, cy, cw, ch = 101.5, 43.5, 11, 8
ax.add_patch(Rectangle((cx, cy), cw, ch, facecolor="white", edgecolor=NAVY, lw=1.8, zorder=3))
from matplotlib.patches import Ellipse
ax.add_patch(Ellipse((cx + cw / 2, cy + ch), cw, 2.2, facecolor="white", edgecolor=NAVY, lw=1.8, zorder=4))
ax.add_patch(Ellipse((cx + cw / 2, cy), cw, 2.2, facecolor="white", edgecolor=NAVY, lw=1.8, zorder=3))
text(cx + cw / 2, cy + ch / 2 + 0.4, "Inventory", size=9.6, color=NAVY, weight="bold")
text(cx + cw / 2, cy + ch / 2 - 1.4, "Database", size=9.6, color=NAVY, weight="bold")

text(120, 47.5, "Labels:", size=8.6, color=GREY, ha="left")
text(120, 45.6, "orchestrator_*", size=8.6, color=GREY, ha="left")
text(120, 43.7, "orch_type=vcenter", size=8.6, color=GREY, ha="left")

# scopes + policies pills
ax.add_patch(FancyArrowPatch((104, 43.3), (99.5, 39.5),
             arrowstyle="-|>", mutation_scale=14, linewidth=1.8, color=NAVY, zorder=3))
ax.add_patch(FancyArrowPatch((110, 43.3), (114.5, 39.5),
             arrowstyle="-|>", mutation_scale=14, linewidth=1.8, color=NAVY, zorder=3))
box(93.5, 33.5, 12, 5.5, BLUE, BLUE)
text(99.5, 36.2, "Scopes", size=10, color="white", weight="bold")
box(108.5, 33.5, 12, 5.5, NAVY, NAVY)
text(114.5, 36.2, "Policies", size=10, color="white", weight="bold")

# =============================================================================
# NOTE box (bottom)
# =============================================================================
box(90, 22.5, 34, 8.6, "#E3B7B7", "#FBF0F0", lw=1.4)
# warning triangle
tri = Polygon([(94.5, 25.0), (96.5, 28.6), (92.5, 28.6)], closed=True,
              facecolor="none", edgecolor=RED, lw=1.6, zorder=4)
ax.add_patch(tri)
text(94.5, 27.0, "!", size=11, color=RED, weight="bold")
text(110.5, 28.6, "vCenter is a label-import orchestrator only.", size=8.9, color=RED, ha="center")
text(110.5, 26.6, "No enforcement to vCenter; VM tags/categories", size=8.6, color=RED, ha="center")
text(110.5, 24.7, "drive CSW scopes & agent-enforced policy.", size=8.6, color=RED, ha="center")

# ---- bottom gradient bar + caption -----------------------------------------
grad_y = 13
for i in range(200):
    frac = i / 199
    if frac < 0.6:
        t = frac / 0.6
        r = int(0x00 + t * (0x00 - 0x00)); g = int(0x20 + t * (0x7b - 0x20)); b = int(0x5b + t * (0xc7 - 0x5b))
    else:
        t = (frac - 0.6) / 0.4
        r = int(0x00); g = int(0x7b + t * (0xbc - 0x7b)); b = int(0xc7 + t * (0xeb - 0xc7))
    ax.add_patch(Rectangle((4 + frac * 120, grad_y), 120 / 200 + 0.2, 1.1,
                 facecolor=f"#{r:02x}{g:02x}{b:02x}", edgecolor="none", zorder=2))

text(64, 9.5,
     "vCenter VM inventory, tags & categories  \u2192  Secure Workload labels for scope & policy building",
     size=11, color=NAVY, weight="bold")

plt.subplots_adjust(left=0, right=1, top=1, bottom=0)
out = "csw-vcenter-architecture.png"
plt.savefig(out, dpi=100, facecolor="white", bbox_inches="tight", pad_inches=0.15)
print("wrote", out)
