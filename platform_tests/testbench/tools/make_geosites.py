"""Phase 2 Step 9: geosite shortlist -> thesis/working_docs/Geosite_Selection.docx"""
import docx
from docx.enum.section import WD_ORIENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

OUT = "C:/Users/Yasmine/Desktop/thesis/working_docs/Geosite_Selection.docx"
DARK, GREY, GREEN = "2B6A4A", "F2F2F2", "DCEFE3"
d = docx.Document()
d.styles["Normal"].font.name = "Calibri"; d.styles["Normal"].font.size = Pt(10.5)
s = d.sections[0]; s.orientation = WD_ORIENT.LANDSCAPE; s.page_width, s.page_height = s.page_height, s.page_width
s.left_margin = s.right_margin = Cm(1.8); s.top_margin = s.bottom_margin = Cm(1.6)


def shade(c, col):
    e = OxmlElement("w:shd"); e.set(qn("w:val"), "clear"); e.set(qn("w:color"), "auto"); e.set(qn("w:fill"), col)
    c._tc.get_or_add_tcPr().append(e)


def table(rows, widths, size=9, fills=None):
    t = d.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = t.cell(i, j); c.width = Cm(widths[j]); c.text = ""
            r = c.paragraphs[0].add_run(str(v)); r.font.size = Pt(size)
            if i == 0: r.bold = True; r.font.color.rgb = RGBColor(255, 255, 255); shade(c, DARK)
            elif fills and fills.get(i): shade(c, fills[i])
            elif j == 0: r.bold = True; shade(c, GREY)
    d.add_paragraph()


def h(t, l=1):
    p = d.add_heading(t, l)
    for r in p.runs: r.font.color.rgb = RGBColor(0x2B, 0x6A, 0x4A)


def p(t, italic=False, lead=None, size=None):
    x = d.add_paragraph()
    if lead: x.add_run(lead).bold = True
    r = x.add_run(t); r.italic = italic
    if size: r.font.size = Pt(size)


def bullet(t, lead=None):
    x = d.add_paragraph(style="List Bullet")
    if lead: x.add_run(lead).bold = True
    x.add_run(t)


t = d.add_paragraph(); r = t.add_run("Geosite Selection — Shortlist"); r.bold = True; r.font.size = Pt(20)
r.font.color.rgb = RGBColor(0x2B, 0x6A, 0x4A)
p("Phase 2 · Step 9 · December 2026 · focus: Hungary first, then Europe", italic=True)

h("Selection rules")
bullet("Real geological feature (not buildings or landscapes with houses), in Hungary or elsewhere in Europe.")
bullet("Open licence that allows reuse in the app: CC BY preferred (only credit the author needed).")
bullet("Downloadable 3D file from a trustworthy uploader; size manageable after compression (≤ 50 MB, requirement N3).")
bullet("Together, the sites should show different rock types and stories (cave, limestone, volcanic, folding, sandstone).")

h("Shortlist (8 sites + 1 reserve)")
H = ["#", "Geosite", "Country / area", "What visitors see", "Rock / age*", "Author (Sketchfab)", "Licence", "Size (triangles)"]
rows = [H,
    ["1", "Baradla Cave – 'Dragon's Head' dripstone", "Hungary – Aggtelek Karst (UNESCO World Heritage)",
     "Dripstone shaped like a dragon's head", "Triassic limestone; calcite dripstone", "Országos Barlangnyilvántartás (national cave registry)", "CC BY", "0.62 M"],
    ["2", "Tohonya Gorge rock niche", "Hungary – Aggtelek Karst",
     "Rock niche in a karst gorge", "Triassic limestone, karst erosion", "Országos Barlangnyilvántartás", "CC BY", "0.87 M"],
    ["3", "Csévi Cliffs rock shelter", "Hungary – Pilis Mountains",
     "Rock shelter under a limestone cliff", "Late Triassic limestone, weathering", "Ariadne Karst and Cave Research Association", "CC BY", "0.53 M"],
    ["4", "Kis-Gerecse limestone wall", "Hungary – Gerecse Mountains",
     "Layered limestone cliff face", "Bedded limestone, Late Triassic–Early Jurassic", "Nagyteso", "CC BY", "0.32 M"],
    ["5", "Broadhaven folds", "United Kingdom – Pembrokeshire, Wales",
     "Folded and thrusted rock layers on a beach", "Sandstone, siltstone, shale; Late Carboniferous (~310 Ma)", "e.RocK", "CC BY", "0.91 M"],
    ["6", "Olympus tectonic window", "Greece – Lesvos UNESCO Global Geopark",
     "Older rocks exposed through younger thrust sheets", "Metamorphic rocks (schist, marble) below ophiolite", "Lesvos Museum (Natural History Museum of the Lesvos Petrified Forest)", "CC BY", "1.59 M"],
    ["7", "Steinerne Rose pillow lava", "Germany – Thuringia",
     "Pillow-shaped bodies from lava erupted under water", "Picrite pillow lava, Middle Devonian (~390 Ma)", "outcropwizard", "CC BY", "0.49 M"],
    ["8", "Teufelstisch ('Devil's Table')", "Germany – Palatinate Forest",
     "Table-shaped sandstone rock shaped by erosion", "Early Triassic sandstone (~250 Ma)", "outcropwizard", "CC BY", "0.26 M"],
    ["R", "Blauer Stein basalt columns", "Germany – Windeck",
     "Hexagonal basalt columns", "Basalt, ~25 Ma", "outcropwizard", "CC BY", "0.93 M"],
]
table(rows, [0.7, 4.2, 4.3, 4.4, 3.6, 4.0, 1.4, 1.8], size=8.5, fills={i: GREEN for i in range(1, 5)})
p("Green = Hungarian sites.  * Rock and age checked against the sources listed in each site file (December 2026); "
  "still to be confirmed in geological literature. All models are downloadable on Sketchfab.",
  italic=True, size=8.5)

