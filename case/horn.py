"""(Superseded by the SolidCraft design case/horn.sc, which writes out/horn.stl and out/horn.step; this script
makes the same shape.) Tape-on radar horn for BLIPR's front (Dec 6, 2026; see horn_mockup.py and out/horn_mockup.png).

    python3 horn.py      -> out/horn.stl, out/horn_preview.png

Flares side to side only: inside 34 mm wide at the case (the front window opening) to 46 mm at the mouth, 30 mm tall
inside all the way, 45 mm long, 1.6 mm walls, a 10 x 24 x 2 mm tape tab each side at the back. Printed standing on its
back edge (the end that goes against the case), no supports. Foil tape goes on all four inside walls.
Coordinates: X side to side, Y up and down, Z downrange (0 = the case's front face); the STL has Z up for printing.
"""
import os
import numpy as np
import manifold3d as m3
import trimesh

THROAT_W, MOUTH_W, IN_H, LENGTH, T = 34.0, 46.0, 30.0, 45.0, 1.6
TAB_W, TAB_H, TAB_T = 10.0, 24.0, 2.0
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def frustum(w0, w1, h, z0, z1):
    """solid with a w0 x h rectangle at z0 and w1 x h at z1 (centred on X=Y=0)"""
    pts = []
    for w, z in ((w0, z0), (w1, z1)):
        for sx in (-1, 1):
            for sy in (-1, 1):
                pts.append((sx * w / 2, sy * h / 2, z))
    return m3.Manifold.hull_points(pts)


def horn():
    slope = (MOUTH_W - THROAT_W) / LENGTH            # inside width grows this much per mm
    outer = frustum(THROAT_W + 2 * T, MOUTH_W + 2 * T, IN_H + 2 * T, 0, LENGTH)
    inner = frustum(THROAT_W - slope * 2, MOUTH_W + slope * 2, IN_H, -1, LENGTH + 1)   # runs past both ends
    body = outer - inner
    for s in (-1, 1):
        x0 = s * (THROAT_W / 2 + T) - (TAB_W if s < 0 else 0)
        tab = m3.Manifold.cube((TAB_W + 0.5, TAB_H, TAB_T)).translate((x0 - (0.5 if s > 0 else 0), -TAB_H / 2, 0))
        body = body + tab
    return body


def main():
    os.makedirs(OUT, exist_ok=True)
    b = horn()
    mesh = b.to_mesh()
    tm = trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts))
    path = os.path.join(OUT, "horn.stl")
    tm.export(path)
    print(f"{path}: {len(tm.faces)} triangles, watertight {tm.is_watertight}, volume {tm.volume / 1000:.1f} cm^3, "
          f"size {np.round(tm.extents, 1)} mm")
    # preview: three views
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    fig = plt.figure(figsize=(12, 5))
    for i, (el, az, title) in enumerate([(25, -60, "as printed (case end down)"), (90, -90, "from the mouth"), (0, 0, "from the side")]):
        ax = fig.add_subplot(1, 3, i + 1, projection="3d")
        ax.add_collection3d(Poly3DCollection(tm.vertices[tm.faces], fc="#f4c56a", ec="#00000022", lw=0.2))
        lim = 30
        ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_zlim(-5, LENGTH + 10)
        ax.set_box_aspect((1, 1, (LENGTH + 15) / (2 * lim)))
        ax.view_init(el, az)
        ax.set_title(title)
        ax.set_axis_off()
    p2 = os.path.join(OUT, "horn_preview.png")
    plt.savefig(p2, dpi=100, bbox_inches="tight")
    print(p2)


if __name__ == "__main__":
    main()
