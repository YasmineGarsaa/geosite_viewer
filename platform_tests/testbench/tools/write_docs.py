"""Writes the SHORT versions of the platform documents and the updated thesis plan into thesis/writing/:
  Platform_Comparison_Matrix.docx   one-page matrix
  Platform_Testing_Report.docx      short report (~3 pages)
  Thesis_Plan.docx                  progress + next steps
The earlier detailed versions are in git history (commit c0d41d5).
"""
from pathlib import Path

import docx
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[4]          # thesis/
OUT = ROOT / "working_docs"
SHOTS = ROOT / "project" / "platform_tests" / "screenshots"
GREEN, GREY, DARK = "DCEFE3", "F2F2F2", "2B6A4A"


# ------------------------------------------------------------------ helpers
def new_doc(landscape=False):
    d = docx.Document()
    st = d.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(10.5)
    for s in d.sections:
        if landscape:
            s.orientation = WD_ORIENT.LANDSCAPE
            s.page_width, s.page_height = s.page_height, s.page_width
        s.left_margin = s.right_margin = Cm(1.8)
        s.top_margin = s.bottom_margin = Cm(1.6)
    return d


def shade(cell, colour):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), colour)
    tcPr.append(sh)


def table(d, rows, widths=None, size=9, header_fill=DARK, first_col_bold=True, last_row_fill=None):
    t = d.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.text = ""
            run = c.paragraphs[0].add_run(str(val))
            run.font.size = Pt(size)
            if i == 0:
                run.bold = True
                run.font.color.rgb = RGBColor(255, 255, 255)
                shade(c, header_fill)
            elif j == 0 and first_col_bold:
                run.bold = True
                shade(c, GREY)
            if last_row_fill and i == len(rows) - 1 and i > 0:
                run.bold = True
                shade(c, last_row_fill)
            if widths:
                c.width = Cm(widths[j])
    return t


def h(d, text, lvl=1):
    p = d.add_heading(text, lvl)
    for r in p.runs:
        r.font.color.rgb = RGBColor(0x2B, 0x6A, 0x4A)
    return p


def para(d, text, bold_lead=None, size=None, italic=False):
    p = d.add_paragraph()
    if bold_lead:
        r = p.add_run(bold_lead); r.bold = True
        if size: r.font.size = Pt(size)
    r = p.add_run(text); r.italic = italic
    if size: r.font.size = Pt(size)
    return p


def bullet(d, text, bold_lead=None, style="List Bullet"):
    p = d.add_paragraph(style=style)
    if bold_lead:
        p.add_run(bold_lead).bold = True
    p.add_run(text)
    return p


# ================================================================== 1. MATRIX
def matrix():
    d = new_doc(landscape=True)
    t = d.add_paragraph(); r = t.add_run("Platform Comparison Matrix"); r.bold = True; r.font.size = Pt(18)
    r.font.color.rgb = RGBColor(0x2B, 0x6A, 0x4A)
    para(d, "Five platforms tested hands-on in December 2026 with free test data (a test outcrop, a real "
            "photogrammetry outcrop and real LiDAR of the Grand Canyon).   ✓ = yes / good    ~ = partly    ✗ = no",
         size=9.5, italic=True)
    rows = [
        ["", "Sketchfab", "model-viewer", "three.js", "Potree", "V3Geo"],
        ["What it is", "Online 3D platform", "Ready-made viewer (Google)", "3D programming library", "Point-cloud viewer", "Geoscience 3D archive"],
        ["Cost", "Free plan; Pro $15/month", "Free, open source", "Free, open source", "Free, open source", "Free to view"],
        ["Where models are stored", "Their servers", "Our own server", "Our own server", "Our own server", "Their servers"],
        ["3D models (photogrammetry)", "✓", "✓", "✓", "~", "✓"],
        ["Point clouds (LiDAR)", "~ small only", "✗", "~ small only (6 M points: 11–23 s)", "✓ billions, streamed (0.9–2.6 s)", "✗"],
        ["Labels / annotations", "✓ editor, guided tour", "✓ simple labels", "✓ (we code them)", "✓", "✓ interpretations"],
        ["Measuring", "✗", "✗", "✓ (we code it)", "✓ many tools", "✓"],
        ["Geo information (location, age, scale)", "~ basic", "✗", "✓ (we code it)", "✓ coordinates", "✓ best"],
        ["Load time, our test model", "1.9–8.4 s", "0.2–0.7 s", "0.2–0.7 s", "0.4 s", "– *"],
        ["Easy for the public?", "✓", "✓", "depends on our design", "✗ expert interface", "✗ expert terms"],
        ["Can we customise it?", "✗ logo on free plan", "~ partly", "✓ fully", "~ partly", "✗ embed only"],
        ["Effort for us", "Very low", "Low", "High (coding)", "Medium", "Very low"],
        ["Verdict", "Demo / benchmark only", "Fallback", "✓ CHOSEN", "Only for LiDAR data", "Ideas: metadata, map search"],
    ]
    table(d, rows, widths=[4.6, 4.3, 4.3, 4.5, 4.3, 4.3], size=9, last_row_fill=GREEN)
    para(d, "* Not measured: our test model cannot be uploaded to V3Geo.", size=8, italic=True)
    p = para(d, "", size=10)
    p.add_run("Key takeaway: ").bold = True
    p.add_run("three.js is the only option that lets us build everything non-specialists need (simple labels, "
              "measuring, geological information, a map) under our own control. model-viewer is the fallback. "
              "If LiDAR data is used, Potree's streaming format is needed. Full results: Platform_Testing_Report.docx.")
    d.save(OUT / "Platform_Comparison_Matrix.docx")
    from thesis_style import restyle
    restyle(OUT / "Platform_Comparison_Matrix.docx")
    print("matrix written")


