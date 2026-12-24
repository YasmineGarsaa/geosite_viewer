"""Figures for Chapter 4 (results) from the CSV files in platform_tests/results.

Run:  python make_results_figures.py      -> writing/figures/results/*.png
Series colours: the thesis greens/blues/sand, slightly brighter so they pass the colour-blind checks.
"""
import csv
import statistics as st
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from thesis_style import use_matplotlib, hexc, C

ROOT = Path(__file__).resolve().parents[4]
RES = ROOT / "project" / "platform_tests" / "results"
OUT = ROOT / "writing" / "figures" / "results"
OUT.mkdir(parents=True, exist_ok=True)
GREEN, BLUE, SAND = "#2B7A4B", "#4A86D0", "#B9822F"   # validated: CVD and normal-vision separation pass
INK, GREY, LINE = hexc(C.INK), hexc(C.GREY), hexc(C.LINE)


def rows(name):
    with open(RES / name, encoding="utf-8") as f:
        return list(csv.DictReader(l for l in f if not l.startswith("#")))


def axes_clean(ax):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=LINE, lw=0.6); ax.set_axisbelow(True)


def platforms(csv_name):
    """Loading time per platform and model: median of 3 runs, line = fastest to slowest run."""
    data = rows(csv_name)
    tests = [("three.js", "medium", "Test outcrop, 0.4 M triangles"), ("model-viewer", "medium", None),
             ("three.js", "large", "Test outcrop, 2.2 M triangles"), ("model-viewer", "large", None),
             ("three.js", "rhyolite", "Rhyolite outcrop (real), 1.2 M triangles"), ("model-viewer", "rhyolite", None),
             ("three.js", "points", "Point cloud, 2 M points"), ("Potree", "points", None),
             ("three.js", "lidar", "LiDAR excerpt, 6 M points")]
    col = {"three.js": GREEN, "model-viewer": BLUE, "Potree": SAND}
    fig, ax = plt.subplots(figsize=(6.6, 4.0))
    y, labels, ys = 0, [], []
    for plat, model, group in tests:
        v = [int(r["load_ms"]) / 1000 for r in data if r["platform"] == plat and r["model"] == model]
        if not v:
            continue
        if group:
            y += 0.6
        ax.plot([min(v), max(v)], [y, y], color=col[plat], lw=2, solid_capstyle="round", alpha=.55)
        ax.plot(st.median(v), y, "o", ms=8, color=col[plat], mec="white", mew=1.5)
        ax.text(max(v) + 0.25, y, f"{st.median(v):.1f} s", va="center", fontsize=8.5, color=INK)
        labels.append(f"{group}\n{plat}" if group else plat); ys.append(y)
        y += 1
    ax.set_yticks(ys, [l.split("\n")[-1] for l in labels], fontsize=9)
    for l, yy in zip(labels, ys):
        if "\n" in l:
            ax.text(0, yy - 0.62, l.split("\n")[0], fontsize=8.5, color=GREY, style="italic", transform=ax.get_yaxis_transform(), ha="left")
    ax.invert_yaxis(); ax.set_xlim(0, 13); ax.set_xlabel("Loading time (s): dot = median of 3 runs, line = fastest to slowest run")
    axes_clean(ax)
    fig.savefig(OUT / "fig1_platform_loading.png"); plt.close(fig)


