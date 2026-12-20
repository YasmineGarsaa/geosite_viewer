"""Figures 1–3 of the literature review -> writing/figures/literature/ (same palette as the app and the other figures).
No titles inside the pictures: the captions are in the document."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from thesis_style import C, WRITING, hexc, use_matplotlib

OUT = WRITING / "figures" / "literature"
OUT.mkdir(parents=True, exist_ok=True)
use_matplotlib()
G, B, GL, INK, GREY = hexc(C.GREEN), hexc(C.BLUE), hexc(C.GREEN_LIGHT), hexc(C.INK), hexc(C.GREY)


# Figure 1 – timeline of the key studies (2014–2026)
def timeline():
    studies = [  # year (with small offsets so labels do not overlap), label, topic, above?, level
        (2014.0, "Martin et al.\n(2014)", "2D web maps", True, 1),
        (2020.0, "Nesbit et al.\n(2020)", "platform comparison", False, 1),
        (2020.7, "Pasquaré Mariotto\n& Bonali (2021)", "3D virtual geosites", True, 1),
        (2021.3, "Bond & Cawood\n(2021)", "virtual outcrops\nin teaching", False, 2),
        (2021.8, "Pasquaré Mariotto\net al. (2021)", "3D geosites + web GIS", True, 2),
        (2022.0, "Buckley et al.\n(2022)", "V3Geo repository", False, 1),
        (2023.0, "Cocal-Smith\net al. (2023)", "3D specimens\n+ story maps", True, 1),
        (2023.6, "Pasquaré Mariotto\net al. (2023)", "review: 3D, VR, AR", False, 2),
        (2024.2, "Hajdú & Pál\n(2024)", "usability of\n3D geosites", True, 2),
        (2026.0, "Apopei\n(2026)", "museum visitors\nuse own phones", False, 1),
    ]
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.set_xlim(2013.2, 2026.9); ax.set_ylim(-2.6, 2.6); ax.axis("off")
    ax.annotate("", (2026.8, 0), (2013.3, 0), arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.6))
    for y in range(2014, 2027, 2):
        ax.text(y, -0.3, str(y), ha="center", va="top", fontsize=8.5, color=GREY)
        ax.plot([y, y], [-0.07, 0.07], color=GREY, lw=1)
    for x, name, topic, up, lvl in studies:
        s = 1 if up else -1
        y = s * (0.75 + 0.95 * (lvl - 1))
        ax.plot([x, x], [0, y], color=G, lw=1.2)
        ax.plot(x, 0, "o", color=G, ms=7, zorder=3)
        ax.text(x, y + s * 0.08, name, ha="center", va="bottom" if up else "top", fontsize=8, weight="bold", color=INK,
                bbox=dict(boxstyle="round,pad=0.25", fc=GL, ec="none"))
        ax.text(x, y + s * 0.62, topic, ha="center", va="bottom" if up else "top", fontsize=7.3, style="italic", color=GREY)
    fig.savefig(OUT / "fig1_timeline.png"); plt.close(fig)


# Figure 2 – platforms: ease of use for visitors vs. own features, and where the prototype ends up
def platforms():
    pts = {  # x = ease of use for visitors, y = freedom to build own features (0–10, qualitative)
        "Sketchfab": (8.6, 3.0, "ready to use,\ncompany platform"),
        "model-viewer": (7.0, 4.2, "simple viewer,\nno measuring"),
        "V3Geo": (3.6, 2.3, "archive for\nresearchers"),
        "Potree": (2.6, 5.6, "point clouds,\nexpert interface"),
        "three.js": (1.8, 9.0, "programming library,\nno ready interface"),
    }
    fig, ax = plt.subplots(figsize=(7.2, 5.0))
    ax.set_xlim(0, 10.3); ax.set_ylim(0, 10.3)
    ax.add_patch(FancyBboxPatch((6.3, 6.6), 3.7, 3.4, boxstyle="round,pad=0,rounding_size=0.25",
                                fc=GL, ec=G, lw=1.2, ls="--"))
    ax.text(8.15, 9.75, "aim of this thesis", ha="center", va="top", fontsize=8.5, style="italic", color=G)
    for name, (x, y, note) in pts.items():
        col = hexc(C.PLATFORM[name])
        ax.plot(x, y, "o", ms=11, color=col, zorder=3)
        ax.text(x + 0.3, y + 0.12, name, fontsize=9.5, weight="bold", color=col, va="bottom")
        ax.text(x + 0.3, y - 0.05, note, fontsize=7.5, color=GREY, va="top", linespacing=1.15)
    # the prototype: three.js plus the interface built in this thesis
    px, py = 7.9, 8.5
    ax.annotate("", (px - 0.3, py), (2.2, 9.0), arrowprops=dict(arrowstyle="-|>", color=G, lw=1.8,
                                                                connectionstyle="arc3,rad=-0.12"))
    ax.text(4.8, 9.55, "own interface added:\nguided tour, measuring, map, texts", ha="center", fontsize=7.8, color=G)
    ax.plot(px, py, "*", ms=19, color=G, zorder=4, mec="white", mew=0.8)
    ax.text(px, py - 0.45, "Geosite Viewer\n(this thesis, built\nwith three.js)", ha="center", va="top", fontsize=8.5,
            weight="bold", color=G, linespacing=1.15)
    ax.set_xticks([0.6, 9.7], ["low", "high"]); ax.set_yticks([0.6, 9.7], ["low", "high"])
    ax.tick_params(length=0)
    ax.set_xlabel("Ease of use for visitors"); ax.set_ylabel("Freedom to build own features")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.savefig(OUT / "fig2_platforms.png"); plt.close(fig)


# Figure 3 – how SUS scores are read
def sus_scale():
    bands = [(0, 25, "F", "not acceptable"), (25, 52, "D", "poor"), (52, 68, "C", "OK"),
             (68, 80.3, "B", "good"), (80.3, 90, "A", "excellent"), (90, 100, "A+", "best imaginable")]
    cols = ["#E3D2B3", "#D3B887", hexc(C.SAND), "#7E9B78", "#4C8064", G]
    fig, ax = plt.subplots(figsize=(10, 1.9))
    ax.set_xlim(0, 100); ax.set_ylim(-0.9, 1.5); ax.axis("off")
    for (a, b, grade, word), col in zip(bands, cols):
        ax.add_patch(plt.Rectangle((a, 0), b - a, 0.8, fc=col, ec="white", lw=2))
        dark = col in ("#4C8064", G, "#7E9B78")
        ax.text((a + b) / 2, 0.4, grade, ha="center", va="center", fontsize=12, weight="bold", color="white" if dark else INK)
        ax.text((a + b) / 2, 0.95, word, ha="center", va="bottom", fontsize=8.5, color=INK)
        ax.text((a + b) / 2, -0.12, f"{a:g}–{b:g}", ha="center", va="top", fontsize=8, color=GREY)
    ax.plot([68, 68], [-0.55, 1.35], color=B, lw=1.8, ls="--")
    ax.text(68, -0.6, "average (68) – target of this study", ha="center", va="top", fontsize=8, color=B, style="italic")
    fig.savefig(OUT / "fig3_sus_scale.png"); plt.close(fig)


if __name__ == "__main__":
    timeline(); platforms(); sus_scale()
    print("figures written to", OUT)
