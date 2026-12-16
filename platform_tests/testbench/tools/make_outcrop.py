"""Generate a synthetic geological outcrop test model for platform testing.

Outputs (in ../models):
  outcrop_<size>.glb   textured triangle mesh (like a photogrammetry model)
  outcrop_points.ply   coloured point cloud (binary PLY)
  outcrop_points.las   same point cloud as LAS 1.2 (point format 2, RGB) for Potree

The model is a 100 m x 60 m scene: a flat foreground, a steep cliff face with
dipping sedimentary strata, scree at the base and a vegetated plateau on top.
It is a stand-in until a real model from the supervisor is available.
"""
import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parent.parent / "models"
OUT.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(42)

LX, LY = 100.0, 60.0          # metres
CLIFF_Y0, CLIFF_Y1, CLIFF_H = 22.0, 30.0, 28.0

# ---------------------------------------------------------------- geometry
def profile(y):
    """Elevation along depth: flat -> scree ramp -> steep cliff -> plateau."""
    t = np.clip((y - CLIFF_Y0) / (CLIFF_Y1 - CLIFF_Y0), 0, 1)
    cliff = CLIFF_H * (t * t * (3 - 2 * t)) ** 0.8
    scree = 4.0 * np.clip((y - 14) / 8, 0, 1) ** 2 * (y < CLIFF_Y0 + 2)
    plateau = 0.04 * np.clip(y - CLIFF_Y1, 0, None) * CLIFF_H / 10
    return cliff + scree * (1 - t) + plateau


def noise(x, y, octaves=5, base=0.05, amp=1.0):
    z = np.zeros(np.broadcast(x, y).shape)
    f, a = base, amp
    for i in range(octaves):
        ph = rng_phase[i]
        z += a * np.sin(f * x * 6.28 + ph[0]) * np.cos(f * y * 6.28 + ph[1])
        z += a * 0.5 * np.sin(f * (x + y) * 4.1 + ph[2])
        f *= 2.1
        a *= 0.5
    return z


rng_phase = rng.uniform(0, 6.28, (8, 3))

# arc-length parametrisation along y so the cliff face gets enough texels
_ys = np.linspace(0, LY, 4000)
_zs = profile(_ys)
_s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(_ys), np.diff(_zs)))])
S_TOTAL = _s[-1]


def y_of_v(v):
    return np.interp(v * S_TOTAL, _s, _ys)


def surface(u, v):
    """u, v in [0,1] -> x, y, z (metres)."""
    x = u * LX
    y = y_of_v(v)
    z = profile(y)
    steep = np.clip((y - CLIFF_Y0 + 1) / 2, 0, 1) * np.clip((CLIFF_Y1 + 1 - y) / 2, 0, 1)
    # cliff face: horizontal roughness (ledges / recesses) pushes the face in y
    y = y + steep * (0.8 * noise(x, z, 4, 0.03, 1.0) + 0.3 * np.sin(z * 2.3))
    z = z + (1 - steep) * 0.35 * noise(x, y, 5, 0.02, 1.0)
    return x, y, z

# ---------------------------------------------------------------- colours
LAYERS = [  # (thickness m, RGB)
    (3.0, (196, 168, 120)),   # sandstone
    (1.2, (110, 100, 92)),    # shale
    (2.5, (214, 204, 182)),   # limestone
    (0.8, (150, 90, 60)),     # red mudstone
    (4.0, (188, 156, 104)),   # sandstone
    (1.5, (96, 92, 88)),      # shale
    (2.0, (222, 212, 190)),   # limestone
]
_th = np.array([l[0] for l in LAYERS])
_cols = np.array([l[1] for l in LAYERS], float)
_cum = np.concatenate([[0], np.cumsum(_th)])