def sizes():
    """Model size per site: original download vs the three web versions."""
    import json
    orig = {"baradla_dragonhead": 26.7, "tohonya_niche": 37.2, "csevi_shelter": 25.8, "kisgerecse_wall": 42.8,
            "broadhaven_folds": 65.2, "lesvos_olympus": 79.3, "steinerne_rose": 31.6, "teufelstisch": 14.4}
    SHORT = {"baradla_dragonhead": "Baradla Cave", "tohonya_niche": "Tohonya Gorge", "csevi_shelter": "Csévi Cliffs",
             "kisgerecse_wall": "Kis-Gerecse", "broadhaven_folds": "Broadhaven", "lesvos_olympus": "Olympus, Lesvos",
             "steinerne_rose": "Steinerne Rose", "teufelstisch": "Teufelstisch"}
    idx = {s["id"]: s for s in json.load(open(ROOT / "project/public/data/sites.json", encoding="utf-8"))}
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    names = []
    for i, sid in enumerate(orig):
        m = json.load(open(ROOT / f"project/public/data/sites/{sid}.json", encoding="utf-8"))["model"]
        vals = [(orig[sid], LINE, "Original download"), (m["file_size_mb"], GREEN, "Full version"),
                (m["mobile_size_mb"], BLUE, "Phone version"), (m["preview_size_mb"], SAND, "Preview")]
        for j, (v, c, lab) in enumerate(vals):
            ax.barh(i + (j - 1.5) * 0.2, v, height=0.18, color=c, label=lab if i == 0 else None)
        ax.text(orig[sid] + 1, i - 0.3, f"{orig[sid]:.0f}", va="center", fontsize=7.5, color=GREY)
        ax.text(m["file_size_mb"] + 1, i - 0.1, f"{m['file_size_mb']:.1f}", va="center", fontsize=7.5, color=INK)
        names.append(SHORT[sid])
    ax.set_yticks(range(len(names)), names, fontsize=8.5); ax.invert_yaxis()
    ax.set_xlabel("File size (MB)")
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    axes_clean(ax)
    fig.savefig(OUT / "fig2_model_sizes.png"); plt.close(fig)


def loading(csv_name):
    """App loading time at three speeds: first view, phone version, full version (median of 8 sites, line = range)."""
    data = rows(csv_name)
    speeds = [("2.5", "2.5 Mbit/s\n(slow mobile)"), ("10", "10 Mbit/s\n(average 4G)"), ("20", "20 Mbit/s\n(good 4G)")]
    series = [("first", "mobile", GREEN, "First view (preview)"), ("main", "mobile", BLUE, "Phone version"),
              ("main", "full", SAND, "Full version (computers)")]
    fig, ax = plt.subplots(figsize=(6.6, 3.4))
    for k, (sp, lab) in enumerate(speeds):
        for j, (kind, ver, c, name) in enumerate(series):
            v = [float(r["first_view_s" if kind == "first" else "main_s"]) for r in data
                 if r["mbit"].rstrip("0").rstrip(".") == sp.rstrip("0").rstrip(".") and r["version"] == ver and r["main_s"] not in ("", "timeout")]
            if not v:
                continue
            y = k + (j - 1) * 0.25
            ax.plot([min(v), max(v)], [y, y], color=c, lw=2, alpha=.55, solid_capstyle="round")
            ax.plot(st.median(v), y, "o", ms=8, color=c, mec="white", mew=1.5, label=name if k == 0 else None)
            ax.text(max(v) + 0.6, y, f"{st.median(v):.1f} s", va="center", fontsize=8, color=INK,
                    bbox=dict(fc="white", ec="none", pad=0.6), zorder=5)
    ax.axvline(5, color=GREY, lw=1, ls=(0, (4, 3)), zorder=1)
    ax.text(5.4, -0.42, "target: model visible within 5 s", fontsize=8, color=GREY, va="center")
    ax.set_yticks(range(3), [l for _, l in speeds], fontsize=8.5); ax.invert_yaxis()
    ax.set_xlabel("Time from opening the page (s): dot = median of 8 sites, line = fastest to slowest site")
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    axes_clean(ax)
    fig.savefig(OUT / "fig3_app_loading.png"); plt.close(fig)


if __name__ == "__main__":
    import sys
    use_matplotlib()
    day = sys.argv[1] if len(sys.argv) > 1 else "2026-12-24"
    platforms(f"platform_bench_{day}.csv")
    sizes()
    if (RES / f"load_times_{day}.csv").exists():
        loading(f"load_times_{day}.csv")
    print("figures in", OUT)