h("Why this mix works")
bullet(" four Hungarian sites from two protected karst areas and two mountain ranges, two of them from an official "
       "national register, which gives the app a clear Hungarian core.", "Hungary first:")
bullet(" a UNESCO World Heritage cave, a UNESCO Global Geopark, one of the Geological Society's '100 Great Geosites' "
       "(Broadhaven) and protected natural monuments in Germany.",
       "Recognised geoheritage:")
bullet(" karst and caves, sedimentary layers, folding, volcanic rocks, erosion landforms – good for the catalogue "
       "filters (F7) and for different guided tours.", "Variety:")
bullet(" all models are 0.3–1.6 M triangles, similar to what loaded in 0.2–0.7 s in our tests.", "Size:")

h("Problems found and how to handle them")
bullet(" the best Hungarian geosite models (e.g. Ság-hegy, the Ipolytarnóc footprint surface, Vadálló-kövek) are on "
       "Sketchfab under the account 'Foldtan', but cannot be downloaded. Option: write to the account owner and ask "
       "for permission – only if you decide to.", "Top Hungarian sites not downloadable:")
bullet(" 12 Bakony–Balaton geosites were modelled in 3D for a web platform (Hajdú & Pál, 2024), but the models were "
       "not found as downloadable files.", "Bakony–Balaton Geopark:")
bullet(" models named 'Tihany' and 'Badacsony' turned out to be drone surveys of houses and a building site – rejected.",
       "False matches:")
bullet(" Sketchfab files rarely state their scale. The cave-registry models were made with a phone LiDAR scanning app "
       "(Scaniverse), so they are in real metres; after download 8 of 9 models had a plausible real size (requirement N7).", "Scale:")
bullet(" the Kis-Gerecse model has climbing routes drawn on its texture; fine for a demo, less clean for geology.",
       "Kis-Gerecse:")


h("Downloaded and compressed models (17 December 2026)")
p("All 9 models were downloaded as GLB files with 4k textures and checked. They were then compressed with "
  "glTF-Transform 4.5 (free): Meshopt geometry compression + WebP textures (max 4096 px). The shape is not "
  "simplified, so no detail is lost; textures and geometry looked the same as the originals.", size=9.5)
table([["Model", "Real size (w × h × d)", "Scale", "File size: original → web", "Download on 4G*"],
    ["Baradla 'Dragon's Head'", "1.9 × 2.3 × 1.4 m", "✓ metres", "26.7 → 4.4 MB", "11 s → 2 s"],
    ["Tohonya rock niche", "5.0 × 3.4 × 4.6 m", "✓ metres", "37.2 → 7.8 MB", "15 s → 3 s"],
    ["Csévi Cliffs shelter", "4.8 × 3.4 × 5.3 m", "✓ metres", "25.8 → 4.9 MB", "10 s → 2 s"],
    ["Kis-Gerecse wall", "40 × 20 × 22 m", "✓ metres", "42.8 → 8.8 MB", "17 s → 4 s"],
    ["Broadhaven folds", "75 × 60 × 104 m", "✓ metres", "65.2 → 12.3 MB", "26 s → 5 s"],
    ["Lesvos Olympus window", "1.9 × 1.0 × 2.3 km", "✓ metres (relief matches Mt Olympus)", "79.3 → 13.1 MB", "32 s → 5 s"],
    ["Steinerne Rose", "2 cm (!)", "✗ no real scale – measuring off", "31.6 → 8.4 MB", "13 s → 3 s"],
    ["Teufelstisch", "18 × 18 × 26 m", "✓ metres", "14.4 → 4.2 MB", "6 s → 2 s"],
    ["Blauer Stein (reserve)", "68 × 47 × 45 m", "✓ metres", "47.6 → 9.5 MB", "19 s → 4 s"],
], [4.4, 4.0, 6.0, 4.4, 3.2], size=8.5)
p("✓ metres = the size matches what is known about the site (the files do not state their scale). "
  "* Calculated for 20 Mbit/s, not measured.", italic=True, size=8.5)
bullet(" files are 71–83 % smaller (now 4–13 MB, limit 50 MB, N3). The largest model downloads in about 5 s "
       "instead of 32 s on 4G, which meets N1. On this computer all models load in about 1 s, compressed or not.", "Result:")
bullet(" frame rate still to be measured with the browser window in front.", "Open:")

h("After the selection")
bullet("One data file per site was written (texts, geology, location, credit, 3 annotations placed by hand).")
bullet("Locations and texts were checked on 18 December 2026 against OpenStreetMap, Wikipedia, Wikimedia Commons and "
       "the listed sources. Five pins moved by 2–4.5 km (Baradla, Csévi, Kis-Gerecse, Steinerne Rose, Blauer Stein), "
       "four by under 1.5 km (Tohonya, Broadhaven, Lesvos, Teufelstisch). Kis-Gerecse rock age corrected from 'Jurassic' to 'Late Triassic–"
       "Early Jurassic'.")
bullet("Still to do: a geologist should confirm the Broadhaven 'thrust fault' annotation and the exact rock unit of the "
       "Kis-Gerecse wall.")

h("References")
p("Hajdú, E., & Pál, M. (2024). What do people think about 3D geosite models? EGU General Assembly 2024. "
  "https://doi.org/10.5194/egusphere-egu24-1370", size=9)
p("3D models: see the credits on each site page and the Zotero library (tag '3D model').", size=9, italic=True)
d.save(OUT); print("written", OUT)
from thesis_style import restyle
restyle(OUT)