# ================================================================== 2. REPORT
def report():
    d = new_doc()
    t = d.add_paragraph(); r = t.add_run("Platform Testing Report"); r.bold = True; r.font.size = Pt(20)
    r.font.color.rgb = RGBColor(0x2B, 0x6A, 0x4A)
    para(d, "3D geosite viewers · hands-on tests, December 2026", italic=True)

    h(d, "1. Goal")
    para(d, "Find out which of five platforms is best for a web app that shows 3D geosites to non-specialists "
            "(students, geotourists, the public), using real tests instead of documentation only.")

    h(d, "2. What was tested")
    table(d, [
        ["Test data", "What it is", "Source (free)"],
        ["Test outcrop", "28 m cliff with rock layers; 0.4 M and 2.2 M triangles; 2 M points", "Generated by us"],
        ["Rhyolite outcrop", "Real photogrammetry model, 1.2 M triangles", "Zenodo (CC BY-NC-SA)"],
        ["Grand Canyon LiDAR", "Real laser scan, 22.4 billion points (+ a 6 M-point piece)", "USGS, public domain"],
    ], widths=[3.6, 8.6, 4.4])
    bullet(d, "three.js, model-viewer and Potree were run on our own local server with identical test pages.")
    bullet(d, "Sketchfab was tested with a free account (model uploaded as a private draft, then deleted); "
              "V3Geo with its public models.")
    bullet(d, "Each test was repeated 3 times on a Windows laptop in Chrome; we measured loading time and smoothness.")

    h(d, "3. Results")
    table(d, [
        ["Platform", "Loading time", "Smooth?", "Comment"],
        ["three.js", "0.2–0.7 s", "✓ yes", "Everything possible, but must be programmed"],
        ["model-viewer", "0.2–0.7 s", "✓ yes", "One HTML line; no measuring, no point clouds"],
        ["Potree (LiDAR)", "0.4 s; 22 billion points in ~2 s", "✓ yes", "Best for point clouds; expert interface"],
        ["three.js (LiDAR)", "11–23 s for 6 M points", "✗ page freezes", "Raw point clouds are too heavy"],
        ["Sketchfab", "1.9–8.4 s", "– *", "Best annotation editor; logo, cloud only"],
        ["V3Geo", "– *", "– *", "Best geology information; for researchers"],
    ], widths=[3.2, 4.4, 2.6, 6.4])
    para(d, "* Smoothness cannot be measured from outside their embedded viewer; V3Geo loading not measured (own models cannot be uploaded).", size=8.5, italic=True)

    h(d, "4. Main findings")
    bullet(d, " three.js and model-viewer both show large 3D models quickly and smoothly on a laptop.", "Meshes are easy:")
    bullet(d, " big LiDAR scans must be streamed in levels of detail (Potree). Loaded as one file, "
              "they freeze the page.", "Point clouds need special handling:")
    bullet(d, " the downloaded outcrop (about 5 m) measured 34 m, because the file stores no scale. "
              "Our app must store the scale of each model and only offer measuring when it is known.", "Real models often have no scale:")
    bullet(d, " Sketchfab's step-by-step annotations work very well for explaining a site – our app should "
              "offer something similar.", "Guided tours help non-specialists:")
    bullet(d, " V3Geo's fields (rock type, geological age, size, location) and its map search are a good model "
              "for our geosite catalogue.", "Good geology information exists:")
    bullet(d, " Sketchfab shows its logo on the free plan, has no real measuring and keeps all models on its servers.",
           "Cloud platforms limit control:")

    h(d, "5. Decision")
    para(d, "three.js is the main platform, model-viewer is the fallback, and Potree is used only if LiDAR data is "
            "included. Free open data (Zenodo, USGS and similar) will be used for the geosites.")

    h(d, "6. Screenshots")
    shots = [("threejs_measurement.jpg", "three.js – our test outcrop with labels and measuring"),
             ("sketchfab_annotation_editor.jpg", "Sketchfab – annotation editor"),
             ("potree_grandcanyon_22billion.jpg", "Potree – Grand Canyon LiDAR, 22 billion points"),
             ("v3geo_viewer.jpg", "V3Geo – expert viewer")]
    g = d.add_table(rows=2, cols=2)
    for k, (f, cap) in enumerate(shots):
        c = g.cell(k // 2, k % 2)
        c.paragraphs[0].add_run().add_picture(str(SHOTS / f), width=Cm(8.2))
        cp = c.add_paragraph(cap); cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cp.runs[0].italic = True; cp.runs[0].font.size = Pt(8.5)

    h(d, "7. Limits of the tests")
    bullet(d, "Tests ran on a laptop only; a phone test is planned later.")
    bullet(d, "Smoothness with the real data could not be measured (the browser window was in the background).")
    para(d, "Test pages, tools and all screenshots: project/platform_tests (GitHub: geosite_viewer).", size=9, italic=True)
    d.save(OUT / "Platform_Testing_Report.docx")
    from thesis_style import restyle
    restyle(OUT / "Platform_Testing_Report.docx")
    print("report written")


# ================================================================== 3. PLAN
def plan():
    d = new_doc()
    t = d.add_paragraph(); r = t.add_run("Thesis Action Plan — Progress and Next Steps"); r.bold = True
    r.font.size = Pt(18); r.font.color.rgb = RGBColor(0x2B, 0x6A, 0x4A)
    para(d, "Garsaa Yasmine")
    para(d, "Updated 30 December 2026", italic=True)

    h(d, "Status at a glance")
    table(d, [
        ["Phase", "Period", "Status"],
        ["0  Thesis proposal", "7–15 Oct 2026", "✓ Done – submitted in Neptun"],
        ["1  Literature review & platform survey", "Mid-Oct – Dec 2026", "✓ Done"],
        ["2  Requirements, design, study planning", "17 Dec 2026 – 10 Jan 2027", "✓ Done – supervisor answered 20 Dec"],
        ["3  Implementation", "Jan – end Feb 2027", "✓ Done early (Dec) – only fixes after the study"],
        ["4  Usability evaluation", "January 2027", "Ready – pilot done (Dec), study opens early January"],
        ["5  Writing", "January – end of March 2027", "▶ Chapters 1–4 and 6 drafted, chapter 5 script ready (27 Dec)"],
        ["6  Revision & submission", "April – May 2027", "Planned"],
    ], widths=[6.0, 4.6, 6.4])

    h(d, "Decisions taken")
    bullet(d, " Free, openly licensed data is used (CC BY models from Sketchfab for the geosites; Zenodo and USGS for the platform tests) instead of "
              "asking the supervisor for a model.", "Test data:")
    bullet(d, " each chapter is sent on its own when it is ready (supervisor's wish, 20 Dec).", "Feedback:")
    bullet(d, " three.js as main platform, model-viewer as fallback, Potree only for LiDAR. The supervisor agrees; "
              "the thesis must show the comparison with explicit criteria, measured values and test conditions.",
           "Platform:")
    bullet(d, " users open their own model locally for now. The loading code is kept separate so a server "
              "option can be added later; the supervisor will decide on uploads.", "Uploading:")
    bullet(d, " no ethics approval needed; no more phone or Firefox/Safari tests; the Hungarian translation is accepted.",
           "Scope:")

    h(d, "Chapter schedule (agreed to send one by one)")
    table(d, [
        ["Chapter", "Send to supervisor", "What is still needed"],
        ["2  Literature review", "early January 2027", "Final version (30 Dec, after your review: WebGL explained, code libraries added, no section numbers): send in early January"],
        ["3  Methodology", "mid-January 2027", "Final version (30 Dec, after your review: user-group table, new Figure 3.4 and measuring screenshot, limitations moved to chapter 6)"],
        ["1  Introduction", "end of January 2027", "Second draft (25 Dec); key results added after chapter 5"],
        ["4  Platform comparison and prototype", "mid-February 2027", "Second draft (27 Dec): numbers checked, new Lighthouse scores, shorter"],
        ["5  Usability study", "mid-March 2027", "Online study in early January; chapter script ready (27 Dec), writes tables and figures from the answers"],
        ["6  Discussion and conclusion + full draft", "end of March 2027", "First draft (27 Dec) without the study results; finished after chapter 5"],
        ["Appendices", "with chapter 3", "Ready (27 Dec): questionnaire, tasks with accepted answers, credits, code and data"],
        ["Revision", "April – May 2027", "Changes from the supervisor's comments; submission in May"],
    ], widths=[5.5, 4.0, 7.5])

    h(d, "Supervisor's other ideas")
    bullet(d, " QR code and printable sign for every site – done (24 Dec).", "QR codes:")
    bullet(d, " pages and models stay on the device; a site can be saved before a trip – done (24 Dec).", "Offline:")
    bullet(d, " the whole app in English and Hungarian – done (24 Dec).", "Hungarian version:")
    bullet(d, " how the models are prepared (glTF, compression, texture size, three levels of detail) – Section 3.4 "
              "and the guide in the repository.", "Model preparation:")
    bullet(d, " public repository with README, credits file with the source and licence of every model – done.",
           "Reproducibility:")

    h(d, "Phase 1 — Literature review & platform survey  ✓ DONE")
    for lead, txt in [
        ("Step 1 – Tools: ", "GitHub repository (geosite_viewer), folders, Zotero (65 items by 18 Dec)."),
        ("Step 2 – Starting papers: ", "Buckley 2022, Nesbit 2020 and Virtual Geosites 2021 read and noted."),
        ("Step 3 – Literature search: ", "10 verified papers (2014–2024) with reading notes."),
        ("Step 4 – Platforms hands-on: ", "All 5 platforms tested with free test data, real photogrammetry and real LiDAR "
                                          "(see Platform_Testing_Report)."),
        ("Step 5 – Comparison matrix: ", "Filled from the tests (see Platform_Comparison_Matrix)."),
        ("Step 6 – Literature review: ", "Final version (25–27 Dec), sources from 2016 or newer; 21 references across all chapters, all in Zotero."),
    ]:
        bullet(d, txt, "✓ " + lead)

    h(d, "Phase 2 — Requirements, design & study planning  ✓ DONE")
    for lead, txt in [
        ("Steps 7–8 – Users, requirements, tech stack: ", "3 user groups, 12 user stories, features F1–F13, quality "
            "targets N1–N10; three.js + Leaflet + Vite, hosting on GitHub Pages (Requirements_and_Tech_Stack)."),
        ("Step 9 – Geosites: ", "8 sites + 1 reserve with CC BY 3D models (4 in Hungary); downloaded, compressed "
            "71–83 %, one data file per site with 3 annotations (Geosite_Selection)."),
        ("Step 10 – Wireframes: ", "home, catalogue, map, site page on desktop and phone (Wireframes)."),
        ("Step 11 – Usability study plan: ", "online study of about 10 minutes: 5 tasks and the SUS, "
            "about 20 participants in 3 groups, answers sent anonymously to a Google Form (Usability_Study_Plan)."),
    ]:
        bullet(d, txt, "✓ " + lead)
    bullet(d, " sent in December; the supervisor answered on 20 Dec (see decisions and chapter schedule above).", "✓ Step 12 – Progress summary:")

    h(d, "Phase 3 — Implementation (January – end of February 2027)")
    bullet(d, " home, catalogue with filters, map, site page with 3D viewer, guided tour, measuring, "
              "information tabs; works on phones.", "✓ Done (17 Dec):")
    bullet(d, " app online on GitHub Pages; site photos; texts and locations checked; accessibility "
              "(keyboard, screen reader, reduced motion); preview + phone versions of every model; tour points never hidden by the rock; \u201cYour model\u201d page; guide for adding a "
              "geosite.", "✓ Done (18 Dec):")
    bullet(d, " Lighthouse check of all pages (site page performance 65 → 93, accessibility 100 everywhere); page "
              "shows before the 3D code loads; frame-rate test on the laptop (all models smooth); clear messages with "
              "\u201cTry again\u201d when a model cannot load; session form and analysis script for the usability "
              "study; links that keep the exact view (F10 complete); loading code in its own module; credits file for all "
              "models; sharp screenshots for the documents.", "✓ Done (20 Dec):")
    bullet(d, " online study page connected to the Google Form (optional name, simpler SUS wording); Hungarian version of "
              "the whole app; QR code and printable sign for every site; offline use (save a site before a trip).",
           "✓ Done (22–24 Dec):")
    bullet(d, " search in the top bar and in the map (also finds towns), filters with a count on the home page and "
              "catalogue, explanations of the card tags, model creator and data below the tour, lighter home photo "
              "(Lighthouse 84 → 92), a check that opens every page before a push.", "✓ Done (25–27 Dec):")
    bullet(d, " pilot with friends (Dec): task 1 now ends by itself, task 4 accepts 8–20 m, task 5 changed to "
              "Kis-Gerecse.", "✓ Pilot:")
    bullet(d, " your review of chapters 2 and 3 applied; study page: optional name or initials instead of a nickname, task 1 "
              "answered by typing the site's name; keyboard keys explained in the viewer and on the About page; no "
              "numbered section or chapter references anywhere in the thesis.", "✓ Done (30 Dec):")
    para(d, "Milestone: working prototype online – reached early (18 Dec).", italic=True)

    h(d, "Phases 4–6 (January – May 2027)")
    bullet(d, "Early January: online usability study open (about 20 participants); end of January: analysis and fixes of the most common problems.")
    bullet(d, "Chapters are written and sent in order (see chapter schedule); full draft by the end of March "
              "(a script joins all chapters into one document with contents and one reference list).")

    h(d, "Still to do")
    for lead, txt in [
        ("You: ", "a last look at chapters 2 and 3, then send chapter 2 in early January; push the study page changes before sharing the link."),
        ("Study: ", "share the normal link in early January (about 20 people); the pilot answers were cleared on 27 Dec, a copy is in working_docs."),
        ("End of January: ", "analyse the answers, write chapter 5, fix the most common problems."),
        ("After chapter 5: ", "add the study results to chapter 1, chapter 6 and the abstract."),
        ("Supervisor: ", "decision on uploads / faculty server."),
        ("University: ", "official title, title page details and formatting rules, when known."),
        ("References: ", "PDFs that need university access (Brilha, Lewis, Lewis & Sauro, Sauer, Lemoine & Wijnants, Ponchio & Dellepiane, Hajdú & Pál)."),
        ("Optional: ", "free photos for Tohonya and Kis-Gerecse (none found on Wikimedia Commons)."),
    ]:
        bullet(d, txt, lead)
    bullet(d, "April – May: revise with supervisor feedback, final formatting, submission.")

    h(d, "Checklist")
    table(d, [
        ["Item", "Status"],
        ["Zotero library, GitHub repository, folders", "✓"],
        ["Starting papers read; reading notes for 10 papers", "✓"],
        ["All 5 platforms tested hands-on", "✓"],
        ["Comparison matrix + testing report", "✓"],
        ["Literature review", "✓ final (27 Dec)"],
        ["User stories and requirements", "✓"],
        ["Tech stack documented", "✓"],
        ["Geosites selected (free data)", "✓"],
        ["Wireframes", "✓"],
        ["Usability study plan + consent form", "✓"],
        ["References in Zotero", "✓"],
        ["First app version (local)", "✓"],
        ["App online", "✓ (18 Dec)"],
        ["Phone versions of models, tested on a phone", "✓"],
        ["References: 21 in the chapters, all in Zotero", "✓"],
        ["Chapters 1–4 and 6 drafted, chapter 5 script ready", "✓ (27 Dec)"],
        ["Lighthouse audit + frame rate on laptop", "✓"],
        ["Study session form + analysis script", "✓"],
        ["Loading times at 3 speeds + platform benchmark (stored results)", "✓ (24 Dec)"],
        ["Pilot", "✓ (Dec)"],
        ["Progress summary sent to supervisor", "✓ (answered 20 Dec)"],
        ["Reply to supervisor with chapter schedule", "✓"],
        ["Usability study (about 20 people)", "☐ early January"],
        ["Chapter 5 and final chapters 1 and 6", "☐"],
    ], widths=[11.0, 5.0])
    d.save(OUT / "Thesis_Plan.docx")
    from thesis_style import restyle
    restyle(OUT / "Thesis_Plan.docx")
    print("plan written")


if __name__ == "__main__":
    matrix()
    report()
    plan()
