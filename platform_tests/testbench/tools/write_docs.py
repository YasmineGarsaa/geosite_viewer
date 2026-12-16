import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

from pathlib import Path
# thesis folder = 4 levels up: thesis/project/platform_tests/testbench/tools
ROOT = str(Path(__file__).resolve().parents[4]).replace("\\", "/") + "/"

# --------------------------------------------------------------- matrix
M = {
 "Supported 3D formats": [
  "50+ upload formats incl. OBJ, FBX, glTF/GLB, PLY, STL [D]",
  "glTF/GLB only (+ USDZ for iOS AR) [T][D]",
  "glTF/GLB, OBJ, FBX, PLY, STL, PCD and more via loaders [T][D]",
  "Own octree format, EPT, COPC; LAS/LAZ must be converted first (our 2 M-point LAS: 4 s). Public EPT/COPC data (e.g. USGS) loads directly from the cloud [T]",
  "Tiled textured meshes, processed by V3Geo from contributor data [D]"],
 "Point cloud support": [
  "Yes, as PLY (with vertex colours) or ASCII; colour problems reported with LAS; no level-of-detail streaming for very large clouds [D – developer guidelines, community]",
  "No [D]",
  "Yes (PLY/PCD) but no level-of-detail: synthetic 2 M points → 73 fps (Potree 145) and 0.5 s freeze; REAL 6 M-point Grand Canyon LiDAR → 11–23 s to load, page frozen up to 12.5 s, ~0.8 GB memory peak [T]",
  "Yes – core purpose. Our 2 M-point outcrop: first points 0.4 s, no freeze, 145 fps. REAL 22.4-billion-point Grand Canyon LiDAR streamed from AWS without any conversion: first points after 0.9–2.6 s, ~1 M points on screen [T]",
  "No – meshes only [D – verify]"],
 "Free / Paid": [
  "Free: 10 upload credits/month (checked on a Basic account: resets monthly; downloadable models use no credit) [T], 100 MB per model, public only. Pro $15/month, Premium $79/month (billed yearly) [D]",
  "Free, open source [T]", "Free, open source [T]", "Free, open source [T]",
  "Free to view; models added by submission to V3Geo [D]"],
 "API limits": [
  "Viewer API (JavaScript) on all plans; Data API v3 – free account includes a personal API token [T]; rate limits not published [D]",
  "None – runs entirely in your page [T]", "None – runs entirely in your page [T]",
  "None – runs entirely in your page [T]",
  "No public API; iframe embed only [T]"],
 "Annotation tools": [
  "Built-in editor, no code: double-click to place, title + Markdown text + saved camera view; arrows step through them as a guided tour. Limit 10 per model (free), 20 (Pro), 50 (Premium) [T][D]",
  "Hotspots as HTML elements – 1 line each, styled with CSS [T]",
  "Must be coded; done in test with CSS2DRenderer labels [T]",
  "Built-in annotations [T – examples]",
  "'Interpretations' tab for geological interpretations [T]"],
 "Measurement tools": [
  "Not in the standard viewer or embeds. Only an experimental 'Labs' tool built on the Viewer API, and its distances have no units [T]",
  "None built-in; possible with custom JavaScript [D]",
  "Must be coded; click-to-measure built in ~25 lines – measured 27.6 m cliff (Δh 25.7 m) [T]",
  "Richest: distance, area, angle, height, point coordinates, volume, elevation profile, clipping [T]",
  "Distance tool (m), XYZ readout, vertical exaggeration [T]"],
 "Metadata support": [
  "Title, description, tags, category, licence; no geoscience schema [T]",
  "None shown; must be built around the viewer [T]",
  "Custom; test read metadata stored in the glTF file and showed it in a panel. Real downloaded model had NO units/scale stored – measured 34 m for a ~5 m outcrop [T]",
  "Point attributes (classification, intensity); little descriptive metadata [D]",
  "Strongest: category, subcategory, geological age, model size, smallest visible feature, coordinates, licence, citation [T]"],
 "Georeferencing": [
  "None [T]", "None [D]",
  "None built-in; possible with custom coordinate transforms [D]",
  "Yes – projected coordinates shown on screen [T]",
  "Yes – latitude/longitude per model, map-based search [T]"],
 "Mobile performance": [
  "Our uploaded 391k-triangle outcrop, embedded via Viewer API: ready after 8.4 s (first load), 1.9–4.5 s afterwards [T, desktop]. AR/VR modes [D]. Phone test pending [P]",
  "Desktop: refresh-rate cap (144 fps) with 391k and 2.16M triangles [T]. Built for mobile + AR [D]. Phone test pending [P]",
  "Desktop: refresh-rate cap (144 fps) with 391k and 2.16M triangles once warm [T]. Phone test pending [P]",
  "Desktop: 145 fps (display cap) with the 2 M-point outcrop [T]. Desktop-oriented UI. Phone test pending [P]",
  "Streams tiles; test model appeared after ~10–20 s on desktop [T]. Phone test pending [P]"],
 "Accessibility": [
  "Limited; not documented [D – verify]",
  "Best: alt text, keyboard and screen-reader support built in [D]",
  "None built-in – everything must be implemented [D]",
  "Poor: icon-only toolbar without labels [T]",
  "Poor: expert terminology, no guidance for newcomers [T]"],
 "Hosting (cloud / self-hosted)": [
  "Cloud only [T]", "Self-hosted (static files) or CDN [T]", "Self-hosted [T]",
  "Self-hosted; data must be preprocessed AND the web server must support HTTP Range requests (Python's basic server does not) [T]",
  "Cloud only; public models can be embedded with an iframe [T]"],
 "Terms of use / License": [
  "Proprietary service; each model has a creator-chosen licence. Logo/header removal only on Premium [D]",
  "Apache-2.0 [T]", "MIT [T]", "BSD-2-Clause [T]",
  "Proprietary platform; models under Creative Commons (e.g. CC BY-NC) [T]"],
 "Technical skill required": [
  "None – upload (our 12 MB model processed in ~20 s; first attempt failed with 'Unexpected upload error') and use the editor [T]",
  "Low – HTML only; test page 32 lines [T]",
  "High – JavaScript; test page 118 lines [T]",
  "Medium – run converter, configure viewer, Range-capable server; outside its own folder the sidebar texts broke (path setup needed) [T]",
  "None for viewing/embedding [T]"],
 "Long-term sustainability": [
  "Commercial; sold by Epic Games to KitBash (Aug 2026) – second ownership change in 5 years, pricing risk [D]",
  "Maintained by Google; v4.4.0 [T]",
  "Very active; release r187, very large community [T]",
  "Last viewer release 1.8.2 (Dec 2023), repo still active (Nov 2026), 828 open issues; converter 2.1.5 (Sep 2026) [T]",
  "Academic project (VOG Group); 428 public models [T]; depends on research funding"],
 "Overall assessment": [
  "Best visual quality, zero effort, big geology community (e.g. university teaching outcrops). But cloud lock-in, branding, public-only on free tier, no measurement or georeferencing → good for prototypes and as a benchmark, not as the core of the thesis app.",
  "Easiest option with the best mobile, AR and accessibility support. Limited to one model per view, no point clouds, no measurement → good fallback / simple pages.",
  "Most flexible: every needed feature (labels, measurement, metadata, link to map) was built in the test. More development work and accessibility must be added by hand → recommended primary choice.",
  "Unbeatable for point clouds and measurement, but the interface is for specialists and data needs conversion → only if supervisor's data is LiDAR/point cloud, ideally behind a simplified interface.",
  "Best geoscience metadata and tools, but aimed at researchers, cannot be self-hosted or customised → confirms the thesis gap; borrow its metadata fields and map-based search."],
}

