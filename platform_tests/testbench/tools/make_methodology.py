"""Writes writing/Chapter3_Methodology.docx – short methodology chapter with figures (from make_method_figures.py)."""
from pathlib import Path

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

from write_docs import new_doc, table, h, para, bullet

ROOT = Path(__file__).resolve().parents[4]
FIG = ROOT / "writing" / "figures" / "methodology"
SHOTS = ROOT / "project" / "platform_tests" / "screenshots"
OUT = ROOT / "writing" / "Chapter3_Methodology.docx"

d = new_doc()
n_fig = [0]
n_tab = [0]


def figure(path, caption, width=16.5):
    d.add_picture(str(path), width=Cm(width))
    d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    d.paragraphs[-1].paragraph_format.keep_with_next = True   # picture and caption stay on the same page
    n_fig[0] += 1
    c = d.add_paragraph()
    r = c.add_run(f"Figure 3.{n_fig[0]}. "); r.bold = True; r.font.size = Pt(9)
    r = c.add_run(caption); r.font.size = Pt(9); r.italic = True
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER


def tcaption(text):
    n_tab[0] += 1
    c = d.add_paragraph()
    r = c.add_run(f"Table 3.{n_tab[0]}. "); r.bold = True; r.font.size = Pt(9)
    r = c.add_run(text); r.font.size = Pt(9); r.italic = True


# ------------------------------------------------------------------ title
t = d.add_paragraph()
r = t.add_run("Chapter 3 – Methodology"); r.bold = True; r.font.size = Pt(20); r.font.color.rgb = RGBColor(0x2B, 0x6A, 0x4A)

para(d, "This chapter describes how the work was done. It follows six steps, each building on the one before "
        "(Figure 3.1). We first read the literature on geoheritage, 3D models and web platforms, and picked five "
        "platforms from it. We tested these platforms under the same conditions and chose one. Next we defined who the "
        "app is for and what it must do. We then collected eight geosites with openly licensed 3D models and prepared "
        "the models for the web. With this data we built the prototype and measured its speed. Finally, people test "
        "the app in a short online usability study.")
figure(FIG / "fig1_research_design.png", "The six steps of the research.")

# ------------------------------------------------------------------ 3.1
h(d, "3.1 Choosing the platform", 2)
para(d, "We tested five platforms that are used for 3D models in geoscience (Table 3.1). They were picked from the "
        "literature (Nesbit et al., 2020; Buckley et al., 2022) and because they are free to use.")
tcaption("Platforms tested.")
table(d, [["Platform", "Type", "Why it was included"],
          ["Sketchfab", "Online 3D platform", "Most used platform for sharing outcrop models"],
          ["model-viewer", "Ready-made web viewer", "Simplest way to put a 3D model in a web page"],
          ["three.js", "3D programming library", "Full control over the interface"],
          ["Potree", "Point-cloud viewer", "Standard viewer for large LiDAR scans"],
          ["V3Geo", "Geoscience 3D archive", "Repository built for virtual outcrops"]],
      widths=[3, 4.5, 8.5])
para(d, "")
para(d, "So that the comparison can be repeated, every platform was judged on the same five criteria (Table 3.2) "
        "and under the same conditions:")
bullet(d, " a 28 m test outcrop (0.4 and 2.2 million triangles), a real photogrammetry model of a rhyolite outcrop "
          "(Zenodo, 1.2 million triangles) and a LiDAR scan of the Grand Canyon (USGS).", "Same test data:")
bullet(d, " MSI Cyborg 15 laptop (Intel Core i7-13620H, 16 GB RAM, Intel UHD and NVIDIA RTX 3050 graphics), "
          "Windows 11, Chrome.", "Same computer:")
bullet(d, " the models came from a local server, each test was run three times, and the browser cache was not used.",
       "Same procedure:")
tcaption("Criteria used to compare the platforms.")
table(d, [["Criterion", "What was measured", "Unit"],
          ["Loading time", "From opening the page until the model can be turned", "seconds"],
          ["Smoothness", "Frame rate while the model turns", "frames per second"],
          ["File size", "Size of the model file the browser downloads", "MB"],
          ["Features for visitors", "Guided tour, measuring, geology text, map", "yes / partly / no"],
          ["Control and cost", "Open source, own hosting, interface can be changed, price", "yes / no, € per month"]],
      widths=[3.6, 8.9, 3.5])
