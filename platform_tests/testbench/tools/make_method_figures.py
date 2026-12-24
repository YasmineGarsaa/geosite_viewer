"""Figures for the methodology chapter -> writing/figures/methodology/ (diagrams with matplotlib, crops of app screenshots)."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from PIL import Image, ImageDraw, ImageFont

from thesis_style import C, hexc, use_matplotlib

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "writing" / "figures" / "methodology"
SHOTS = ROOT / "project" / "platform_tests" / "screenshots"
APP = Path(sys.argv[1]) if len(sys.argv) > 1 else None      # folder with the fresh app screenshots
use_matplotlib()   # same font and colours as all other figures
GREEN, BLUE, GREY, INK = hexc(C.GREEN), hexc(C.BLUE), hexc(C.GREEN_LIGHT), hexc(C.INK)
LIGHTBLUE, MUTED = hexc(C.BLUE_LIGHT), hexc(C.GREY)
OUT.mkdir(parents=True, exist_ok=True)


def box(ax, x, y, w, h, title, lines=(), fc=GREY, ec=GREEN, tc=INK):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.4))
    ax.text(x + w / 2, y + h - 0.17, title, ha="center", va="top", fontsize=9.5, weight="bold", color=tc)
    ax.text(x + w / 2, y + h - 0.2 - 0.27 * (title.count("\n") + 1), "\n".join(lines), ha="center", va="top", fontsize=8, color=INK, linespacing=1.35)


def arrow(ax, x1, y1, x2, y2):
    ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.5))


def canvas(w, h):
    fig, ax = plt.subplots(figsize=(w, h), dpi=300)
    ax.set_xlim(0, w); ax.set_ylim(0, h); ax.axis("off")
    return fig, ax


# Figure 1 – research design (phases)
def research_design():
    fig, ax = canvas(10, 2.5)
    steps = [("Literature", ["10 core papers", "+ method sources"]),
             ("Platform tests", ["5 platforms,", "same test models"]),
             ("Requirements", ["3 user groups,", "13 features"]),
             ("Data", ["8 geosites: models,", "texts, points"]),
             ("Prototype", ["three.js web app", "+ speed tests"]),
             ("Usability study", ["online: 5 tasks,", "SUS questionnaire"])]
    w, gap = 1.38, 0.3
    for i, (t, l) in enumerate(steps):
        x = 0.05 + i * (w + gap)
        box(ax, x, 0.6, w, 1.45, f"{i + 1}\n{t}", l, fc=LIGHTBLUE if i == 5 else GREY, ec=BLUE if i == 5 else GREEN)
        if i: arrow(ax, x - gap + 0.03, 1.32, x - 0.03, 1.32)
    for i, t in [(0, "Oct–Dec 2026"), (4, "Dec 2026 – Feb 2027"), (5, "March 2027")]:
        ax.text(0.05 + i * (w + gap) + w / 2, 0.35, t, fontsize=8, color=MUTED, ha="center")
    fig.savefig(OUT / "fig1_research_design.png", bbox_inches="tight"); plt.close(fig)


# Figure 4 – data preparation pipeline
def pipeline():
    fig, ax = canvas(10, 3.9)
    ax.set_ylim(-0.12, 3.95)   # room for the lowest box, so it is not cut off
    box(ax, 0.05, 1.75, 1.8, 1.4, "Sketchfab", ["3D model (.glb)", "CC BY licence", "author, method"])
    box(ax, 2.35, 1.75, 2.0, 1.4, "glTF-Transform", ["Meshopt geometry", "WebP textures", "simplify (mobile,", "preview)"])
    vers = [("full", ["computers, 4096 px", "3.8–13 MB"]), ("mobile", ["phones, 2048 px,", "½ triangles, 1.6–5.9 MB"]),
            ("preview", ["shown first, 1024 px,", "10 %, 0.4–1.7 MB"])]
    for i, (t, l) in enumerate(vers):
        y = 2.85 - i * 1.15
        box(ax, 4.95, y, 2.3, 1.0, t, l, fc="#ffffff")
        arrow(ax, 4.37, 2.45, 4.93, y + 0.5)
        arrow(ax, 7.27, y + 0.5, 7.98, 2.1)
    box(ax, 2.35, 0.0, 2.0, 1.25, "Site file (JSON)", ["texts, geology, location,", "3 points, start view,", "credit"], fc="#ffffff")
    box(ax, 8.0, 1.45, 1.9, 1.3, "Web app", ["chooses the", "version by device"], fc=LIGHTBLUE, ec=BLUE)
    arrow(ax, 1.87, 2.45, 2.33, 2.45)
    ax.annotate("", (8.4, 1.43), (4.37, 0.3), arrowprops=dict(arrowstyle="-|>", color=GREEN, lw=1.5, connectionstyle="angle,angleA=0,angleB=90,rad=0"))
    ax.text(0.05, 0.95, "Research: OpenStreetMap,\nWikipedia, park leaflets,\nWikimedia Commons", fontsize=7.5, color=MUTED, va="top")
    arrow(ax, 1.65, 0.62, 2.33, 0.62)
    fig.savefig(OUT / "fig4_data_pipeline.png", bbox_inches="tight"); plt.close(fig)


# Figure 7 – usability session
def session():
    fig, ax = canvas(10, 1.9)
    steps = [("Welcome", ["consent form", "~3 min"]), ("Background", ["short questions", "~2 min"]),
             ("Practice", ["think aloud", "~2 min"]), ("8 tasks", ["think aloud,", "observed, ~15 min"]),
             ("Questionnaires", ["SUS, learning,", "open, ~5 min"]), ("End", ["questions", "~3 min"])]
    w, gap = 1.4, 0.28
    for i, (t, l) in enumerate(steps):
        x = 0.05 + i * (w + gap)
        box(ax, x, 0.25, w, 1.25, t, l, fc=LIGHTBLUE if i == 3 else GREY, ec=BLUE if i == 3 else GREEN)
        if i: arrow(ax, x - gap + 0.02, 0.87, x - 0.02, 0.87)
    fig.savefig(OUT / "fig7_usability_session.png", bbox_inches="tight"); plt.close(fig)


HQ = SHOTS / "hq"   # sharp screenshots (device scale 2–3), taken with tools/shoot.mjs


def label(img, text, size=40):
    d = ImageDraw.Draw(img)
    try: f = ImageFont.truetype("calibrib.ttf", size)
    except OSError: f = ImageFont.load_default()
    w = d.textlength(text, font=f)
    d.rounded_rectangle((16, 16, 16 + w + 28, 16 + size + 20), radius=10, fill=GREEN)
    d.text((30, 24), text, font=f, fill="white")
    return img


def platforms():
    names = [("platform_sketchfab.jpg", "Sketchfab"), ("platform_potree.jpg", "Potree"),
             ("platform_modelviewer.jpg", "model-viewer"), ("platform_v3geo.jpg", "V3Geo"), ("platform_threejs.jpg", "three.js")]
    W, H, g = 1200, 560, 16
    ims = [label(Image.open(HQ / f).convert("RGB").resize((W, H), Image.LANCZOS), n) for f, n in names]
    m = Image.new("RGB", (2 * W + g, 3 * H + 2 * g), "white")
    for i, im in enumerate(ims):
        m.paste(im, ((i % 2) * (W + g), (i // 2) * (H + g)))
    m.save(OUT / "fig2_platforms.jpg", quality=92)


def app_shots():
    for src, out in [("app_map.jpg", "fig3_map.jpg"), ("app_site_tour.jpg", "fig6b_site_tour.jpg"),
                     ("app_measure.jpg", "fig6c_measure.jpg"), ("app_annotations.jpg", "fig5_annotations.jpg"),
                     ("study_phone.jpg", "fig7_study_page.jpg")]:
        Image.open(HQ / src).save(OUT / out, quality=92)
    phones = [Image.open(HQ / f"phone_{n}.jpg") for n in ("site", "catalogue", "open")]
    g = 60
    m = Image.new("RGB", (sum(p.width for p in phones) + 2 * g, phones[0].height), "white")
    x = 0
    for p in phones:
        m.paste(p, (x, 0)); x += p.width + g
    m.save(OUT / "fig6d_phone.jpg", quality=92)
    # field use: Hungarian version on a phone + printable sign with QR code
    ph, sign = Image.open(HQ / "hu_phone_site.jpg"), Image.open(HQ / "hu_sign.jpg")
    sign = sign.resize((round(sign.width * ph.height * 0.62 / sign.height), round(ph.height * 0.62)), Image.LANCZOS)
    m = Image.new("RGB", (ph.width + g + sign.width, ph.height), "white")
    m.paste(ph, (0, 0)); m.paste(sign, (ph.width + g, (ph.height - sign.height) // 2))
    m.save(OUT / "fig6e_field.jpg", quality=92)


if __name__ == "__main__":
    research_design(); pipeline(); platforms(); app_shots()
    print(sorted(p.name for p in OUT.iterdir()))
