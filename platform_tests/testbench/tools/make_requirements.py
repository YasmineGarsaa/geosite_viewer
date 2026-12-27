"""Phase 2, Steps 7-8: users, user stories, requirements, tech stack -> thesis/working_docs/Requirements_and_Tech_Stack.docx"""
import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

OUT = "C:/Users/Yasmine/Desktop/thesis/working_docs/Requirements_and_Tech_Stack.docx"
DARK, GREY = "2B6A4A", "F2F2F2"

d = docx.Document()
d.styles["Normal"].font.name = "Calibri"
d.styles["Normal"].font.size = Pt(10.5)
for s in d.sections:
    s.left_margin = s.right_margin = Cm(2); s.top_margin = s.bottom_margin = Cm(1.8)


def shade(cell, colour):
    sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), colour)
    cell._tc.get_or_add_tcPr().append(sh)


def table(rows, widths, size=9.5):
    t = d.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.width = Cm(widths[j]); c.text = ""
            r = c.paragraphs[0].add_run(str(val)); r.font.size = Pt(size)
            if i == 0:
                r.bold = True; r.font.color.rgb = RGBColor(255, 255, 255); shade(c, DARK)
            elif j == 0:
                r.bold = True; shade(c, GREY)
    d.add_paragraph()


def h(text, lvl=1):
    p = d.add_heading(text, lvl)
    for r in p.runs: r.font.color.rgb = RGBColor(0x2B, 0x6A, 0x4A)


def p(text, italic=False, lead=None):
    para = d.add_paragraph()
    if lead: para.add_run(lead).bold = True
    para.add_run(text).italic = italic


def bullet(text, lead=None):
    para = d.add_paragraph(style="List Bullet")
    if lead: para.add_run(lead).bold = True
    para.add_run(text)


t = d.add_paragraph(); r = t.add_run("Users, Requirements and Tech Stack"); r.bold = True; r.font.size = Pt(20)
r.font.color.rgb = RGBColor(0x2B, 0x6A, 0x4A)
p("Phase 2 · Steps 7–8 · December 2026", italic=True)

# ---------------------------------------------------------------- 1 users
h("1. Who the app is for")
table([
    ["User group", "Who they are", "What they mainly want", "Priority"],
    ["Geotourists & general public", "Visitors of geoparks, people curious about rocks and landscapes; no geology training",
     "See the site, understand in simple words why it is special, find it on a map", "Main"],
    ["Geoscience students", "BSc/MSc students in geology or geography",
     "Look at outcrops up close, read the geology, measure sizes, prepare for field trips", "Main"],
    ["Researchers & teachers", "Lecturers, geoheritage experts",
     "Show sites in class, check data source, scale and licence, share a link", "Secondary"],
], [3.6, 4.6, 6.0, 2.0])
p("The app is designed first for non-specialists: if a geotourist can use it, students and researchers can too. "
  "Extra expert features (measuring, data details) are available but kept out of the way.", italic=True)

# ---------------------------------------------------------------- 2 stories
h("2. User stories")
p("Format: As a [user], I want to [do something] so that [reason].", italic=True)
stories = {
    "Geotourist / public": [
        ("T1", "find geosites on a map", "I can see which ones are near me or my trip."),
        ("T2", "rotate and zoom a 3D model with my finger or mouse", "I can see the rock formation from all sides."),
        ("T3", "follow a short guided tour of labelled points", "I understand what is interesting without knowing geology."),
        ("T4", "read a short, simple description and see photos", "I know why the site is protected and worth visiting."),
        ("T5", "use the app on my phone", "I can use it on site or while travelling."),
    ],
    "Geoscience student": [
        ("S1", "browse and filter sites by rock type, age or country", "I can find examples for a course topic."),
        ("S2", "measure distances and heights on the model", "I can estimate layer thickness or cliff height."),
        ("S3", "see the geological information (rock type, age, formation process)", "I can link the model to theory."),
        ("S4", "switch labels on and off", "I can test myself before looking at the answers."),
    ],
    "Researcher / teacher": [
        ("R1", "see where the data comes from, its licence and its scale", "I know whether I can trust and reuse it."),
        ("R2", "share a direct link to a site or a viewpoint", "I can use it in class or in a paper."),
        ("R3", "view large models without long waiting", "I can show them live in a lecture."),
    ],
}
for group, items in stories.items():
    h(group, 2)
    for sid, want, why in items:
        bullet(f"As a {group.split(' /')[0].lower()}, I want to {want} so that {why}", f"{sid}  ")

# ---------------------------------------------------------------- 3 functional
h("3. Functional requirements (what the app must do)")
p("MoSCoW priorities: Must = needed for the prototype · Should = important, built if time allows · "
  "Could = nice extra · Won't = not in this thesis.", italic=True)
