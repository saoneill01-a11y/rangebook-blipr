"""Mockup of a tape-on radar horn for BLIPR's front (Dec 6, 2026). python3 horn_mockup.py -> out/horn_mockup.png

The horn flares side to side only (H-plane sectoral horn): it narrows the K-LC5's wide side-to-side beam (~80 degrees)
to roughly 20-25 degrees for about +5 dB each way (~+10 dB of echo), and leaves the up-down beam (~34 degrees) alone.
Views: from above with the front edge at the top (as BLIPR sits beside the rifle, gun side on the left), and from the
front (looking back at BLIPR from downrange).
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, FancyBboxPatch

# case (mm), from blipr_case.py
WALL = 2.4
OW, OD, OH = 118.8, 130.8, 38.8          # outer width, depth, height with the lid
RADAR_X = WALL + 43.0 + 70.0 / 2         # radar centre from the case's left edge, seen from the front (80.4)
RADAR_Z = 2.4 + 3.0 + 25.0 / 2           # radar centre above the case bottom (17.9)
OPEN_W, OPEN_H = 34.0, 30.0              # opening in the front wall

# horn (mm)
THROAT_W = OPEN_W                        # inside width where it meets the case
MOUTH_W = 46.0                           # inside width at the open end
LENGTH = 45.0                            # front to back
IN_H = OPEN_H                            # inside height, the same all the way (no up-down flare)
T = 1.6                                  # wall thickness (4 perimeters)
TAB_W, TAB_H = 10.0, 24.0                # tape tabs on the left and right, flat against the case front

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "horn_mockup.png")
fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 7.5), gridspec_kw={"width_ratios": [1.15, 1]})

# ---------------- top view: front edge at the top; seen from above, the case's left/right (from the front) flip
def tx(x_front):            # x measured from the left edge as seen from the front -> x in the top view
    return OW - x_front
cx = tx(RADAR_X)
a1.add_patch(FancyBboxPatch((0, -OD), OW, OD, boxstyle="round,pad=0,rounding_size=6", fc="#e8e8e8", ec="k"))
a1.text(OW / 2, -OD / 2, "BLIPR\n(from above)", ha="center", va="center", fontsize=12, color="#555")
a1.add_patch(Rectangle((cx - 12.5, -WALL - 6.6), 25, 6, fc="#7aa6d8", ec="k"))
a1.text(cx, -WALL - 12, "radar", ha="center", va="top", fontsize=9)
a1.plot([cx - OPEN_W / 2, cx + OPEN_W / 2], [0, 0], color="#2a6", lw=4)
# horn walls (outer and inner outlines), foil shown inside
for s in (-1, 1):
    inner = [(cx + s * THROAT_W / 2, 0), (cx + s * MOUTH_W / 2, LENGTH)]
    outer = [(cx + s * (THROAT_W / 2 + T), 0), (cx + s * (MOUTH_W / 2 + T), LENGTH)]
    a1.add_patch(Polygon([inner[0], inner[1], outer[1], outer[0]], closed=True, fc="#f4c56a", ec="k"))
    a1.plot([inner[0][0] - s * 0.4, inner[1][0] - s * 0.4], [inner[0][1], inner[1][1]], color="#888", lw=2.5)
    a1.add_patch(Rectangle((cx + s * (THROAT_W / 2 + T) - (TAB_W if s < 0 else 0), 0), TAB_W, 2.0, fc="#f4c56a", ec="k"))
a1.annotate("", xy=(cx - MOUTH_W / 2, LENGTH + 6), xytext=(cx + MOUTH_W / 2, LENGTH + 6), arrowprops=dict(arrowstyle="<->"))
a1.text(cx, LENGTH + 8, f"{MOUTH_W:.0f} mm inside", ha="center", va="bottom", fontsize=9)
a1.annotate("", xy=(cx - THROAT_W / 2, -5), xytext=(cx + THROAT_W / 2, -5), arrowprops=dict(arrowstyle="<->", color="#2a6"))
a1.text(cx, -WALL - 24, f"{THROAT_W:.0f} mm at the case\n(the window opening)", ha="center", va="top", fontsize=8, color="#2a6")
a1.annotate("", xy=(cx + MOUTH_W / 2 + 12, 0), xytext=(cx + MOUTH_W / 2 + 12, LENGTH), arrowprops=dict(arrowstyle="<->"))
a1.text(cx + MOUTH_W / 2 + 14, LENGTH / 2, f"{LENGTH:.0f} mm", ha="left", va="center", fontsize=9)
a1.text(cx - MOUTH_W / 2 - 4, LENGTH * 0.55, "foil tape\ninside\n(grey)", ha="right", va="center", fontsize=9, color="#666")
a1.text(cx - THROAT_W / 2 - T - TAB_W / 2, 3.5, "tape tab", ha="center", va="bottom", fontsize=8)
for ang in (-11, 11):   # rough beam edges with the horn (~22 degrees)
    import math
    a1.plot([cx, cx + math.tan(math.radians(ang)) * (LENGTH + 30)], [-WALL - 3, LENGTH + 30], ls=":", color="#c33")
a1.text(cx + 22, LENGTH + 26, "beam ~20-25° wide\n(was ~80°)", ha="left", va="center", fontsize=9, color="#c33")
a1.text(OW - 4, LENGTH + 40, "DOWNRANGE ↑", fontsize=11, fontweight="bold", ha="right")
a1.text(4, -OD + 4, "gun side ←  (screen corner at the back, nearest you)", fontsize=9, va="bottom")
a1.set_xlim(-8, OW + 8); a1.set_ylim(-OD - 8, LENGTH + 55)
a1.set_aspect("equal"); a1.axis("off")
a1.set_title("From above (front edge at the top)")

# ---------------- front view: looking back at BLIPR from downrange
a2.add_patch(FancyBboxPatch((0, 0), OW, OH, boxstyle="round,pad=0,rounding_size=2", fc="#e8e8e8", ec="k"))
a2.plot([-10, OW + 10], [0, 0], color="#963", lw=3)
a2.text(OW + 9, -1.5, "bench / tripod", ha="right", va="top", fontsize=8, color="#963")
rx = RADAR_X
a2.add_patch(Rectangle((rx - 12.5, RADAR_Z - 12.5), 25, 25, fc="#7aa6d8", ec="k", alpha=0.6))
# mouth outline (outer) and inner opening
a2.add_patch(Rectangle((rx - MOUTH_W / 2 - T, RADAR_Z - IN_H / 2 - T), MOUTH_W + 2 * T, IN_H + 2 * T, fc="#f4c56a", ec="k"))
a2.add_patch(Rectangle((rx - MOUTH_W / 2, RADAR_Z - IN_H / 2), MOUTH_W, IN_H, fc="white", ec="#888", lw=2.5))
a2.add_patch(Rectangle((rx - 12.5, RADAR_Z - 12.5), 25, 25, fc="#7aa6d8", ec="k", alpha=0.6))
a2.add_patch(Rectangle((rx - OPEN_W / 2, RADAR_Z - OPEN_H / 2), OPEN_W, OPEN_H, fill=False, ec="#2a6", lw=2, ls="--"))
for s in (-1, 1):
    x0 = rx + s * (THROAT_W / 2 + T) - (TAB_W if s < 0 else 0)
    a2.add_patch(Rectangle((x0, RADAR_Z - TAB_H / 2), TAB_W, TAB_H, fc="#f4c56a", ec="k", alpha=0.5, ls="--"))
a2.text(rx, RADAR_Z, "radar", ha="center", va="center", fontsize=9)
a2.annotate("", xy=(rx + MOUTH_W / 2 + T + 4, RADAR_Z - IN_H / 2), xytext=(rx + MOUTH_W / 2 + T + 4, RADAR_Z + IN_H / 2),
            arrowprops=dict(arrowstyle="<->"))
a2.text(rx + MOUTH_W / 2 + T + 6, RADAR_Z, f"{IN_H:.0f} mm inside,\nthe same all\nthe way back", ha="left", va="center", fontsize=8)
gap = RADAR_Z - IN_H / 2 - T
a2.text(rx, -4, f"bottom wall {gap:.1f} mm above the case bottom", ha="center", va="top", fontsize=8)
a2.text(OW / 2 - 30, OH + 4, "gun side →", fontsize=9)
a2.set_xlim(-12, OW + 12); a2.set_ylim(-14, OH + 12)
a2.set_aspect("equal"); a2.axis("off")
a2.set_title("From the front (looking back from downrange)")

fig.suptitle("BLIPR tape-on horn (mockup): flares side to side only, 3D-printed, foil tape on the inside walls", fontsize=13)
fig.text(0.5, 0.03,
         f"Walls {T} mm (4 perimeters). Prints standing on its back edge, no supports. Foil on all four inside walls, smooth, seams running "
         "front to back,\nwrapped a few mm over the front edge; none over the radar window. Tape tabs (dashed) sit flat on the case front "
         "either side of the window.", ha="center", fontsize=9)
plt.savefig(out, dpi=110, bbox_inches="tight")
print(out)