def colour(x, y, z, slope):
    strat = (z + 0.12 * x + 0.3 * noise(x, y, 2, 0.05, 1)) % _cum[-1]
    idx = np.clip(np.searchsorted(_cum, strat, side="right") - 1, 0, len(LAYERS) - 1)
    c = _cols[idx]
    grain = rng.normal(0, 9, z.shape + (1,)) + 6 * noise(x * 3, z * 3, 3, 0.2, 1)[..., None]
    c = c + grain
    flat = np.clip(1 - slope / 0.6, 0, 1)[..., None]
    veg = np.array([78, 104, 52]) + rng.normal(0, 12, z.shape + (3,))
    soil = np.array([120, 104, 80]) + rng.normal(0, 10, z.shape + (3,))
    top = (z > CLIFF_H - 1)[..., None]
    ground = np.where(top, veg, soil)
    c = c * (1 - flat) + ground * flat
    return np.clip(c, 0, 255).astype(np.uint8)


def grid(nu, nv):
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv))
    return u, v, *surface(u, v)


def slope_of(z, x, y):
    dzdv, dzdu = np.gradient(z)
    dxu = np.gradient(x, axis=1)
    dyv = np.gradient(y, axis=0)
    dsv = np.hypot(dyv, dzdv) + 1e-6
    return np.abs(dzdv) / dsv + 0.3 * np.abs(dzdu) / (np.abs(dxu) + 1e-6)