para(d, "")
figure(FIG / "fig2_platforms.jpg", "The five platforms during the tests.")
para(d, "In short, three.js and model-viewer both showed the test models in under a second and turned them smoothly at "
        "60 frames per second, so speed did not decide. The features did: only three.js allows every feature visitors "
        "need, a guided tour, measuring, geology text and a map, on our own website and at no cost. We therefore chose "
        "three.js as the main platform, with model-viewer as a fallback. The full results follow in the next chapter.")

# ------------------------------------------------------------------ 3.2
h(d, "3.2 Users and requirements", 2)
para(d, "The app is made for three groups of people (Table 3.3).")
tcaption("User groups of the app.")
table(d, [["Group", "Who", "What they need most"],
          ["Visitors (main group)", "Geotourists, families, people planning a trip",
           "See the rock in 3D, a short clear explanation, find sites on a map, use it on a phone"],
          ["Students", "Geography and geology students", "Geological details, measuring, sources to cite"],
          ["Teachers and researchers", "Lecturers, geopark staff, scientists",
           "Reliable sources and licences, a link to a view to share in class"]],
      widths=[3.6, 5.4, 7.0])
para(d, "")
para(d, "For each group we wrote short user stories in the form “As a …, I want to … so that …”, 12 in total, and "
        "turned them into requirements. Each requirement got a priority with the MoSCoW method: Must, Should, Could or "
        "Won't have. Measurable targets were added for speed and ease of use, for example: the model is visible "
        "within 5 s on a phone, and the SUS score is at least 68 (Table 3.4).")
tcaption("Main requirements.")
table(d, [["Priority", "Requirements"],
          ["Must", "Catalogue of sites · map · 3D viewer (turn, zoom, reset) · numbered points with a guided tour · "
                   "description and geology · source, author and licence of each model"],
          ["Should", "Search and filters · measuring (only for models with a real scale) · points on/off · shareable link"],
          ["Could", "LiDAR point clouds (Potree) · augmented reality on phones · Hungarian version · QR codes for signs · offline use"],
          ["Won't", "User accounts · comments · uploading models to a server (own models open only on the user's device)"],
          ["Targets", "Model visible ≤ 5 s on 4G · ≥ 30 frames/s · works from 360 px wide · usable with the keyboard alone · SUS ≥ 68"]],
      widths=[2.5, 13.5])
para(d, "")
para(d, "A wireframe is a simple sketch of a screen that shows where each part goes, without colours or real "
        "content. We drew wireframes of the four main screens (home, catalogue, map, site page) and clicked through "
        "them before programming started, so that layout problems were found early.")

# ------------------------------------------------------------------ 3.3
h(d, "3.3 Geosites and 3D models", 2)
para(d, "Sites were selected with four rules: (1) a real geological feature, in Hungary first and then elsewhere in "
        "Europe; (2) an open licence that allows reuse (CC BY); (3) a downloadable 3D file from a trustworthy source; "
        "(4) together, different rock types and processes. The search on Sketchfab gave eight sites and one reserve "
        "(Table 3.5, Figure 3.3). Four are Hungarian; two of them come from the national cave registry.")
tcaption("Selected geosites. All models: Sketchfab, CC BY 4.0.")
table(d, [["Geosite", "Country", "Feature", "Model size"],
          ["Baradla Cave – 'Dragon's Head'", "Hungary", "Dripstone in a UNESCO cave", "1.9 × 2.3 m"],
          ["Tohonya Gorge rock niche", "Hungary", "Karst niche", "5.0 × 3.4 m"],
          ["Csévi Cliffs rock shelter", "Hungary", "Limestone shelter", "4.8 × 3.4 m"],
          ["Kis-Gerecse limestone wall", "Hungary", "Layered limestone", "40 × 20 m"],
          ["Broadhaven folds", "United Kingdom", "Folded and faulted layers", "75 × 60 m"],
          ["Olympus tectonic window, Lesvos", "Greece", "Tectonic window (Geopark)", "1.9 × 1.0 km"],
          ["Steinerne Rose", "Germany", "Pillow lava", "no real scale"],
          ["Teufelstisch", "Germany", "Sandstone 'table' rock", "18 × 26 m"],
          ["Blauer Stein (reserve)", "Germany", "Basalt columns", "68 × 47 m"]],
      widths=[5.8, 3, 4.7, 2.5])
