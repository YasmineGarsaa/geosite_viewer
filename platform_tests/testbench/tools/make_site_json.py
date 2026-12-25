"""Writes one JSON description file per geosite into project/public/data/sites/ plus an index (sites.json).

Facts come from web research on 17 Dec 2026 (sources listed per site). Coordinates are approximate (village/area
level) and annotation positions are picked automatically from the model geometry – both are flagged for checking.
Run:  python make_site_json.py
"""
import itertools
import json
import struct
from datetime import date
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve()
TESTBENCH = HERE.parents[1]
PROJECT = HERE.parents[3]
RAW = TESTBENCH / "models" / "geosites"          # original downloads (plain float positions)
WEB = TESTBENCH / "models" / "geosites_web"      # compressed versions used by the app
OUT = PROJECT / "public" / "data" / "sites"

CTYPE = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}


# ------------------------------------------------------------------ geometry helpers
def node_matrix(n):
    if "matrix" in n:
        return np.array(n["matrix"]).reshape(4, 4).T
    T = np.eye(4); T[:3, 3] = n.get("translation", [0, 0, 0])
    x, y, z, w = n.get("rotation", [0, 0, 0, 1])
    R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                  [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                  [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    M = np.eye(4); M[:3, :3] = R @ np.diag(n.get("scale", [1, 1, 1]))
    return T @ M


def world_vertices(path, max_per_prim=60000):
    """All vertex positions in scene (world) coordinates, subsampled."""
    b = path.read_bytes()
    jl = struct.unpack("<I", b[12:16])[0]
    g = json.loads(b[20:20 + jl])
    bin_start = 20 + jl + 8
    pts = []

    def accessor(i):
        a = g["accessors"][i]; bv = g["bufferViews"][a["bufferView"]]
        dt = CTYPE[a["componentType"]]; n = a["count"]
        off = bin_start + bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        stride = bv.get("byteStride", 0) or 3 * np.dtype(dt).itemsize
        raw = np.frombuffer(b, dtype=np.uint8, count=stride * (n - 1) + 3 * np.dtype(dt).itemsize, offset=off)
        arr = np.lib.stride_tricks.as_strided(raw, shape=(n, 3 * np.dtype(dt).itemsize), strides=(stride, 1))
        return np.ascontiguousarray(arr).view(dt).reshape(n, 3).astype(np.float64)

    def walk(i, P):
        n = g["nodes"][i]; W = P @ node_matrix(n)
        if "mesh" in n:
            for p in g["meshes"][n["mesh"]]["primitives"]:
                v = accessor(p["attributes"]["POSITION"])
                if len(v) > max_per_prim:
                    v = v[np.linspace(0, len(v) - 1, max_per_prim).astype(int)]
                pts.append((np.c_[v, np.ones(len(v))] @ W.T)[:, :3])
        for c in n.get("children", []):
            walk(c, W)

    for r in g["scenes"][g.get("scene", 0)]["nodes"]:
        walk(r, np.eye(4))
    return np.vstack(pts)


def anchor(v, where):
    """Pick an approximate surface point: top / front / base / left / right (Y is up, +Z faces the default camera)."""
    lo, hi = v.min(0), v.max(0); c = (lo + hi) / 2; s = hi - lo
    near_xz = np.hypot((v[:, 0] - c[0]) / s[0], (v[:, 2] - c[2]) / s[2]) < 0.25
    mid_y = np.abs(v[:, 1] - c[1]) < 0.15 * s[1]
    mid_x = np.abs(v[:, 0] - c[0]) < 0.15 * s[0]
    if where == "top":
        cand = v[near_xz] if near_xz.sum() > 20 else v
        return cand[cand[:, 1].argmax()]
    if where == "base":
        cand = v[near_xz] if near_xz.sum() > 20 else v
        q = cand[cand[:, 1] < np.quantile(cand[:, 1], 0.05)]
        return q[np.abs(q[:, 0] - c[0]).argmin()]
    if where == "front":
        cand = v[mid_y & mid_x]; cand = cand if len(cand) > 20 else v
        return cand[cand[:, 2].argmax()]
    if where in ("left", "right"):
        cand = v[mid_y]; cand = cand if len(cand) > 20 else v
        return cand[cand[:, 0].argmin()] if where == "left" else cand[cand[:, 0].argmax()]
    raise ValueError(where)


# ------------------------------------------------------------------ site content
CC_BY = {"name": "CC BY 4.0", "url": "https://creativecommons.org/licenses/by/4.0/"}

SITES = [
    dict(
        id="baradla_dragonhead", name="Baradla Cave – 'Dragon's Head'", name_local="Baradla-barlang, Sárkányfej",
        country="Hungary", region="Aggtelek Karst, Borsod-Abaúj-Zemplén",
        location=dict(lat=48.4718, lon=20.5372, note="Vörös-tó entrance of Baradla Cave, where the tour that passes the Dragon's Head starts; the formation itself is inside the cave (checked in OpenStreetMap, 18 Dec 2026)"),
        protection=["UNESCO World Heritage: Caves of Aggtelek Karst and Slovak Karst (1995)", "Aggtelek National Park"],
        site_type="cave / dripstone",
        geology=dict(rock="Limestone (host rock); the dripstone itself is calcite",
                     age="Host limestone: Middle Triassic (Ladinian), about 230 million years",
                     process="Dripstone grows where water rich in dissolved calcium carbonate drips into the cave, "
                             "releases carbon dioxide and leaves a thin layer of calcite behind – layer by layer, over "
                             "thousands of years."),
        text_public="Deep inside Baradla Cave, dripping water has built a rock that looks like a dragon's head. "
                    "Baradla continues into Slovakia as Domica Cave; together they are more than 25 km long and part of "
                    "a UNESCO World Heritage site. The Dragon's Head is seen on the tour from the Vörös-tó entrance.",
        text_student="The cave is dissolved in Middle Triassic Wetterstein-type lagoon limestone. Speleothems such as "
                     "this composite stalagmite form by calcite precipitation when CO2 degasses from drip water. Shapes "
                     "like the 'Dragon's Head' result from changing drip points and flow over time.",
        annotations=[("top", "Stalagmite tips", "Each pointed column grew upwards under its own drip point."),
                     ("front", "The 'dragon's head'", "Water flowing over the surface shaped the rounded 'head' and 'snout'."),
                     ("base", "Flowstone base", "Thin sheets of calcite spread over the floor where water flowed away.")],
        model=dict(sketchfab_uid="f80bb0795ed348e7bb0c0c69e3e3aba3", method="Phone LiDAR scan (Scaniverse)"),
        credit=dict(author="Országos Barlangnyilvántartás (Hungarian national cave registry)",
                    source="https://sketchfab.com/3d-models/f80bb0795ed348e7bb0c0c69e3e3aba3", license=CC_BY),
        sources=["https://en.wikipedia.org/wiki/Baradla_cave", "https://www.mindat.org/loc-67276.html",
                 "https://worldheritageoutlook.iucn.org/node/1066", "https://anp.hu/content/images/az-aggteleki-karszt-barlangjai-leporello-bQyLWHBSa.pdf"],
    ),
    dict(
        id="tohonya_niche", name="Tohonya Gorge rock niche", name_local="Tohonya-szurdoki-kőfülke",
        country="Hungary", region="Aggtelek Karst (near Jósvafő), Borsod-Abaúj-Zemplén",
        location=dict(lat=48.4901, lon=20.5479, note="Tohonya Gorge, stop 7 of the Tohonya–Kuriszlán trail; exact position of the niche in the gorge not known (checked in OpenStreetMap, 18 Dec 2026)"),
        protection=["Aggtelek National Park", "UNESCO World Heritage area (Aggtelek Karst)"],
        site_type="karst landform / rock niche",
        geology=dict(rock="Limestone", age="Triassic (regional bedrock of the Aggtelek Karst)",
                     process="A small hollow in the gorge wall, widened by dissolution of the limestone and by weathering."),
        text_public="The Tohonya Gorge near Jósvafő is a narrow, steep valley with rocky walls. This small rock niche "
                    "shows how water slowly dissolves limestone and carves hollows into it.",
        text_student="The Aggtelek Karst is built mainly of Triassic limestone and dolomite. Rock niches (kőfülke) are "
                     "shallow cavities in karst valley walls, enlarged by dissolution and frost weathering. The gorge "
                     "belongs to the karst water system around the Jósvafő springs.",
        annotations=[("front", "Niche opening", "The hollow was widened by water dissolving the limestone."),
                     ("top", "Rock overhang", "Harder rock above the niche forms a small roof."),
                     ("base", "Niche floor", "Debris and soil collect on the floor of the niche.")],
        model=dict(sketchfab_uid="5709e93a85664e7c9654b71e6ce9c712", method="Phone LiDAR scan (Scaniverse)"),
        credit=dict(author="Országos Barlangnyilvántartás (Hungarian national cave registry)",
                    source="https://sketchfab.com/3d-models/5709e93a85664e7c9654b71e6ce9c712", license=CC_BY),
        sources=["https://www.sav.sk/journals/uploads/05140838GeolCarp_Vol52_No5_287_299.pdf",
                 "https://anp.hu/content/images/x57095_tohony_leporello_v07-aeXo_X1fP.pdf"],
    ),
    dict(
        id="csevi_shelter", name="Csévi Cliffs rock shelter", name_local="Csévi-szirti-sziklaeresz",
        country="Hungary", region="Pilis Mountains (above Piliscsév), Komárom-Esztergom",
        location=dict(lat=47.6996, lon=18.8453, note="Csévi Cliffs, north-west side of Pilis peak (checked in OpenStreetMap, 18 Dec 2026)"),
        protection=["Duna–Ipoly National Park (strictly protected area)"],
        site_type="rock shelter / cliff",
        geology=dict(rock="Limestone (Dachstein Limestone reported for the Csévi Cliffs section)",
                     age="Late Triassic, about 210 million years",
                     process="An overhanging rock face (rock shelter) formed where weathering removed rock below a "
                             "more resistant layer."),
        text_public="The Csévi Cliffs, on the steep north-west side of Pilis peak (756 m), are about 1 km of rock walls full of small caves and overhangs. This rock shelter is a "
                    "natural roof of limestone – places like this have offered shelter to people and animals for "
                    "thousands of years.",
        text_student="The Csévi Cliffs expose Dachstein Limestone of the Pilis Mountains. Rock shelters (sziklaeresz) "
                     "form by weathering and karst dissolution under a resistant ledge. Nearby Csévi Cave is a known "
                     "archaeological site.",
        annotations=[("top", "Overhanging roof", "A resistant limestone ledge protects the space below."),
                     ("front", "Weathered cliff face", "Frost and water break the rock into angular pieces."),
                     ("base", "Shelter floor", "A dry, protected floor – used by people and animals in the past.")],
        model=dict(sketchfab_uid="6600e46a82da404e9eedbbde306f372f", method="Phone LiDAR scan (Scaniverse)"),
        credit=dict(author="Ariadne Karszt- és Barlangkutató Egyesület (Ariadne Karst and Cave Research Association)",
                    source="https://sketchfab.com/3d-models/6600e46a82da404e9eedbbde306f372f", license=CC_BY),
        sources=["https://real.mtak.hu/55047/1/ceugeol.53.2010.2-3.7.pdf",
                 "https://archeodatabase.hnm.hu/en/node/26165"],
    ),
    dict(
        id="kisgerecse_wall", name="Kis-Gerecse limestone wall", name_local="Kis-Gerecse, Illúzió-fal",
        country="Hungary", region="Gerecse Mountains, Komárom-Esztergom",
        location=dict(lat=47.6893, lon=18.4931, note="Kis-Gerecse climbing wall in the old quarry (checked in OpenStreetMap, 18 Dec 2026)"),
        protection=["Gerecse Landscape Protection Area"],
        site_type="quarry wall / bedded limestone",
        geology=dict(rock="Layered limestone", age="Late Triassic to Early Jurassic, about 210–180 million years (exact unit of the wall: to verify)",
                     process="Limestone deposited in a sea in layers; the wall was exposed by quarrying, and "
                             "blasting left fractured surfaces."),
        text_public="This former quarry wall shows limestone laid down in layers at the bottom of a sea, about 200 million years ago. "
                    "Today it is one of Hungary's best-known climbing crags – the coloured lines on the model are "
                    "climbing routes.",
        text_student="The Gerecse belongs to the Transdanubian Range and consists mainly of Late Triassic Dachstein "
                     "Limestone, covered in places by Jurassic beds. The Kis-Gerecse quarry is the type section of the "
                     "Early Jurassic (Toarcian) Kisgerecse Marl; nearby Tardos is known for red, ammonite-bearing Jurassic limestone. Note: climbing routes are painted onto the model texture.",
        annotations=[("front", "Limestone beds", "Each horizontal layer is a period of sediment settling on the sea floor."),
                     ("top", "Top of the wall", "The upper part shows fractures from quarry blasting."),
                     ("base", "Quarry floor", "Rock was removed here until quarrying stopped.")],
        model=dict(sketchfab_uid="ff21f9e32359409e8085bbe34779fbcf", method="Photogrammetry",
                   note="Climbing routes drawn on the texture"),
        credit=dict(author="Nagyteso", source="https://sketchfab.com/3d-models/ff21f9e32359409e8085bbe34779fbcf",
                    license=CC_BY),
        sources=["https://www.summitpost.org/kis-gerecse/791261", "https://www.thecrag.com/en/climbing/hungary/kisgerecse"],
    ),
    dict(
        id="broadhaven_folds", name="Broadhaven folds", name_local="Broad Haven",
        country="United Kingdom", region="Pembrokeshire, Wales",
        location=dict(lat=51.787, lon=-5.1045, note="North end of Broad Haven beach, near Den's Door and Sleek Stone (checked in OpenStreetMap, 18 Dec 2026)"),
        protection=["Geological Society: one of the '100 Great Geosites'", "Pembrokeshire Coast National Park"],
        site_type="folds and thrusts in a sea cliff",
        geology=dict(rock="Sandstones, siltstones, shales and thin coal layers",
                     age="Late Carboniferous (about 310 million years)",
                     process="During the Variscan mountain building the layers were pushed together, folded and "
                             "cut by thrust faults."),
        text_public="At Broad Haven the rock layers in the cliff are bent like a folded carpet. They were squeezed "
                    "when two continents collided about 300 million years ago and built a mountain chain across Europe.",
        text_student="Upper Carboniferous fluvio-deltaic sandstones and shales at the Variscan orogenic front show "
                     "asymmetric folds cut by northward-propagating thrusts (Williams & Chapman 1983; Smallwood 1985: "
                     "thin-skinned thrust model). Best seen just north of the beach.",
        annotations=[("front", "Asymmetric fold", "One limb of the fold is steeper than the other – a sign of the push direction."),
                     ("top", "Thrust fault", "Along thrusts, older layers were pushed over younger ones."),
                     ("base", "Beach platform", "Waves erode the cliff and keep the structures fresh and visible.")],
        model=dict(sketchfab_uid="81a1a6ab7941426d976e7d7fa5b025d8", method="Photogrammetry (Agisoft PhotoScan)"),
        credit=dict(author="e.RocK", source="https://sketchfab.com/3d-models/81a1a6ab7941426d976e7d7fa5b025d8",
                    license=CC_BY),
        sources=["https://www.geolsoc.org.uk/GeositesBroadhaven", "https://en.wikipedia.org/wiki/Geology_of_Pembrokeshire"],
    ),
    dict(
        id="lesvos_olympus", name="Olympus tectonic window, Lesvos", name_local="Τεκτονικό παράθυρο Ολύμπου",
        country="Greece", region="Lesvos island, North Aegean",
        location=dict(lat=39.0724, lon=26.3534, note="Summit of Mount Olympus, 967 m (checked in OpenStreetMap, 18 Dec 2026)"),
        protection=["Lesvos UNESCO Global Geopark (listed geosite: 'Tectonic Window of Olympus')"],
        site_type="tectonic window / mountain landscape",
        geology=dict(rock="Metamorphic rocks of the lower unit (schists, marbles) below thrust ophiolite rocks",
                     age="Basement rocks Late Palaeozoic–Triassic; exhumed in the Late Eocene–Oligocene",
                     process="A tectonic window: erosion of a thrust sheet opens a 'window' onto the older rocks "
                             "lying underneath it."),
        text_public="Mount Olympus on Lesvos (about 967 m) is like a window into the Earth. Erosion has removed part of "
                    "a huge rock sheet that was pushed over the island, so you can see the older rocks below it.",
        text_student="On Lesvos, ophiolites and their metamorphic sole were thrust over Permo-Triassic continental-margin "
                     "rocks. Later extension and erosion exhumed the lower unit, exposed as the Olympus tectonic window. "
                     "This model covers about 2 × 2.3 km with ~1 km of relief.",
        annotations=[("top", "Summit of Olympus", "The highest part of the window, about 967 m above sea level."),
                     ("front", "Lower unit rocks", "Older rocks exposed where the overlying thrust sheet was eroded."),
                     ("base", "Valley floor", "Rivers cut into the window and carry the eroded material away.")],
        model=dict(sketchfab_uid="f0a28d21b8bf4921b48c884ae7c64f6c", method="Photogrammetry (aerial)"),
        credit=dict(author="Lesvos_Museum (Natural History Museum of the Lesvos Petrified Forest)",
                    source="https://sketchfab.com/3d-models/f0a28d21b8bf4921b48c884ae7c64f6c", license=CC_BY),
        sources=["https://doi.org/10.3390/ijgi10080535",
                 "https://ejournals.epublishing.ekt.gr/index.php/geosociety/article/download/17022/15178",
                 "https://www.archaeology.wiki/?p=119062", "https://lesvosmuseum.gr/en/node/103"],
    ),
    dict(
        id="steinerne_rose", name="Steinerne Rose (pillow lava)", name_local="Steinerne Rose",
        country="Germany", region="Saalburg-Ebersdorf, Thuringia",
        location=dict(lat=50.5208, lon=11.7347, note="Steinerne Rose natural monument (Wikipedia and Wikimedia Commons, 18 Dec 2026)"),
        protection=["Natural monument (Naturdenkmal)", "Thuringian Slate Mountains / Upper Saale Nature Park"],
        site_type="pillow lava",
        geology=dict(rock="Picrite (pillow lava); some sources say diabase", age="Middle Devonian, about 390 million years",
                     process="Lava erupted on the sea floor and cooled into pillow-shaped bodies with concentric layers. "
                             "Weathering peels the layers apart so they look like an opening rosebud."),
        text_public="This 'Stone Rose' was once hot lava flowing out on the sea floor, about 390 million years ago. "
                    "The lava cooled into round pillows with layers like an onion – weathering opened them up like a rose.",
        text_student="Middle Devonian submarine lava (picrite according to the Thuringian geological survey) formed "
                     "pillow bodies with concentric internal structure, later enclosed in clay slate. In 2013 it was "
                     "voted Germany's second most beautiful natural wonder.",
        annotations=[("front", "Pillow 'petals'", "Concentric layers of a lava pillow, opened by weathering."),
                     ("top", "Pillow core", "The rounded shape shows how the lava cooled from the outside in."),
                     ("base", "Surrounding rock", "The pillows are enclosed in younger slate.")],
        model=dict(sketchfab_uid="d669768f18cc4976bc8bcf077fb17d78", method="Photogrammetry",
                   note="Model has no real-world scale (about 2 cm across in the file)"),
        credit=dict(author="outcropwizard", source="https://sketchfab.com/3d-models/d669768f18cc4976bc8bcf077fb17d78",
                    license=CC_BY),
        sources=["https://en.wikipedia.org/wiki/Steinerne_Rose", "https://dewiki.de/Lexikon/Steinerne_Rose"],
    ),
    dict(
        id="teufelstisch", name="Teufelstisch ('Devil's Table')", name_local="Teufelstisch Hinterweidenthal",
        country="Germany", region="Palatinate Forest (Hinterweidenthal), Rhineland-Palatinate",
        location=dict(lat=49.1950, lon=7.7439, note="Teufelstisch rock (Wikipedia and Wikimedia Commons photo positions, 18 Dec 2026)"),
        protection=["Natural monument (Naturdenkmal)", "National Geotope of Germany (2006)", "Palatinate Forest–North Vosges Biosphere Reserve"],
        site_type="erosion landform / rock pillar",
        geology=dict(rock="Medium- to coarse-grained sandstone", age="Early Triassic (Buntsandstein), about 250 million years",
                     process="Sandstone was deposited by rivers in a dry climate; later weathering and erosion removed the "
                             "softer rock below a harder cap, leaving a table-shaped pillar about 14 m high."),
        text_public="The 'Devil's Table' is a 14 m high rock shaped like a giant mushroom or table. Its sandstone formed "
                    "about 250 million years ago from river sand; wind, water and frost removed the softer rock beneath "
                    "the hard top plate.",
        text_student="Lower Buntsandstein fluvial sandstones of the Palatinate Forest; differential weathering left a "
                     "resistant cap rock on a narrower pillar (height ~14 m; 11 m in Häfner & Böhler 1987). "
                     "Awarded 'National Geotope' in 2006.",
        annotations=[("top", "Table top", "A harder sandstone layer that protects the pillar below."),
                     ("front", "Pillar", "Softer sandstone, narrowed by weathering."),
                     ("base", "Foot of the rock", "Weathered sand collects around the base.")],
        model=dict(sketchfab_uid="1d054ee6058b4f738e817d46480b1949", method="Photogrammetry"),
        credit=dict(author="outcropwizard", source="https://sketchfab.com/3d-models/1d054ee6058b4f738e817d46480b1949",
                    license=CC_BY),
        sources=["https://en.wikipedia.org/wiki/Teufelstisch_(Hinterweidenthal)", "https://www.kuladig.de/Objektansicht/Drucken/KLD-272315"],
    ),
    dict(
        id="blauer_stein", name="Blauer Stein basalt columns", name_local="Blauer Stein, Windeck-Kuchhausen",
        country="Germany", region="Windeck (Rhein-Sieg district), North Rhine-Westphalia",
        location=dict(lat=50.7495, lon=7.5602, note="Blauer Stein, Windeck-Kuchhausen (checked in OpenStreetMap, 18 Dec 2026)"),
        protection=["Natural monument (Naturdenkmal)", "Geotope GK-5211-002 (Geological Survey NRW)"],
        site_type="columnar basalt / former quarry", reserve=True,
        geology=dict(rock="Basalt", age="About 25 million years (Tertiary) – per uploader, to verify",
                     process="Lava cooled and shrank, cracking into columns; columns are vertical in the centre and "
                             "inclined at the edges of the former lava body."),
        text_public="In this old quarry, cooling lava cracked into long columns – vertical in the middle, tilted at the "
                    "sides. The name 'Blue Stone' comes from the bluish basalt columns inside the outcrop.",
        text_student="Columnar jointing forms perpendicular to cooling surfaces, so the change from vertical to inclined "
                     "columns outlines the shape of the cooling body. Quarried by the Linzer Basalt AG until the early "
                     "20th century; protected geotope of NRW.",
        annotations=[("front", "Basalt columns", "Cracks formed as the lava cooled and contracted."),
                     ("left", "Inclined columns", "At the edges the columns lean – they grow at right angles to the cooling surface."),
                     ("base", "Quarry floor", "Basalt was quarried here until the early 1900s.")],
        model=dict(sketchfab_uid="4530be21aff44f4b9ba732fd4c3210f2", method="Photogrammetry"),
        credit=dict(author="outcropwizard", source="https://sketchfab.com/3d-models/4530be21aff44f4b9ba732fd4c3210f2",
                    license=CC_BY),
        sources=["https://www.gd.nrw.de/wms_html/geotope/GK-5211-002.pdf", "https://www.kuladig.de/Objektansicht/Drucken/KLD-343692"],
    ),
]

UNSCALED = {"steinerne_rose"}

# Hand-placed annotation points, picked in threejs.html?model=geo:<id>&place=1 (site id -> {annotation number: [x, y, z]}).
MANUAL = {
    "baradla_dragonhead": {1: [-0.4944, 2.1063, -0.1368], 2: [0.4886, 1.1685, -0.5285], 3: [0.9215, 0.1022, -0.1549]},
    "tohonya_niche":      {1: [1.2312, 1.6677, -0.2341], 2: [1.2602, 2.5967, -0.4798], 3: [0.6102, 0.1408, 0.577]},
    "csevi_shelter":      {1: [-1.031, 2.7751, 0.1128], 2: [0.9443, 1.3377, 1.3517], 3: [0.1025, 0.3348, -0.5831]},
    "kisgerecse_wall":    {1: [-6.3416, 3.3535, 1.1962], 2: [7.9169, 12.274, 2.9442], 3: [6.1291, -0.4135, 2.3682]},
    "broadhaven_folds":   {1: [12.5758, -2.8017, 13.3947], 2: [-4.4815, -9.5917, 2.3031], 3: [-7.0302, -24.3553, 7.4285]},
    "lesvos_olympus":     {1: [147.1, 858.6, 820.7], 2: [16.3815, 710.4721, 1016.5121], 3: [-27.3532, 595.8979, 1365.7534]},
    "steinerne_rose":     {1: [-0.004, 0.0082, 0.0005], 2: [-0.0007, 0.0078, 0.0043], 3: [0.0022, 0.006, 0.0038]},
    "teufelstisch":       {1: [4.5515, 3.9398, 7.3962], 2: [2.5031, -1.2845, 6.1589], 3: [2.0289, -4.255, 6.9894]},
    "blauer_stein":       {1: [3.129, 13.5442, -5.4695], 2: [17.9914, 11.1322, -11.2306], 3: [-9.1592, 9.1091, -4.3439]},
}
# Tour viewpoint per point: [dx, dy, dz, distance as share of the model radius], direction from the point to the camera.
# Found with viewer.findView() from the starting view so that the rock does not hide the point (see docs/add-a-geosite.md, step 5).
ANN_VIEWS = {
    "baradla_dragonhead": {1: [0, 0.174, -0.985, 0.9], 2: [0, 0.174, -0.985, 0.9], 3: [0, 0.174, -0.985, 0.9]},
    "tohonya_niche":      {1: [0.966, 0.259, 0, 0.9], 2: [0.966, 0.259, 0, 0.9], 3: [0.966, 0.259, 0, 0.9]},
    "csevi_shelter":      {1: [-0.856, 0.149, 0.494, 0.9], 2: [-0.856, 0.149, 0.494, 0.9], 3: [-0.494, 0.149, 0.856, 0.9]},
    "kisgerecse_wall":    {1: [0, 0.149, 0.989, 0.9], 2: [0, 0.149, 0.989, 0.9], 3: [0, 0.149, 0.989, 0.9]},
    "broadhaven_folds":   {1: [0.492, 0.174, 0.853, 0.9], 2: [0, 0.174, 0.985, 0.9], 3: [0, 0.174, 0.985, 0.9]},
    "lesvos_olympus":     {1: [0, 0.5, 0.866, 0.9], 2: [0, 0.5, 0.866, 0.9], 3: [0, 0.5, 0.866, 0.9]},
    "steinerne_rose":     {1: [0, 0.174, 0.985, 0.9], 2: [0, 0.174, 0.985, 0.9], 3: [0, 0.174, 0.985, 0.9]},
    "teufelstisch":       {1: [0, 0.174, 0.985, 0.9], 2: [0, 0.174, 0.985, 0.9], 3: [0, 0.174, 0.985, 0.9]},
    "blauer_stein":       {1: [0, 0.259, 0.966, 0.9], 2: [0, 0.259, 0.966, 0.9], 3: [0, 0.259, 0.966, 0.9]},
}
# Interpretations that a geologist should confirm (site id -> annotation numbers)
UNCERTAIN = {"broadhaven_folds": {2}}

# Best starting view per model (orbit around the model centre; azimuth 0 = looking along -Z, as in the default view)
VIEWS = {
    "baradla_dragonhead": (180, 10), "tohonya_niche": (90, 15), "csevi_shelter": (300, 5),
    "kisgerecse_wall": (0, 5), "broadhaven_folds": (0, 10), "lesvos_olympus": (0, 30),
    "steinerne_rose": (0, 10), "teufelstisch": (0, 10), "blauer_stein": (0, 15),
}

# Simple filter categories for the catalogue (rock group, geological era)
GROUPS = {
    "baradla_dragonhead": ("Limestone", "Mesozoic"), "tohonya_niche": ("Limestone", "Mesozoic"),
    "csevi_shelter": ("Limestone", "Mesozoic"), "kisgerecse_wall": ("Limestone", "Mesozoic"),
    "broadhaven_folds": ("Sandstone & shale", "Palaeozoic"), "lesvos_olympus": ("Metamorphic", "Palaeozoic–Mesozoic"),
    "steinerne_rose": ("Volcanic", "Palaeozoic"), "teufelstisch": ("Sandstone & shale", "Mesozoic"),
    "blauer_stein": ("Volcanic", "Cenozoic"),
}

PREVIEW = Path(__file__).resolve().parents[3] / "public/models/preview"
PHOTOS = json.loads((Path(__file__).parent / "photos.json").read_text(encoding="utf-8"))
# Hungarian texts of each site (name, texts, tour points, photo captions); the app shows them in its Hungarian version
HUNGARIAN = json.loads((Path(__file__).parent / "hungarian.json").read_text(encoding="utf-8"))


MOBILE = PREVIEW.parent / "mobile"


def preview_info(sid, full_bytes):
    """Smaller versions made by gltf/make_web_models.sh:
    preview (10 % of the geometry, 1024 px textures) is shown first while the main model loads, if clearly smaller;
    mobile (50 % of the geometry, 2048 px textures) replaces the full model on phones and tablets."""
    out = {}
    f = PREVIEW / f"{sid}.glb"
    if f.exists() and f.stat().st_size < 0.4 * full_bytes:
        out.update(preview=f"models/preview/{sid}.glb", preview_size_mb=round(f.stat().st_size / 1e6, 1))
    f = MOBILE / f"{sid}.glb"
    if f.exists() and f.stat().st_size < full_bytes:
        out.update(mobile=f"models/mobile/{sid}.glb", mobile_size_mb=round(f.stat().st_size / 1e6, 1))
    return out


def build(site):
    v = world_vertices(RAW / f"{site['id']}.glb")
    lo, hi = v.min(0), v.max(0); size = hi - lo
    web = WEB / f"{site['id']}.glb"
    anns = []
    for i, (where, title, text) in enumerate(site.pop("annotations"), 1):
        manual = MANUAL.get(site["id"], {}).get(i)
        p = manual if manual is not None else anchor(v, where)
        anns.append(dict(id=i, title=title, text=text, position=[round(float(x), 4) for x in p],
                         **({"view": ANN_VIEWS[site["id"]][i]} if i in ANN_VIEWS.get(site["id"], {}) else {}),
                         position_check=("placed by hand – interpretation to be confirmed by a geologist"
                                         if i in UNCERTAIN.get(site["id"], set()) else "placed by hand")
                         if manual is not None else f"auto-placed ({where}) – adjust in viewer"))
    m = site.pop("model")
    scaled = site["id"] not in UNSCALED
    site.update(
        model=dict(file=f"models/{site['id']}.glb", **m, format="glTF 2.0 binary, Meshopt + WebP",
                   file_size_mb=round(web.stat().st_size / 1e6, 1),
                   **preview_info(site['id'], web.stat().st_size),
                   units="m" if scaled else None,
                   size_m=[round(float(x), 2) for x in size] if scaled else None,
                   measurable=scaled,
                   scale_check="plausible (matches known size of the site)" if scaled else "no real scale in file",
                   up_axis="Y"),
        view=dict(azimuth_deg=VIEWS[site["id"]][0], elevation_deg=VIEWS[site["id"]][1],
                  note="starting camera direction; back sides of some scans are incomplete"),
        annotations=anns,
        photos=PHOTOS.get(site['id'], []),   # openly licensed photos from Wikimedia Commons (photos.json)
        status=dict(texts="checked against the listed sources (not yet reviewed by a geologist)", coordinates="checked (see location note)",
                    updated=str(date.today())),
    )
    site.setdefault("reserve", False)
    if site["id"] in HUNGARIAN:
        site["hu"] = HUNGARIAN[site["id"]]
    return site


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    index = []
    for s in SITES:
        site = build(dict(s))
        (OUT / f"{site['id']}.json").write_text(json.dumps(site, ensure_ascii=False, indent=2), encoding="utf-8")
        index.append({k: site[k] for k in ("id", "name", "country", "region", "location", "site_type", "reserve")}
                     | {"rock": site["geology"]["rock"], "age": site["geology"]["age"],
                        "rock_group": GROUPS[site["id"]][0], "era": GROUPS[site["id"]][1],
                        "model_mb": site["model"]["file_size_mb"],
                        "creator": site["credit"]["author"],
                        "thumbnail": f"images/{site['id']}.jpg"}
                     | ({"hu": {k: site["hu"][k] for k in ("name", "region", "site_type")}
                               | {"rock": site["hu"]["geology"]["rock"], "age": site["hu"]["geology"]["age"]}}
                        if "hu" in site else {}))
        print(f"{site['id']:20s} {site['model']['file_size_mb']:5.1f} MB  units={site['model']['units']}  "
              f"annotations={len(site['annotations'])}")
    (OUT.parent / "sites.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    print("index:", OUT.parent / "sites.json")


if __name__ == "__main__":
    main()