d = docx.Document(ROOT + "writing/Platform_Comparison_Matrix.docx")
t = d.tables[0]
for row in t.rows[1:]:
    vals = M[row.cells[0].text.strip()]
    for cell, v in zip(row.cells[1:], vals):
        cell.text = ""
        r = cell.paragraphs[0].add_run(v)
        r.font.size = Pt(8)
d.paragraphs[1].text = ("Filled on 16 Dec 2026 after hands-on tests (see writing/Platform_Testing_Report.docx). "
                        "[T] = tested hands-on, [D] = official documentation/website, [P] = pending, verify = to double-check.")
d.save(ROOT + "writing/Platform_Comparison_Matrix.docx")
print("matrix filled")

# --------------------------------------------------------------- report
r = docx.Document()
st = r.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
for s in r.sections:
    s.left_margin = s.right_margin = Cm(2.2)

def h(text, lvl=1): r.add_heading(text, lvl)
def p(text, bold_lead=None):
    para = r.add_paragraph()
    if bold_lead:
        para.add_run(bold_lead).bold = True
    para.add_run(text)
    return para
def bullet(text, bold_lead=None):
    para = r.add_paragraph(style="List Bullet")
    if bold_lead:
        para.add_run(bold_lead).bold = True
    para.add_run(text)
