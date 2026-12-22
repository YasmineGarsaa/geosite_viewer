"""Writes writing/Progress_Summary_Supervisor.docx (Phase 2, Step 12): one page for the supervisor."""
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "working_docs/Progress_Summary_Supervisor.docx"

d = Document()
d.styles["Normal"].font.name = "Calibri"
d.styles["Normal"].font.size = Pt(10.5)
d.styles["Normal"].paragraph_format.space_after = Pt(3)
for s in d.sections:
    s.left_margin = s.right_margin = Cm(2)
    s.top_margin = s.bottom_margin = Cm(1.6)
GREEN = RGBColor(0x2B, 0x6A, 0x4A)


def h(text):
    p = d.add_paragraph()
    r = p.add_run(text); r.bold = True; r.font.size = Pt(12); r.font.color.rgb = GREEN
    p.paragraph_format.space_before = Pt(8)


def b(text, lead=None):
    p = d.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(1)
    if lead:
        p.add_run(lead).bold = True
    p.add_run(text)


t = d.add_paragraph(); r = t.add_run("Thesis progress summary"); r.bold = True; r.font.size = Pt(16); r.font.color.rgb = GREEN
d.add_paragraph("Interactive Web-Based 3D Geoheritage Visualization: Platform Selection and Usability Evaluation")
p = d.add_paragraph(); p.add_run("Garsaa Yasmine · status 17 December 2026").italic = True

h("Done so far")
b(" 10 papers (2014–2024) read and summarised; first draft of the literature review.", "Literature:")
b(" Sketchfab, V3Geo, Potree, model-viewer and three.js tested hands-on with free data (synthetic models, "
  "real photogrammetry, real LiDAR). Chosen: three.js, because it loaded the test models fastest, is free and open "
  "source, works on phones, and is the only option that allows our own guided tours, measuring with a known scale "
  "and geology panels. Sketchfab is easier but limits these features and depends on a company; Potree is only "
  "needed for very large LiDAR point clouds.", "Platform comparison:")
b(" 3 user groups (public, geoscience students, teachers/researchers), 12 user stories, 13 features "
  "and 10 quality targets; tech stack three.js + Leaflet/OpenStreetMap, hosting on GitHub Pages.", "Requirements:")
b(" 8 geosites with openly licensed (CC BY) 3D models: 4 in Hungary (Baradla Cave 'Dragon's Head', Tohonya Gorge, "
  "Csévi Cliffs, Kis-Gerecse) and 4 in Europe (Broadhaven, Lesvos Olympus, Steinerne Rose, Teufelstisch). "
  "Files compressed by 71–83 % (now 4–13 MB) without losing detail.", "Geosites:")
b(" a working first version runs locally: catalogue with filters, map, and a page per site with the 3D model, "
  "a guided tour of numbered points, measuring (only where the scale is known), geology text and data credits. "
  "It works on phones; models load in about 1 s on a laptop.", "Prototype (started early):")
b(" task-based test with think-aloud and the System Usability Scale (SUS), 15–20 participants in the 3 user "
  "groups, planned for March 2027.", "Usability study plan:")

h("Next steps")
b(" photos and checked texts for each site, accessibility, speed test on a real phone.", "January – February:")
b(" put the app online, pilot sessions, recruit participants.", "February:")
b(" usability sessions and analysis; then writing (first full draft by mid-April) and submission in May.", "March – May:")

h("Questions")
b(" Do you agree with three.js as the main platform and with the reasons above, or should I compare other "
  "criteria or platforms?", "Platform choice:")
b(" How would you like to follow my progress: should I send each chapter when it is ready, or a full draft by "
  "an agreed date? How often should we meet or write?", "Feedback:")
b(" Does the faculty require ethics approval for a usability study with adult volunteers (no sensitive data, "
  "anonymous codes, consent form)?", "Ethics:")
b(" Could you suggest teachers or researchers for the third test group (5–6 people)?", "Participants:")
b(" The site texts and annotations are based on published sources but are still drafts. Could you or a colleague "
  "check them briefly, especially the folding and thrust interpretation at Broadhaven?", "Geology check:")
b(" The best Hungarian geosite models on Sketchfab (account 'Foldtan', e.g. Ság-hegy, Ipolytarnóc) cannot be "
  "downloaded. Do you know the owners, or should I ask them for permission?", "Hungarian models:")

p = d.add_paragraph()
p.paragraph_format.space_before = Pt(8)
p.add_run("Documents available on request: literature review draft, platform testing report and comparison matrix, "
          "requirements and tech stack, geosite selection, wireframes, usability study plan.").italic = True

d.save(OUT)
from thesis_style import restyle
restyle(OUT)
print("saved", OUT)