table([
    ["ID", "Requirement", "From", "Priority"],
    ["F1", "Geosite catalogue: list/grid of all sites with picture, name, country, rock type", "S1", "Must"],
    ["F2", "Map view with a marker per site; click opens the site page", "T1", "Must"],
    ["F3", "3D viewer on each site page: rotate, zoom, pan, reset view; works with mouse and touch", "T2, T5", "Must"],
    ["F4", "Annotations: numbered labels on the model with a short text; next/previous as a guided tour", "T3, S4", "Must"],
    ["F5", "Site information panel: simple description + geology (rock type, age, process) + photos", "T4, S3", "Must"],
    ["F6", "Data information: source, author, licence, date, scale known yes/no", "R1", "Must"],
    ["F7", "Search from the top bar of every page and inside the map (name, place, country, rock type, age, model creator; on the map also city names, with the nearest geosite) and filter the catalogue by country, rock type and age, on the home page and the catalogue, with the number of matching sites", "S1", "Should"],
    ["F8", "Measuring tool (distance, height) – only shown when the model's scale is known", "S2", "Should"],
    ["F9", "Labels on/off switch", "S4", "Should"],
    ["F10", "Shareable link to a site (and to a saved viewpoint)", "R2", "Should"],
    ["F11", "Point-cloud sites (LiDAR) through Potree", "R3", "Could"],
    ["F12", "AR view on phones (model-viewer)", "T5", "Could"],
    ["F14", "Hungarian version of the whole app (menu button; site texts and tour translated)", "Supervisor", "Could"],
    ["F15", "QR code and printable sign for each site (opens the model on a phone)", "Supervisor", "Could"],
    ["F16", "Offline use: opened pages and models stay on the device; a site can be saved in advance", "Supervisor", "Could"],
    ["F13", "User accounts, uploading models, comments", "–", "Won't"],
], [1.2, 10.4, 1.8, 2.2])

# ---------------------------------------------------------------- 4 non-functional
h("4. Non-functional requirements (how well it must work)")
table([
    ["ID", "Requirement", "Target / how to check", "Based on"],
    ["N1", "Speed", "Site page usable in ≤ 3 s on a laptop; 3D model visible in ≤ 5 s on a phone (4G)",
     "Tests: 0.2–0.7 s for 0.4–2 M triangles on a laptop"],
    ["N2", "Smooth movement", "≥ 30 frames/s while rotating, no freezes > 0.5 s",
     "Tests: raw 6 M-point clouds froze the page for 12 s"],
    ["N3", "Model size", "Each 3D model ≤ 50 MB after compression; textures ≤ 4096 px",
     "GitHub Pages file limits; test models 12–65 MB uncompressed"],
    ["N4", "Mobile", "Works on phone screens from 360 px wide; touch gestures", "User story T5"],
    ["N5", "Ease of use", "SUS score ≥ 68 (above average) in the usability study; first-time users complete core tasks without help",
     "Standard SUS benchmark"],
    ["N6", "Accessibility", "Text alternative for each model, keyboard navigation, readable contrast (WCAG 2.2 AA basics)",
     "Public audience"],
    ["N7", "Correct scale", "Every model records its scale/units; measuring is disabled when unknown",
     "Tests: unscaled outcrop measured 34 m instead of ~5 m"],
    ["N8", "Legal data use", "Only openly licensed models; licence and author shown on every site page",
     "Free open data decision"],
    ["N9", "Cost & sustainability", "No paid services; open-source tools; code public on GitHub",
     "Student project, long-term access"],
    ["N10", "Browsers", "Current Chrome, Firefox, Edge, Safari (desktop and mobile)", "Public audience"],
], [1.2, 3.2, 6.6, 5.0])

# ---------------------------------------------------------------- 5 tech stack
h("5. Tech stack")
table([
    ["Part", "Choice", "Why", "Fallback"],
    ["3D viewer", "three.js", "Fastest in tests; full control over labels, guided tour, measuring and geology panel; free (MIT)",
     "model-viewer (simpler, no measuring)"],
    ["Point clouds", "Potree (only if a LiDAR site is included)", "Streams billions of points smoothly",
     "Leave LiDAR out"],
    ["Map", "Leaflet + OpenStreetMap", "Free, light, simple, works well on phones", "MapLibre GL"],
    ["Website", "Plain HTML, CSS, JavaScript + Vite (build tool)", "No heavy framework to learn; fast to build", "Plain files without Vite"],
    ["Site data", "One JSON file per geosite (text, geology, coordinates, licence, scale, annotations)",
     "No database or server needed; easy to edit", "–"],
    ["Model preparation", "glTF/GLB, compressed with glTF-Transform (Meshopt + WebP textures). Three versions per model: full (4096 px), phone (2048 px, half the triangles), preview (1024 px, 10 %)", "Meets N1 and N3; phones load the lighter version", "Blender export"],
    ["Hosting", "GitHub Pages", "Free, linked to the existing repository, HTTPS", "Netlify (free)"],
    ["Testing", "Chrome DevTools, Lighthouse, our benchmark pages, the app's test view (?timing=1: load times and frame rate); phone test on a real device", "Checks N1, N2, N4, N6", "–"],
], [2.8, 4.4, 5.6, 3.2])

h("6. Status (24 December 2026)")
bullet(" geosites (Geosite_Selection.docx), wireframes (Wireframes.docx) and the usability study plan "
       "(Usability_Study_Plan.docx) are done.", "Steps 9–11:")
bullet(" the app is online on GitHub Pages with all Must and Should features. Not started: point clouds (F11) and AR (F12); "
       "uploading (F13) stays out of scope – users can open their own model locally instead. F10 is complete: a "
       "copied link keeps the exact view after the model was turned. F14–F16 (Hungarian version, QR signs, offline "
       "use) were added after the supervisor's feedback.", "App:")
bullet(" first view 0.5–1.6 s and phone version 2–7 s at 10 Mbit/s (lab test); Lighthouse site page "
       "73–86/100, other pages 92–100/100.", "N1 Speed:")
bullet(" 2–10 ms per frame on a laptop for every model (limit for 60 frames/s: 16.7 ms).",
       "N2 Smooth movement:")
bullet(" Lighthouse accessibility 100/100 on all page types; keyboard use and screen-reader texts added.",
       "N6 Accessibility:")
bullet(" tested in Chrome (Edge uses the same engine).", "N10 Browsers:")
d.save(OUT)
from thesis_style import restyle
restyle(OUT)
print("written", OUT)