# ---------------------------------------------------------------- GLB
def write_glb(path, nu, nv, tex):
    u, v, x, y, z = grid(nu, nv)
    # glTF is Y-up: (x, z, -y)
    pos = np.stack([x - LX / 2, z, -(y - LY / 2)], -1).reshape(-1, 3).astype(np.float32)
    uv = np.stack([u, v], -1).reshape(-1, 2).astype(np.float32)
    P = pos.reshape(nv, nu, 3)
    du = np.gradient(P, axis=1)
    dv = np.gradient(P, axis=0)
    n = np.cross(du, dv)  # points up (+Y) on flat ground
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
    nrm = n.reshape(-1, 3).astype(np.float32)
    i = np.arange(nu * nv).reshape(nv, nu)
    a, b, c, d = i[:-1, :-1], i[:-1, 1:], i[1:, :-1], i[1:, 1:]
    # counter-clockwise seen from above
    idx = np.stack([a, b, c, b, d, c], -1).reshape(-1).astype(np.uint32)

    # texture
    tu, tv, tx, ty, tz = grid(tex, tex)
    img = Image.fromarray(colour(tx, ty, tz, slope_of(tz, tx, ty)))
    bio = io.BytesIO()
    img.save(bio, "JPEG", quality=88)
    jpg = bio.getvalue()

    chunks, views, off = [], [], 0
    def add(data, target=None):
        nonlocal off
        b = data.tobytes() if hasattr(data, "tobytes") else data
        pad = (-len(b)) % 4
        views.append({"buffer": 0, "byteOffset": off, "byteLength": len(b), **({"target": target} if target else {})})
        chunks.append(b + b"\0" * pad)
        off += len(b) + pad
        return len(views) - 1

    vp, vn, vt, vi, vimg = add(pos, 34962), add(nrm, 34962), add(uv, 34962), add(idx, 34963), add(jpg)
    gltf = {
        "asset": {"version": "2.0", "generator": "thesis make_outcrop.py"},
        "scene": 0, "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": "Outcrop"}],
        "meshes": [{"name": "Outcrop", "primitives": [{
            "attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2}, "indices": 3, "material": 0}]}],
        "materials": [{"name": "rock", "pbrMetallicRoughness": {
            "baseColorTexture": {"index": 0}, "metallicFactor": 0, "roughnessFactor": 1}}],
        "textures": [{"source": 0, "sampler": 0}],
        "samplers": [{"magFilter": 9729, "minFilter": 9987}],
        "images": [{"bufferView": vimg, "mimeType": "image/jpeg"}],
        "accessors": [
            {"bufferView": vp, "componentType": 5126, "count": len(pos), "type": "VEC3",
             "min": pos.min(0).tolist(), "max": pos.max(0).tolist()},
            {"bufferView": vn, "componentType": 5126, "count": len(nrm), "type": "VEC3"},
            {"bufferView": vt, "componentType": 5126, "count": len(uv), "type": "VEC2"},
            {"bufferView": vi, "componentType": 5125, "count": len(idx), "type": "SCALAR"},
        ],
        "bufferViews": views,
        "buffers": [{"byteLength": off}],
        "extras": {"title": "Synthetic stratified outcrop (test model)", "units": "metres",
                   "crs_note": "local coordinates; origin at scene centre"},
    }
    js = json.dumps(gltf, separators=(",", ":")).encode()
    js += b" " * ((-len(js)) % 4)
    binb = b"".join(chunks)
    total = 12 + 8 + len(js) + 8 + len(binb)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total))
        f.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        f.write(struct.pack("<II", len(binb), 0x004E4942) + binb)
    print(f"{path.name}: {len(pos):,} vertices, {len(idx)//3:,} triangles, "
          f"texture {tex}px, {path.stat().st_size/1e6:.1f} MB")

# ---------------------------------------------------------------- point cloud
def write_points(n_side):
    u = rng.uniform(0, 1, n_side * n_side)
    v = rng.uniform(0, 1, n_side * n_side)
    x, y, z = surface(u, v)
    # slope from a coarse grid lookup
    gu, gv, gx, gy, gz = grid(256, 256)
    sl = slope_of(gz, gx, gy)
    s = sl[(v * 255).astype(int), (u * 255).astype(int)]
    rgb = colour(x, y, z, s)
    # georeference into a plausible projected CRS (UTM-like offsets)
    E, N = x + 500000.0, y + 5250000.0
    H = z + 180.0
    n = len(x)

    ply = OUT / "outcrop_points.ply"
    with open(ply, "wb") as f:
        f.write((f"ply\nformat binary_little_endian 1.0\nelement vertex {n}\n"
                 "property float x\nproperty float y\nproperty float z\n"
                 "property uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n").encode())
        rec = np.zeros(n, dtype=[("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("r", "u1"), ("g", "u1"), ("b", "u1")])
        rec["x"], rec["y"], rec["z"] = x - LX / 2, z, -(y - LY / 2)
        rec["r"], rec["g"], rec["b"] = rgb.T
        f.write(rec.tobytes())
    print(f"{ply.name}: {n:,} points, {ply.stat().st_size/1e6:.1f} MB")

    las = OUT / "outcrop_points.las"
    scale = 0.001
    off = np.array([E.min(), N.min(), H.min()]).round()
    X = np.round((E - off[0]) / scale).astype("<i4")
    Y = np.round((N - off[1]) / scale).astype("<i4")
    Z = np.round((H - off[2]) / scale).astype("<i4")
    rec = np.zeros(n, dtype=[("X", "<i4"), ("Y", "<i4"), ("Z", "<i4"), ("i", "<u2"), ("flags", "u1"),
                             ("cls", "u1"), ("ang", "i1"), ("ud", "u1"), ("src", "<u2"),  # format 2: no GPS time
                             ("R", "<u2"), ("G", "<u2"), ("B", "<u2")])
    rec["X"], rec["Y"], rec["Z"] = X, Y, Z
    rec["i"] = 1000
    rec["flags"] = 0b00001001  # return 1 of 1
    rec["cls"] = 1
    rec["R"], rec["G"], rec["B"] = (rgb.astype("<u2") * 257).T
    hdr = bytearray(227)
    hdr[0:4] = b"LASF"
    struct.pack_into("<BB", hdr, 24, 1, 2)
    hdr[26:58] = b"thesis".ljust(32, b"\0")
    hdr[58:90] = b"make_outcrop.py".ljust(32, b"\0")
    struct.pack_into("<HHHIIBHI", hdr, 90, 350, 2026, 227, 227, 0, 2, 26, n)
    struct.pack_into("<5I", hdr, 111, n, 0, 0, 0, 0)
    struct.pack_into("<3d", hdr, 131, scale, scale, scale)
    struct.pack_into("<3d", hdr, 155, *off)
    struct.pack_into("<6d", hdr, 179, E.max(), E.min(), N.max(), N.min(), H.max(), H.min())
    with open(las, "wb") as f:
        f.write(hdr)
        f.write(rec.tobytes())
    print(f"{las.name}: {n:,} points, {las.stat().st_size/1e6:.1f} MB")


if __name__ == "__main__":
    write_glb(OUT / "outcrop_medium.glb", 512, 384, 2048)
    write_glb(OUT / "outcrop_large.glb", 1200, 900, 4096)
    write_points(1400)  # ~2M points