para(d, "")
figure(FIG / "fig3_map.jpg", "Location of the eight geosites in the app's map (blue: Hungary).", width=15)
para(d, "For each site, the following were collected: location, protection status, rock type and age, a short text for "
        "visitors and a more technical text for students. Facts and locations were checked against OpenStreetMap, park "
        "leaflets and the cited sources; openly licensed photos were taken from Wikimedia Commons. All models and photos "
        "are listed with their authors and licences in the appendix.")

# ------------------------------------------------------------------ 3.4
h(d, "3.4 Preparing the models for the web", 2)
para(d, "The downloaded models were 14–79 MB, far too heavy for phones. We prepared every model in the same way with "
        "the free tool glTF-Transform (Table 3.6, Figure 3.4).")
tcaption("How the models were prepared.")
table(d, [["Step", "Setting", "Why"],
          ["File format", "glTF 2.0 binary, .glb (Khronos Group, 2021)", "Open standard that all web viewers read"],
          ["Geometry", "Meshopt compression", "Smaller files that unpack quickly in the browser"],
          ["Textures", "WebP images: 4096 px (full), 2048 px (phone), 1024 px (preview)",
           "Textures are most of the file size and of the phone's graphics memory"],
          ["Level of detail", "Three versions: full, phone (half the triangles), preview (10 %)",
           "Something appears within about a second; phones get a lighter model (Lemoine & Wijnants, 2023)"],
          ["Clean-up", "Merge duplicate points; for two models, drop the stored normals",
           "Without this, two models could not be simplified"],
          ["Result", "Full 3.8–13 MB, phone 1.6–5.9 MB, preview 0.4–1.7 MB", "Down from 14–79 MB"]],
      widths=[2.8, 6.4, 6.8])
para(d, "")
figure(FIG / "fig4_data_pipeline.png", "Preparing a model for the web: from the downloaded file to three lighter versions.")
para(d, "Phones and tablets get the phone version and computers the full one; the preview is shown first in both cases.")
para(d, "On each model we placed three points of interest by hand, using a helper page that shows the coordinates of "
        "a clicked spot (Figure 3.5). For every point a camera position was worked out in advance, so the rock never "
        "hides the point during the guided tour. The texts, points, start view and credits of each site sit in one "
        "data file (JSON), so the app needs no database or server.")
figure(FIG / "fig5_annotations.jpg", "The three points of interest on the Teufelstisch model.", width=9)

# ------------------------------------------------------------------ 3.5
h(d, "3.5 Building the prototype", 2)
para(d, "The prototype is a website built only with free, open-source tools (Table 3.7) and published on GitHub Pages.")
tcaption("Free and open-source tools used to build, publish and run the prototype.")
table(d, [["Part", "Tool"],
          ["3D viewer", "three.js (glTF loader, Meshopt and Draco decoders)"],
          ["Map", "Leaflet with OpenStreetMap"],
          ["Website", "HTML, CSS, JavaScript, built with Vite"],
          ["Model preparation", "glTF-Transform"],
          ["Hosting and versions", "GitHub, GitHub Pages"],
          ["Offline use", "Service worker and Cache API (built into browsers)"],
          ["QR codes", "qrcode (Python)"],
          ["Place search and routes on the map", "OpenStreetMap Nominatim, OSRM"]],
      widths=[4.5, 11.5])
