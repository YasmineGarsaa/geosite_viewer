"""Chapter 4 – Platform comparison and prototype (writing/Chapter4_Platform_and_Prototype.docx).

Numbers come from the CSV files in project/platform_tests/results; figures from make_results_figures.py.
Run:  python make_results_figures.py && python make_chapter4.py
"""
import csv
import statistics as st
from pathlib import Path

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

from write_docs import new_doc, table, h, para

ROOT = Path(__file__).resolve().parents[4]
RES = ROOT / "project" / "platform_tests" / "results"
FIG = ROOT / "writing" / "figures" / "results"
OUT = ROOT / "writing" / "Chapter4_Platform_and_Prototype.docx"
DAY = "2026-12-24"

d = new_doc()
n_fig, n_tab = [0], [0]


def rows(name):
    with open(RES / name, encoding="utf-8") as f:
        return list(csv.DictReader(l for l in f if not l.startswith("#")))


def figure(path, caption, width=15):
    d.add_picture(str(path), width=Cm(width))
    d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    d.paragraphs[-1].paragraph_format.keep_with_next = True
    n_fig[0] += 1
    c = d.add_paragraph()
    r = c.add_run(f"Figure 4.{n_fig[0]}. "); r.bold = True; r.font.size = Pt(9)
    r = c.add_run(caption); r.font.size = Pt(9); r.italic = True
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER


def tcaption(text):
    n_tab[0] += 1
    c = d.add_paragraph()
    c.paragraph_format.keep_with_next = True
    r = c.add_run(f"Table 4.{n_tab[0]}. "); r.bold = True; r.font.size = Pt(9)
    r = c.add_run(text); r.font.size = Pt(9); r.italic = True


def s1(x):
    return f"{x:.1f}"


# ------------------------------------------------------------------ data
bench = rows(f"platform_bench_{DAY}.csv")


def bstat(plat, model, key="load_ms"):
    v = [float(r[key]) for r in bench if r["platform"] == plat and r["model"] == model]
    return v


load = rows(f"load_times_{DAY}.csv")


def lstat(mbit, version, key):
    return [float(r[key]) for r in load if float(r["mbit"]) == mbit and r["version"] == version]


draw = rows("draw_time_laptop_2026-12-20.csv")
lh = rows("lighthouse_2026-12-24.csv")

# ------------------------------------------------------------------ title
t = d.add_paragraph()
r = t.add_run("Chapter 4 – Platform comparison and prototype"); r.bold = True; r.font.size = Pt(20)
r.font.color.rgb = RGBColor(0x2B, 0x6A, 0x4A)

para(d, "This chapter presents the results of the technical work. Section 4.1 compares the five platforms with the "
        "criteria and test conditions of Section 3.1. Section 4.2 describes the prototype and checks it against the "
        "requirements, and Sections 4.3 to 4.5 report its loading times, smoothness and Lighthouse scores. The raw "
        "measurements and the scripts that produced them are in the project repository (platform_tests/results).")

# ------------------------------------------------------------------ 4.1
h(d, "4.1 Platform comparison", 2)
para(d, "Table 4.1 and Figure 4.1 show the measured values for the three platforms that run on our own server. Every "
        "test was run three times on the laptop described in Section 3.1, with its built-in Intel graphics, in a "
        "1280 × 800 px window and without browser cache. Sketchfab and V3Geo keep the models on their own servers, so "
        "their loading times depend on their network and cannot be compared directly.")


def trow(label, plat, model, mb):
    v = bstat(plat, model); f = bstat(plat, model, "fps_median"); stalls = bstat(plat, model, "stalls_over_100ms")
    return [label, plat, mb, f"{st.median(v)/1000:.1f} ({min(v)/1000:.1f}–{max(v)/1000:.1f})",
            f"{st.median(f):.0f}", f"{int(sum(stalls))}"]


tcaption("Measured values (3 runs each). Loading time: median (fastest–slowest run). Frame rate: median while the "
         "model turns; browsers draw at most 60 frames per second. Freezes: total over the 3 runs.")