def table(rows, widths=None, header=True):
    tb = r.add_table(rows=len(rows), cols=len(rows[0]))
    tb.style = "Light Grid Accent 1"
    for i, row in enumerate(rows):
        for j, v in enumerate(row):
            c = tb.cell(i, j); c.text = str(v)
            for run in c.paragraphs[0].runs:
                run.font.size = Pt(9); run.bold = (i == 0 and header)
    r.add_paragraph()
def img(path, caption, w=15):
    r.add_picture(ROOT + "project/platform_tests/screenshots/" + path, width=Cm(w))
    c = r.add_paragraph(caption); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.runs[0].italic = True; c.runs[0].font.size = Pt(9)

r.add_heading("Platform Testing Report – 3D Geosite Viewers", 0)
p("16 December 2026 · Phase 1, step 4 (hands-on platform study)")

h("1. Purpose")
p("The five candidate platforms (Sketchfab, Google model-viewer, three.js, Potree, V3Geo) were tested hands-on to fill "
  "the comparison matrix with evidence instead of documentation only. Self-hostable libraries were loaded with the same "
  "test model and measured with identical code; the two cloud platforms (Sketchfab, V3Geo) were evaluated with public "
  "geology models, because uploading requires an account.")

h("2. Test setup")
h("2.1 Test model", 2)
p("No real model from the supervisor was available yet, so a synthetic stand-in was generated "
  "(project/platform_tests/testbench/tools/make_outcrop.py): a 100 m × 60 m scene with a flat foreground, scree slope, a 28 m cliff "
  "with dipping sedimentary strata (sandstone, shale, limestone, mudstone) and a vegetated plateau. It reproduces the "
  "typical structure of a photogrammetric outcrop model (textured triangle mesh) and of a LiDAR survey (coloured points).")
table([
  ["File", "Content", "Size"],
  ["outcrop_medium.glb", "391,426 triangles, 2048 px texture", "12.3 MB"],
  ["outcrop_large.glb", "2,155,802 triangles, 4096 px texture", "65.3 MB"],
  ["outcrop_points.ply / .las", "1,960,000 coloured points (LAS with projected coordinates)", "29.4 / 66.6 MB"],
])
p("For comparison, the real Sketchfab outcrop examined (Fingal Head, University of Queensland) has 435.8k triangles, "
  "so the medium model is representative of a typical published outcrop model.")
h("2.2 Environment and method", 2)
bullet("Windows 11 laptop, Chrome 158, 144 Hz display, local web server (localhost).")
bullet("Libraries installed locally with npm: three.js r187 (MIT), model-viewer 4.4.0 (Apache-2.0); Potree 1.8.2 and PotreeConverter 2.1.5 (BSD-2) from their GitHub releases.")
bullet("A shared script (bench.js) records load time, JavaScript memory, the freeze while the GPU receives the data, "
       "and the median frame rate over 8 s of automatic camera rotation. A runner page (runner.html) repeats each test 3 times.")
bullet("Median frame rate was used instead of average because the browser periodically throttled the window during "
       "automated testing (1 s pauses seen on every platform) – these pauses come from the test environment, not the libraries. "
       "Runs with throttling (run 3 of the final round) were excluded; the table shows the two clean runs.")
bullet("Files were served by a small server with HTTP Range support (tools/range_server.py). A first round with Python's "
       "basic server gave much slower, misleading load times for large files and could not serve Potree at all.")