para(d, "")
para(d, "The app has four main pages: home and catalogue, both with filters (country, rock type, age) and a count of the matching sites, map, and one page per site. A search box in the top bar "
        "of every page and another one on the map find sites by name, place, country, rock type, age or model creator; on the map, "
        "a list of matching sites appears while typing, and a city name confirmed with Enter shows the nearest geosite with the road route to it. The site page shows the 3D model with numbered points, a guided tour, simple tools (start view, points on/off, measuring, full screen, share link), two tabs (About, Geology) and, below the tour, the model creator, licence and data. Measuring is only offered when the "
        "model has a real scale (Figures 3.6–3.8). A fifth page lets users open their own .glb file; the file stays on their device. "
        "Basic accessibility measures were added (W3C, 2023): the app can be used with the keyboard alone (Tab moves "
        "through the buttons and points, the arrow keys through the tour), each model and point has a text description "
        "for screen readers, and motion is reduced when the device asks for it. The About page and a hint in the viewer "
        "tell users about the keys. If a model cannot be loaded, the page says so and keeps the texts usable.")
figure(FIG / "fig6b_site_tour.jpg", "Site page during the guided tour (Teufelstisch, point 2 of 3).", width=15)
figure(FIG / "fig6c_measure.jpg", "Measuring tool: distance and height difference between two clicked points (Teufelstisch, about 10 m).", width=11)
figure(FIG / "fig6d_phone.jpg", "Phone layout: site page with tour, catalogue, and “Your model”.", width=15)
para(d, 'Three features support visits to the sites. The whole app is available in English and Hungarian: a button in the top bar switches the language, and all site texts and tour points were translated. Every site has a QR code and a printable sign, so a sign at the site can open the 3D model directly on a phone. The app also works offline: pages and models that were opened stay on the device, and a site can be saved in advance before a trip to an area without mobile coverage (Figure 3.9).')
figure(FIG / "fig6e_field.jpg", "Field use: the Hungarian version on a phone and a printable sign with a QR code (Csévi Cliffs).", width=13)

# ------------------------------------------------------------------ 3.6
h(d, "3.6 Measuring speed and smoothness", 2)
para(d, "We measured the finished app on the same laptop, with a test server that limits the download speed to "
        "2.5, 10 or 20 Mbit/s (slow mobile, average 4G, good 4G). For every site two times were recorded: until the "
        "first model can be turned, and until the main model is shown. The full and phone versions were measured "
        "separately, each time with an empty browser cache.")
para(d, "Smoothness was measured as the time needed to draw one frame while the camera circles each model. At 60 "
        "frames per second there are 16.7 ms for each frame. Every page was also checked with Lighthouse (Google, "
        "2026), a free tool that scores speed, accessibility and good practice on a simulated phone."
        ' Each main page was measured three times, because the score varies between runs. Offline use was tested by saving a site, switching off the web server and opening the site again.')

# ------------------------------------------------------------------ 3.7
h(d, "3.7 Usability study", 2)
para(d, "The prototype will be tested online in early January 2027. Participants open one link on their own phone or "
        "computer and work alone, which takes about 10 minutes (Figure 3.10). A study page shows the app with one task at "
        "a time (Table 3.8), measures the time of each task and checks the answer. Afterwards participants fill in the "
        "System Usability Scale (SUS), ten standard statements that give a score from 0 to 100, and answer one open question: what should we improve? The full questionnaire and the tasks with their accepted answers are in the appendix."
        ' The study page is in English, so that all participants see the same texts.')
figure(FIG / "fig7_study_page.jpg", "The online study on a phone: welcome page, a task, and the SUS statements.", width=15)
tcaption("The five tasks. Together they cover the main features of the app.")
table(d, [["#", "Task", "Tests"],
          ["1", "Using the map, find the geosite closest to Budapest. What is its name?", "Map, map search"],
          ["2", "How many geosites are made of limestone?", "Search and filters"],
          ["3", "Open the Baradla Cave 'Dragon's Head' and follow its guided tour. What is shown at point 3?", "3D viewer, guided tour"],
          ["4", "Open the Teufelstisch and use the measuring tool: roughly how tall is the rock?", "Measuring"],
          ["5", "Who made the 3D model of the Kis-Gerecse limestone wall?", "Model creator and data"]],
      widths=[0.8, 11.2, 4.0])