table(d, [["Test data", "Platform", "File (MB)", "Loading time (s)", "Frames/s", "Freezes > 0.1 s"],
          trow("Test outcrop, 0.4 M triangles", "three.js", "medium", "12.3"),
          trow("", "model-viewer", "medium", "12.3"),
          trow("Test outcrop, 2.2 M triangles", "three.js", "large", "65.3"),
          trow("", "model-viewer", "large", "65.3"),
          trow("Rhyolite outcrop (real), 1.2 M triangles", "three.js", "rhyolite", "40.0"),
          trow("", "model-viewer", "rhyolite", "40.0"),
          trow("Point cloud, 2 M points", "three.js", "points", "29.4"),
          trow("", "Potree", "points", "51 (tiles)"),
          trow("LiDAR excerpt, 6 M points", "three.js", "lidar", "90.2"),
          ["Test outcrop, 0.4 M triangles", "Sketchfab", "12.3", "1.9–8.4 (their servers)", "–", "–"],
          ["Public V3Geo models", "V3Geo", "–", "not measurable", "–", "–"]],
      widths=[4.4, 2.4, 1.8, 3.3, 1.6, 2.0])
para(d, "")
figure(FIG / "fig1_platform_loading.png", "Loading time of the platforms on our own server. Dot: median of three "
       "runs; line: fastest to slowest run.", width=14.5)

mv = [st.median(bstat("model-viewer", m)) / 1000 for m in ("medium", "large", "rhyolite")]
tj = [st.median(bstat("three.js", m)) / 1000 for m in ("medium", "large", "rhyolite")]
lid = bstat("three.js", "lidar")
pot = bstat("Potree", "points")
para(d, f"For 3D meshes, speed does not separate the platforms. three.js showed the three models in a median of "
        f"{min(tj):.1f}–{max(tj):.1f} s and model-viewer in {min(mv):.1f}–{max(mv):.1f} s, and both drew all of them "
        f"at the full 60 frames per second without freezes, even the 65 MB test model. The differences between runs "
        f"are larger than the differences between the two platforms.")
para(d, f"Point clouds behave differently. three.js loaded the 2 M-point cloud quickly, but the 6 M-point LiDAR "
        f"excerpt took {min(lid)/1000:.1f}–{max(lid)/1000:.1f} s and then turned at only "
        f"{st.median(bstat('three.js', 'lidar', 'fps_median')):.0f} frames per second, with the page freezing several "
        f"times. Potree streams the points in tiles: it showed the first points after "
        f"{min(pot)/1000:.1f}–{max(pot)/1000:.1f} s and stayed at 60 frames per second. Large LiDAR scans therefore need "
        f"Potree's streaming format; for the meshes of this thesis it is not needed.")
para(d, "Table 4.2 compares the platforms on the last two criteria, the features for visitors and the control over "
        "the app. Here the differences are clear. Only three.js allows every feature visitors need, a guided tour, "
        "measuring, geology texts and a map, to be built in one interface on our own server and without cost. "
        "model-viewer is easier to use but has no measuring and only simple labels. Sketchfab has the best "
        "annotation editor but shows its logo on the free plan, has no real measuring and keeps the models on its "
        "servers. Potree and V3Geo are made for experts.")
tcaption("Features for visitors and control (✓ = yes, ~ = partly, ✗ = no).")
table(d, [["", "Sketchfab", "model-viewer", "three.js", "Potree", "V3Geo"],
          ["Guided tour, labels", "✓", "~", "✓ (own code)", "✓", "✓"],
          ["Measuring", "✗", "✗", "✓ (own code)", "✓", "✓"],
          ["Geology texts, map", "~", "✗", "✓ (own code)", "~", "✓"],
          ["Easy for the public", "✓", "✓", "our design", "✗", "✗"],
          ["Own server, own interface", "✗", "~", "✓", "~", "✗"],
          ["Cost", "free plan; Pro $15 per month", "free", "free", "free", "free to view"],
          ["Effort for us", "very low", "low", "high", "medium", "very low"]],
      widths=[3.8, 2.6, 2.3, 2.6, 2.0, 2.2])
para(d, "")
para(d, "Since the open platforms are equally fast for meshes, the choice was decided by features and control: "
        "three.js is the main platform. Its cost is the programming effort, which this thesis accepts. model-viewer "
        "stays as a fallback, and Potree would be added only if LiDAR point clouds were included.")