h("3. Benchmark results (self-hosted libraries)")
table([
  ["Test", "Load time", "JS memory", "Median fps", "Page freeze after load"],
  ["model-viewer · medium mesh", "0.24–0.25 s", "65–95 MB", "145 (cap)", "0.05–0.08 s"],
  ["model-viewer · large mesh", "0.65–0.70 s", "~173 MB", "145 (cap)", "0.07 s"],
  ["three.js · medium mesh", "0.22–0.49 s", "86–94 MB", "145 (cap)", "0.04–0.08 s"],
  ["three.js · large mesh", "0.64–0.69 s", "232–318 MB", "145 (cap)", "0.10 s"],
  ["three.js · 2 M points (PLY, no LOD)", "0.74–0.76 s", "65–289 MB", "73", "0.53–0.54 s"],
  ["Potree · 2 M points (octree, LOD)", "0.39–0.42 s (first points)", "~132 MB", "145 (cap)", "0.01 s"],
  ["Sketchfab · medium mesh (uploaded, embedded via Viewer API, served from the internet)", "8.4 s first load, then 1.9–4.5 s", "–", "not measurable (cross-origin iframe)", "–"],
])
p("Interpretation: ", None)
bullet("On a desktop GPU, both mesh viewers render even a 2.2-million-triangle outcrop at the display's maximum frame rate "
       "and load in under a second. The desktop does not separate them – a mobile phone test is needed (pending).")
bullet("Point clouds are where the platforms differ: plain three.js draws all 2 M points every frame (73 fps) and freezes "
       "the page for half a second; Potree shows first points after 0.4 s, never freezes and stays at 145 fps because it "
       "only draws the ~0.4–0.5 M points needed for the current view. On a phone this gap will be much larger.")
bullet("Memory values vary between runs (garbage collection timing) and should be read as ranges only.")

h("3b. Tests with real, openly licensed data")
p("To complement the synthetic model, two real datasets were downloaded free of charge:")
table([
  ["Dataset", "Source and licence", "Content"],
  ["Rhyolite outcrop, southern France (photogrammetry, Reality Capture, 57 photos)",
   "Zenodo record 10381097 (originally Sketchfab/Objaverse); CC BY-NC-SA 2.0",
   "40 MB GLB, 1,163,538 triangles in 12 meshes, 1 texture"],
  ["Grand Canyon National Park LiDAR 2019 (AZ_GrandCanyonNP_1_2019)",
   "USGS 3D Elevation Program, public domain; EPT format on AWS Open Data",
   "22,446,573,306 points, elevation 719–3105 m, streamed directly"],
  ["Excerpt of the same LiDAR around Phantom Ranch (inner gorge)",
   "Downloaded with tools/fetch_lidar_excerpt.py (laspy)",
   "6,012,623 points, ~1 × 1 km, 386 m relief, 90 MB PLY"],
])
table([
  ["Test (real data)", "Load time (3 runs)", "Observations"],
  ["three.js · rhyolite outcrop", "0.5–3.0 s", "12 draw calls; displayed correctly; measurement works but scale is wrong (see below)"],
  ["model-viewer · rhyolite outcrop", "1.6–2.8 s", "Displayed correctly with automatic framing, no code changes"],
  ["three.js · 6 M LiDAR points (single PLY)", "10.7–13.3 s (22.7 s in a separate run)", "Page frozen up to 12.5 s while parsing; memory peak ~0.8 GB"],
  ["Potree · 22.4 B LiDAR points streamed from AWS", "0.9–2.6 s to first points", "Only ~1 M points on screen at any time; no conversion, no download"],
])
p("Frame rates could not be measured in this round: the Chrome window was in the background and the browser throttled "
  "it to 1 frame per second. Load times are unaffected by this and are consistent across runs.")
p("Findings from real data:", None)
bullet("Real photogrammetry models from repositories often carry no scale or units. The rhyolite outcrop is about 5 m long "
       "according to its description, but measured 34 m in the viewer. A geosite viewer must therefore store scale (ideally "
       "coordinates) in its metadata and should only offer measurement for models whose scale is known.", "Scale: ")
bullet("A 6-million-point real LiDAR excerpt makes a plain three.js page unusable for 11–23 s, while Potree streams a "
       "dataset almost 4,000 times larger in about 2 s. Real LiDAR must be served in a level-of-detail format "
       "(Potree octree, EPT or COPC).", "Point clouds: ")