para(d, "")
para(d, "We aim for about 20 participants from the three user groups; around 10 people usually find most usability "
        "problems (Sauro & Lewis, 2016). A small pilot in December led to two changes: task 1 is now answered by typing the site's name, and task 4 accepts answers from 8 to 20 m. For each task we report the success "
        "rate and the median time, and we compare the mean SUS score, with its 95 % confidence interval, with the "
        "average of 68 (Lewis, 2018; Sauro & Lewis, 2016). Giving a name or initials is optional; otherwise the page asks "
        "only for the user group and whether the person has used 3D models on websites before, and it sends the "
        "answers to a Google Form only at the end.")

# ------------------------------------------------------------------ 3.9 summary
h(d, "3.8 Summary", 2)
para(d, "Five platforms were compared on the same criteria, with the same test data and on the same computer, and "
        "three.js was chosen because it is fast and gives full control over the features visitors need. Eight "
        "geosites with openly licensed 3D models were selected, their texts checked against sources, and the models "
        "prepared in three sizes, so that a first view appears within about a second and phones get a lighter version. "
        "The prototype uses only free tools, is available in English and Hungarian and works offline at the sites.")
para(d, "The app was measured for loading time, smoothness and accessibility, and it is tested in a short online "
        "usability study with five tasks and the SUS in January 2027. The next chapter presents the results of the "
        "platform comparison and the speed tests; the chapter after it reports the usability study.")

# ------------------------------------------------------------------ references
h(d, "References", 2)
refs = [
    "Buckley, S. J., Howell, J. A., Naumann, N., Lewis, C., Chmielewska, M., Ringdal, K., Vanbiervliet, J., Tong, B., Mulelid-Tynes, O. S., Foster, D., Maxwell, G., & Pugsley, J. (2022). V3Geo: A cloud-based repository for virtual 3D models in geoscience. Geoscience Communication, 5, 67–82. https://doi.org/10.5194/gc-5-67-2022",
    "Google. (2026). Lighthouse (Version 13.9.1) [Computer software]. https://github.com/GoogleChrome/lighthouse",
    "Khronos Group. (2021). glTF 2.0 specification (Version 2.0.1). https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html",
    "Lemoine, W., & Wijnants, M. (2023). Progressive network streaming of textured meshes in the binary glTF 2.0 format. In Proceedings of the 28th International ACM Conference on 3D Web Technology (Web3D '23) (pp. 1–11). ACM. https://doi.org/10.1145/3611314.3615907",
    "Lewis, J. R. (2018). The System Usability Scale: Past, present, and future. International Journal of Human–Computer Interaction, 34(7), 577–590. https://doi.org/10.1080/10447318.2018.1455307",
    "Nesbit, P. R., Boulding, A., Hugenholtz, C., Durkin, P., & Hubbard, S. (2020). Visualization and sharing of 3D digital outcrop models to promote open science. GSA Today, 30(6), 4–10. https://doi.org/10.1130/GSATG425A.1",
    "Sauro, J., & Lewis, J. R. (2016). Quantifying the user experience: Practical statistics for user research (2nd ed.). Morgan Kaufmann.",
    "W3C. (2023). Web Content Accessibility Guidelines (WCAG) 2.2. World Wide Web Consortium. https://www.w3.org/TR/WCAG22/",
]
for r_ in refs:
    p = para(d, r_, size=9)
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.first_line_indent = Cm(-0.8)
para(d, "Software and data: three.js, Leaflet, Vite, glTF-Transform, Draco, qrcode, OpenStreetMap (map, Nominatim place search, OSRM routes), the nine 3D models and the "
        "site photos are listed with their licences in the appendix and on each site page.", size=9, italic=True)

# every table stays on one page together with its caption
for tb in d.tables:
    for row in tb.rows[:-1]:
        for cell in row.cells:
            for cp in cell.paragraphs:
                cp.paragraph_format.keep_with_next = True
for cp in d.paragraphs:
    if cp.text.startswith("Table 3."):
        cp.paragraph_format.keep_with_next = True

d.save(OUT)
from thesis_style import restyle
restyle(OUT)
print("saved", OUT)