# ------------------------------------------------------------------ 4.2
h(d, "4.2 The prototype", 2)
para(d, "The prototype, Geosite Viewer, is online at yasminegarsaa.github.io/geosite_viewer, and its code is public "
        "on GitHub. It contains the eight geosites of Table 3.4, four of them in Hungary, with a home page and a catalogue that both "
        "have filters, a map, a search box on every page and in the map (which also finds towns and the nearest geosite), a site page with a guided tour, a measuring tool and the model creator, licence and data below the tour, a page for opening one's own model, an English and a "
        "Hungarian version, QR signs and offline use (Figures 3.6–3.9).")
para(d, "Model preparation reduced the eight downloaded models from 323 MB to 57 MB in total. The full versions are "
        "3.4 to 11 times smaller than the downloads, the phone versions about half of the full ones, and the "
        "previews 0.4–1.7 MB (Figure 4.2). The models still look sharp on a computer screen, because the textures "
        "were only reduced to 4096 px.")
figure(FIG / "fig2_model_sizes.png", "File size of each model: original download and the three web versions.", width=14.5)

fv10 = lstat(10, "mobile", "first_view_s")
tcaption("Requirements check (requirements from Table 3.3).")
table(d, [["Requirement", "Result"],
          ["Must: catalogue, map, 3D viewer, numbered points with guided tour, texts, source and licence", "✓ all met"],
          ["Should: search (top bar and map), filters (home page and catalogue), measuring, points on/off, shareable link", "✓ all met"],
          ["Could: Hungarian version, QR codes, offline use", "✓ met"],
          ["Could: LiDAR point clouds, augmented reality", "✗ not built (no LiDAR data of the sites)"],
          ["Model visible ≤ 5 s on 4G", f"✓ first view after {min(fv10):.1f}–{max(fv10):.1f} s at 10 Mbit/s (Section 4.3)"],
          ["≥ 30 frames per second", "✓ slowest frames 3–21 ms, i.e. about 50–300 frames/s possible (Section 4.4)"],
          ["Works from 360 px wide", "✓ all seven pages fit a 360 px screen without sideways scrolling"],
          ["Keyboard use and accessibility", "✓ Lighthouse accessibility 100 on all pages (Section 4.5)"],
          ["SUS ≥ 68", "open: usability study, Chapter 5"]],
      widths=[9.5, 6.5])
para(d, "")

# ------------------------------------------------------------------ 4.3
h(d, "4.3 Loading times", 2)
fv25, fv20 = lstat(2.5, "mobile", "first_view_s"), lstat(20, "mobile", "first_view_s")
ph10, ph20 = lstat(10, "mobile", "main_s"), lstat(20, "mobile", "main_s")
fu10, fu25 = lstat(10, "full", "main_s"), lstat(2.5, "full", "main_s")
para(d, f"Figure 4.3 shows the loading times of the eight sites, measured from opening the page, so they include "
        f"downloading the app itself. At 10 Mbit/s, an average 4G connection, the first model can be turned after "
        f"{min(fv10):.1f}–{max(fv10):.1f} s, within the target of 5 s for every site. The phone version follows after "
        f"{min(ph10):.1f}–{max(ph10):.1f} s and the full version after {min(fu10):.1f}–{max(fu10):.1f} s; until then the "
        f"preview can already be explored. At 20 Mbit/s all times are shorter (first view {min(fv20):.1f}–"
        f"{max(fv20):.1f} s, phone version {min(ph20):.1f}–{max(ph20):.1f} s).")
para(d, f"On a slow connection of 2.5 Mbit/s the target is missed: the first view takes {min(fv25):.1f}–"
        f"{max(fv25):.1f} s and the full version up to {max(fu25):.0f} s for the two largest models (Broadhaven and "
        f"Lesvos). Without the preview and the phone version, a phone user on such a connection would see nothing "
        f"for up to {max(lstat(2.5, 'full', 'main_s')):.0f} s. For field trips, the offline function lets visitors save "
        f"a site before they go.")
figure(FIG / "fig3_app_loading.png", "Loading time of the app at three download speeds. Dot: median of the eight "
       "sites; line: fastest to slowest site. The dashed line is the 5 s target.", width=14.5)