bullet("Potree's EPT loader needs two extra script libraries (copc and laslaz) that its minimal example page does not "
       "include – another sign of the integration effort Potree requires.", "Integration: ")
img("threejs_rhyolite_measurement.png", "three.js – real rhyolite outcrop; the measurement shows 34 m for a ~5 m outcrop (no scale in file)")
img("threejs_grandcanyon_6M.jpg", "three.js – 6 M real LiDAR points (Grand Canyon inner gorge), loaded as one file")
img("potree_grandcanyon_22billion.jpg", "Potree – entire 22.4-billion-point Grand Canyon LiDAR survey streamed from AWS, coloured by elevation")

h("4. Feature tests per platform")
h("4.1 three.js", 2)
p("Built in 118 lines: orbit camera, two geological labels, a metadata panel reading information stored inside the "
  "glTF file, a click-to-measure tool, and point-cloud loading. The measurement tool gave 27.6 m for the cliff "
  "(vertical difference 25.7 m), consistent with the generated 28 m cliff. Every feature had to be programmed, "
  "including accessibility.")
img("threejs_outcrop.jpg", "three.js – test outcrop with labels, metadata panel and benchmark overlay")
img("threejs_measurement.jpg", "three.js – custom measurement tool (cliff height)")
h("4.2 Google model-viewer", 2)
p("The whole viewer is one HTML tag (32 lines including labels). Labels (hotspots), auto-rotation, soft shadow, "
  "AR button and alt text for screen readers come built in. There is no measurement tool, no point-cloud "
  "support and it shows one model at a time.")
img("modelviewer_outcrop.jpg", "model-viewer – same model and labels, almost no code")
h("4.3 Potree", 2)
p("Our 2 M-point LAS outcrop was converted with PotreeConverter 2.1.5 in 4 seconds and displayed in Potree 1.8.2 "
  "with a label. Two practical hurdles appeared: the web server must support HTTP Range requests, and when the viewer "
  "is used outside its own folder the sidebar texts break until resource paths are configured. Potree's tools were "
  "examined with its bundled example data: the most complete analysis toolset of all platforms (distance, area, angle, "
  "height, coordinates, volume, elevation profile, clipping) with real projected coordinates. The interface is a dense "
  "panel of unlabelled icons – suitable for specialists, not for geotourists.")
img("potree_own_outcrop.jpg", "Potree – our 2 M-point outcrop, streamed by level of detail")
img("potree_measurements.jpg", "Potree – built-in measurement tools (example data)")
h("4.4 Sketchfab", 2)
p("A real geology outcrop (Fingal Head, 435.8k triangles, University of Queensland teaching model) was loaded through "
  "the embed URL, i.e. exactly as it would appear inside another website. It loads progressively and looks excellent. "
  "The embed always shows Sketchfab's logo, title bar and share button unless the Premium plan ($79/month) is bought. "
  "Searching 'geology outcrop' returned many university and research models – Sketchfab is widely used for geoscience teaching.")
p("A free Basic account was created for the tests. The account page confirms 10 upload credits per month (reset monthly; "
  "models published as downloadable do not use a credit) and the account includes a personal API token. The upload "
  "dialog accepts FBX, OBJ, DAE, BLEND, STL and many other formats, also as ZIP/RAR/7z archives with textures. "
  "Point clouds are supported as PLY or ASCII files (with vertex colours), but without level-of-detail streaming. "
  "Measurement is not part of the standard viewer: Sketchfab only offers it as an experimental 'Labs' page built on "
  "its Viewer API, and the distances have no units.")
img("sketchfab_embed.jpg", "Sketchfab – embedded viewer with a real outcrop (note branding)")
p("Upload test (with the user's approval): the medium synthetic outcrop (12 MB, sent as a 6 MB ZIP) was uploaded to the "
  "Basic account. The first attempt failed with 'Unexpected upload error'; the second one was uploaded and processed in "
  "about 20 seconds. The model stayed a private draft (drafts are deleted automatically after about a month unless "
  "published), so it was never public. In the 3D editor an annotation was created in about a minute without any code: "
  "double-click on the model, then a title, a Markdown description and a saved camera view; arrows step through all "
  "annotations like a guided tour – a good fit for geotourism. Embedded in a local page through the official Viewer API, "
  "the model was ready after 8.4 s on first load and 1.9–4.5 s on later loads, compared with 0.2–0.5 s for the same model "
  "self-hosted with three.js or model-viewer. Frame rate cannot be measured from outside Sketchfab's iframe. "
  "Restricting the camera orbit requires the Pro plan. The test model was deleted afterwards.")
