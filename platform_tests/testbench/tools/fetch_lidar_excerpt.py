"""Download a full-density excerpt of the USGS 3DEP Grand Canyon LiDAR (EPT on AWS, public domain)
and save it as a coloured PLY for the plain three.js point-cloud test.

Area: one EPT node (~1.2 km cube) around Phantom Ranch / Colorado River, with all its descendants.
Output: ../models/real/grandcanyon_points.ply (local metres, Y-up, coloured by elevation)
"""
import io
import json
import math
import sys
import urllib.request
from pathlib import Path

import laspy
import numpy as np

BASE = "https://s3-us-west-2.amazonaws.com/usgs-lidar-public/AZ_GrandCanyonNP_1_2019/"
OUT = Path(__file__).resolve().parent.parent / "models" / "real"
DEPTH = int(sys.argv[1]) if len(sys.argv) > 1 else 6
MAX_POINTS = int(sys.argv[2]) if len(sys.argv) > 2 else 6_000_000


def get(path):
    with urllib.request.urlopen(BASE + path, timeout=60) as r:
        return r.read()


ept = json.loads(get("ept.json"))
b = ept["bounds"]                       # cube bounds in EPSG:3857
lon, lat = -112.0909, 36.1047           # Phantom Ranch
x = lon * 20037508.34 / 180
y = math.log(math.tan((90 + lat) * math.pi / 360)) * 20037508.34 / math.pi
w = (b[3] - b[0]) / 2 ** DEPTH
key = (DEPTH, int((x - b[0]) // w), int((y - b[1]) // w))
print("bounds width per node at depth", DEPTH, "=", round(w), "m (web mercator)")

def is_desc(k):
    d, X, Y, Z = map(int, k.split("-"))
    if d < DEPTH:
        return False
    s = d - DEPTH
    return (X >> s, Y >> s) == key[1:]

def is_anc(k):   # node whose cube contains our area (on the way down to it)
    d, X, Y, Z = map(int, k.split("-"))
    if d > DEPTH:
        return False
    s = DEPTH - d
    return (key[1] >> s, key[2] >> s) == (X, Y)

# hierarchy: keys "D-X-Y-Z" -> count; -1 means a sub-hierarchy file must be fetched.
# Only follow sub-hierarchies that lead to or lie inside our area.
hier = {}
def load_hier(k):
    h = json.loads(get(f"ept-hierarchy/{k}.json"))
    for kk, v in h.items():
        if v == -1 and kk != k:
            if is_anc(kk) or is_desc(kk):
                load_hier(kk)
        else:
            hier[kk] = v
load_hier("0-0-0-0")

nodes = sorted((k for k in hier if is_desc(k) and hier[k] > 0), key=lambda k: int(k.split("-")[0]))
total = sum(hier[k] for k in nodes)
print(f"{len(nodes)} nodes, {total:,} points in the selected area")

xs, ys, zs, cls = [], [], [], []
n = 0
for k in nodes:
    if n >= MAX_POINTS:
        break
    las = laspy.read(io.BytesIO(get(f"ept-data/{k}.laz")))
    xs.append(np.asarray(las.x)); ys.append(np.asarray(las.y)); zs.append(np.asarray(las.z))
    cls.append(np.asarray(las.classification))
    n += len(las.x)
    print(f"  {k}: {len(las.x):,} pts (total {n:,})", flush=True)

X, Y, Z, C = map(np.concatenate, (xs, ys, zs, cls))
keep = C != 7                            # drop noise
X, Y, Z = X[keep], Y[keep], Z[keep]
scale = math.cos(math.radians(lat))      # web-mercator metres -> true metres
ex, ny, h = (X - X.mean()) * scale, (Y - Y.mean()) * scale, Z

# colour by elevation (same idea as Potree's elevation ramp)
t = np.clip((h - h.min()) / (np.ptp(h) + 1e-9), 0, 1)
ramp = np.array([[43, 75, 160], [80, 170, 190], [170, 210, 150], [240, 200, 110], [210, 90, 50]], float)
i = np.minimum((t * (len(ramp) - 1)).astype(int), len(ramp) - 2)
f = (t * (len(ramp) - 1) - i)[:, None]
rgb = (ramp[i] * (1 - f) + ramp[i + 1] * f).astype(np.uint8)

OUT.mkdir(parents=True, exist_ok=True)
rec = np.zeros(len(ex), dtype=[("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("r", "u1"), ("g", "u1"), ("b", "u1")])
rec["x"], rec["y"], rec["z"] = ex, h - h.min(), -ny        # Y-up for three.js
rec["r"], rec["g"], rec["b"] = rgb.T
path = OUT / "grandcanyon_points.ply"
with open(path, "wb") as fh:
    fh.write((f"ply\nformat binary_little_endian 1.0\nelement vertex {len(rec)}\n"
              "property float x\nproperty float y\nproperty float z\n"
              "property uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n").encode())
    fh.write(rec.tobytes())
print(f"{path.name}: {len(rec):,} points, extent {np.ptp(ex):.0f} x {np.ptp(ny):.0f} m, "
      f"relief {np.ptp(h):.0f} m ({h.min():.0f}–{h.max():.0f} m), {path.stat().st_size/1e6:.1f} MB")