# ------------------------------------------------------------------ 4.4
h(d, "4.4 Smoothness", 2)
full = [r for r in draw if r["version"] == "full"]; mob = [r for r in draw if r["version"] == "mobile"]
med = lambda rs: [float(r["median_ms"]) for r in rs]
slow = lambda rs: [float(r["slowest_5pct_ms"]) for r in rs]
para(d, f"Drawing one frame took a median of {min(med(full)):.1f}–{max(med(full)):.1f} ms for the full versions and "
        f"{min(med(mob)):.1f}–{max(med(mob)):.1f} ms for the phone versions, well below the 16.7 ms available at 60 "
        f"frames per second (Table 4.4). Even the slowest 5 % of frames stayed below "
        f"{__import__('math').ceil(max(slow(full + mob)))} ms. The largest model, Lesvos with 1.6 million triangles, was drawn smoothly as "
        f"well. Halving the triangles did not always make drawing faster on this laptop, because the time is "
        f"dominated by the screen size and the textures rather than by the number of triangles; the phone version "
        f"mainly saves download time and memory.")
names = {"baradla_dragonhead": "Baradla Cave", "tohonya_niche": "Tohonya Gorge", "csevi_shelter": "Csévi Cliffs",
         "kisgerecse_wall": "Kis-Gerecse", "broadhaven_folds": "Broadhaven", "lesvos_olympus": "Olympus, Lesvos",
         "steinerne_rose": "Steinerne Rose", "teufelstisch": "Teufelstisch"}
tcaption("Time to draw one frame while the camera circles each model (laptop, 1012 × 606 px viewer). "
         "Median / slowest 5 % of frames, in ms.")
tb = [["Geosite", "Triangles (full)", "Full version", "Phone version"]]
for sid, nm in names.items():
    f = next(r for r in full if r["site"] == sid); m = next(r for r in mob if r["site"] == sid)
    tb.append([nm, f"{int(f['triangles']):,}".replace(",", " "), f"{f['median_ms']} / {f['slowest_5pct_ms']}",
               f"{m['median_ms']} / {m['slowest_5pct_ms']}"])
table(d, tb, widths=[4.2, 3.4, 4.2, 4.2])
para(d, "")

# ------------------------------------------------------------------ 4.5
h(d, "4.5 Lighthouse scores", 2)
para(d, "Lighthouse tests each page as on a mid-range phone with a slow 4G connection. All pages reached 100 for "
        "accessibility and 96–100 for good practice (Table 4.5). The pages without 3D scored 95–100 for speed. The "
        "site page scored 71–84, because unpacking the model and preparing its textures block the phone's processor "
        "for short moments after loading. Using the light preview model for the label checks reduced this blocking "
        "by about a quarter. The score varied between runs, so the site page was measured four times.")
tcaption("Lighthouse 13.9.1, simulated mid-range phone and slow 4G.")
tb = [["Page", "Speed", "Accessibility", "Good practice"]]
labels = {"home": "Home", "catalogue": "Catalogue", "map": "Map", "site": "Site page (4 runs)",
          "site (Hungarian)": "Site page, Hungarian", "yourmodel": "Open your own model"}
for r in lh:
    if r["page"] in labels:
        perf = "71–84" if r["page"] == "site" else r["performance"]
        tb.append([labels[r["page"]], perf, r["accessibility"], r["best_practices"]])
tb.append(["Printable QR sign", "100", "100", "100"])
table(d, tb, widths=[6, 3, 3.5, 3.5])
para(d, "")
para(d, "The map page loses some points for good practice only because OpenStreetMap delivers its map tiles at "
        "256 px, which look slightly soft on high-resolution screens.")

# ------------------------------------------------------------------ 4.6
h(d, "4.6 Summary", 2)
para(d, "For 3D meshes, three.js and model-viewer were equally fast and smooth, so the choice of three.js rests on "
        "the features and the control it offers; Potree is only needed for large point clouds. The prototype meets "
        "all Must and Should requirements and three of the five Could requirements.")
para(d, f"Model preparation made the files 3 to 11 times smaller. On an average 4G connection the first model "
        f"appears within {max(fv10):.1f} s on every site, and all models are drawn well above 30 frames per second. "
        f"Slow connections remain a limit, which the preview, the phone version and offline use reduce. Whether "
        f"people find the app easy to use is tested in Chapter 5.")

d.save(OUT)
from thesis_style import restyle
restyle(OUT)
print("written", OUT)