img("sketchfab_annotation_editor.jpg", "Sketchfab – annotation editor on our uploaded test outcrop (no code needed)")
img("sketchfab_own_upload_embed.jpg", "Sketchfab – our upload embedded via the Viewer API, with the annotation marker")
table([
  ["Sketchfab plan (16 Dec 2026)", "Free", "Pro $15/mo", "Premium $79/mo"],
  ["Uploads per month", "10", "50", "200"],
  ["Max file size", "100 MB", "200 MB", "500 MB"],
  ["Private models", "no", "yes", "yes"],
  ["Annotations per model", "10", "20", "50"],
  ["Remove logo / header", "no", "no", "yes"],
])
h("4.5 V3Geo", 2)
p("428 public models searchable on a world map and by geological category. Each model page has geoscience-specific "
  "metadata (category, subcategory, geological age, model size, smallest visible feature, coordinates, licence, "
  "citation text). Public models can be embedded with an iframe. The viewer offers measurement, XYZ readout, "
  "vertical exaggeration and geological interpretations, but uses expert terminology and gives no guidance to "
  "non-specialists. The test model needed about 10–20 s before it appeared.")
img("v3geo_model_page.jpg", "V3Geo – model page with geoscience metadata")
img("v3geo_viewer.jpg", "V3Geo – viewer with expert tools (measurement, vertical exaggeration, interpretations)")

h("5. Findings and corrections to earlier notes")
bullet("V3Geo CAN be embedded (iframe) – the earlier note 'cannot embed' was wrong. What it cannot do is self-hosting or customising the interface.", "V3Geo embed: ")
bullet("KitBash bought Sketchfab from Epic Games in August 2026 (not 2023).", "Sketchfab ownership: ")
bullet("The matrix had been described as filled, but every cell was empty – it is now filled with tested values.", "Matrix: ")
bullet("Potree's viewer has had no release since December 2023, although the code repository is still active.", "Potree maintenance: ")
bullet("The first round of load times (Python's basic web server) overstated the point-cloud problem in three.js (4.5–6.6 s); with a proper server it is 0.75 s. The frame-rate gap to Potree remains.", "Benchmark correction: ")

h("6. Conclusion for platform choice")
p("The tests support the existing recommendation: three.js as the primary platform, model-viewer as the fallback. "
  "three.js was the only option where all features needed for non-specialist users (labels, measurement, "
  "metadata, links to a map) could be built and fully controlled. Two additions from the tests:")
bullet("Borrow V3Geo's metadata fields and map-based search for the geosite catalogue – they are well suited to geoheritage.")
bullet("If the supervisor's data include point clouds, use a level-of-detail format (Potree/COPC) behind a simplified interface; loading raw point clouds in plain three.js is too slow.")

h("7. Limitations and next steps")
bullet("Rerun with the supervisor's own model as soon as available (real open data already tested).", "Pending: ")
bullet("Frame rates with the real data – rerun the runner with the Chrome window kept in front.", "Pending: ")
bullet("Mobile phone test of all platforms (postponed for now).", "Later: ")
bullet("Desktop-only figures; automated testing caused periodic throttling, so averages were not used.", "Limitation: ")
p("How to rerun: in project/platform_tests/testbench run 'python tools/range_server.py 8766 .', open "
  "http://127.0.0.1:8766/runner.html?tests=threejs:medium,threejs:large,threejs:points,modelviewer:medium,modelviewer:large,potree:points "
  "and wait until it shows 'done'. Single pages: threejs.html or modelviewer.html with ?model=medium, large or points "
  "(three.js only), or potree.html; add &rotate=0 to interact.")
r.save(ROOT + "writing/Platform_Testing_Report.docx")
print("report written")
