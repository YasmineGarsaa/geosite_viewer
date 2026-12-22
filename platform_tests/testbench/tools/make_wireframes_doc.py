"""Writes working_docs/Wireframes.docx (Step 10) from the screenshots in project/docs/wireframes/screens."""
from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt
from docx.enum.section import WD_ORIENT

ROOT = Path(__file__).resolve().parents[4]          # thesis/
SHOTS = ROOT / "project/docs/wireframes/screens"
OUT = ROOT / "working_docs/Wireframes.docx"

doc = Document()
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
sec = doc.sections[0]
sec.orientation = WD_ORIENT.LANDSCAPE
sec.page_width, sec.page_height = sec.page_height, sec.page_width
for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, m, Cm(1.8))
W = sec.page_width - sec.left_margin - sec.right_margin


def para(text, bold_lead=None):
    p = doc.add_paragraph()
    if bold_lead:
        p.add_run(bold_lead).bold = True
    p.add_run(text)
    return p


def bullets(items):
    for it in items:
        doc.add_paragraph(it, style="List Bullet")


def shot(name, caption, width=None):
    doc.add_picture(str(SHOTS / name), width=width or W)
    c = doc.add_paragraph(caption); c.runs[0].italic = True; c.runs[0].font.size = Pt(9)


doc.add_heading("Wireframes – Geosite Viewer", 0)
para("Step 10 of Phase 2 · 17 December 2026 · low-fidelity (grey boxes, no final colours or images)")

doc.add_heading("What and why", 1)
para("Wireframes show where things go on each screen before any real design or coding. "
     "They were built as one clickable HTML page that already reads the real site data "
     "(public/data/sites.json and the 9 site files), so every name, text and annotation shown is real. "
     "Red italic notes on each screen link the elements to the requirements (F1–F13).")
bullets([
    "Open: project/docs/wireframes/index.html (desktop) and phone.html (four phone frames side by side), served from the project folder.",
    "Four screens: Home, Geosites (catalogue), Map, Site page. Plus a simple About page.",
    "Navigation: top menu on desktop, ☰ menu on phone. Every screen leads to a site page in at most two clicks.",
])

doc.add_heading("Screen overview", 1)
t = doc.add_table(rows=1, cols=4); t.style = "Light Grid Accent 1"
for c, h in zip(t.rows[0].cells, ["Screen", "Purpose", "Main elements", "Requirements"]):
    c.text = h
rows = [
    ("Home", "Say what the app is and where to start",
     "Rotating 3D model, short title text, 'Browse geosites' and 'Open map' buttons, Hungarian sites first, 'How it works' in 4 steps", "F1, F2"),
    ("Geosites", "Find a site in a list",
     "Search box, filters (country, rock type, age), cards with photo, name, country, site type and rock", "F1, F7"),
    ("Map", "Find a site by place",
     "OpenStreetMap map (Leaflet), one pin per site, Hungary in a different colour, popup with photo and 'Open 3D model'", "F2"),
    ("Site page", "Explore one geosite",
     "3D viewer at the stored starting view, numbered points 1–3, guided tour (Previous/Next), tools (reset, labels on/off, measure, full screen, share), tabs About / Geology / Data & licence", "F3–F6, F8–F10"),
]
for r in rows:
    cells = t.add_row().cells
    for c, v in zip(cells, r):
        c.text = v

doc.add_heading("Desktop", 1)
shot("desktop_home.jpg", "Figure 1 – Home: title box over the featured 3D model; Hungarian sites first.")
shot("desktop_catalogue.jpg", "Figure 2 – Geosites: search and three filters above the 8 site cards (the reserve site is hidden).")
shot("desktop_map.jpg", "Figure 3 – Map: pins placed by real coordinates; popup opens the site page.")
shot("desktop_site.jpg", "Figure 4 – Site page: viewer with numbered points and guided tour on the left, information tabs on the right.")

doc.add_heading("Phone", 1)
para("On a phone everything is in one column. Three changes were needed (found while making the wireframes):")
bullets([
    "Home: the title box goes below the 3D model instead of on top of it.",
    "Map: the popup becomes a bottom sheet across the full width, so it does not cover the pins.",
    "Site page: the guided-tour box moves under the viewer, so it does not hide the model and the numbered points.",
])
shot("phone_home_catalogue_site.jpg", "Figure 5 – Phone: Home, Geosites (cards as rows) and Site page (tour box below the viewer).")
shot("phone_map_site_noscale.jpg", "Figure 6 – Phone: Map with bottom sheet; Steinerne Rose with the measure tool greyed out (model has no real scale).")

doc.add_heading("Design decisions", 1)
bullets([
    "The 3D model is the largest element on the site page; text is beside it (desktop) or below it (phone).",
    "Annotations are numbered circles; the guided tour walks through them in order. Labels can be switched off.",
    "The measure tool is only active when the model has a real scale (8 of 9 sites); otherwise it is greyed out with a tooltip.",
    "Each model opens at its stored starting view, so users see the best side first (some scans have incomplete back sides).",
    "Licence, author and data method are always one tab away (CC BY requires credit).",
    "Few buttons, large touch targets (about 40 px), one accent colour for everything clickable.",
])

doc.add_heading("What happened next", 1)
bullets([
    "The first app version (17 December) follows these layouts. One change: the home page shows a picture of the "
    "featured model instead of a rotating 3D model, so the first page loads fast.",
    "Still to do: show the app to 2–3 people for quick feedback before the usability study.",
])

OUT.parent.mkdir(exist_ok=True)
doc.save(OUT)
from thesis_style import restyle
restyle(OUT)
print("saved", OUT)
