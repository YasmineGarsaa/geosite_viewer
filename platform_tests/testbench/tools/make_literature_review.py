"""Chapter 2 – Literature Review (writing/Literature_Review_Draft.docx).

Same layout as the methodology chapter (make_methodology.py). Figures: writing/figures/literature/.
Run:  python make_literature_review.py
"""
from pathlib import Path

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

from write_docs import new_doc, h, para

ROOT = Path(__file__).resolve().parents[4]
FIG = ROOT / "writing" / "figures" / "literature"
OUT = ROOT / "writing" / "Literature_Review_Draft.docx"

d = new_doc()
n_fig = [0]


def figure(path, caption, width=15):
    d.add_picture(str(path), width=Cm(width))
    d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    d.paragraphs[-1].paragraph_format.keep_with_next = True   # picture and caption stay on the same page
    n_fig[0] += 1
    c = d.add_paragraph()
    r = c.add_run(f"Figure 2.{n_fig[0]}. "); r.bold = True; r.font.size = Pt(9)
    r = c.add_run(caption); r.font.size = Pt(9); r.italic = True
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER


t = d.add_paragraph()
r = t.add_run("Chapter 2 – Literature Review"); r.bold = True; r.font.size = Pt(20); r.font.color.rgb = RGBColor(0x2B, 0x6A, 0x4A)

para(d, "This chapter reviews three areas that the thesis builds on: geoheritage and how it is communicated (2.1), "
        "the technologies that show 3D models in a web browser (2.2), and the methods used to evaluate usability "
        "(2.3). It ends with the gaps that this thesis addresses (2.4).")

# ------------------------------------------------------------------ 2.1
h(d, "2.1 Geoheritage and geotourism", 2)
h(d, "2.1.1 Definitions", 3)
para(d, "Geoheritage is the part of geodiversity that has scientific, educational, cultural or economic value: rock "
        "outcrops, landforms, minerals and fossil sites that record the history of the Earth. Its protection and "
        "promotion have gained attention over the last twenty years, above all through UNESCO Global Geoparks, which "
        "use geological heritage as a basis for sustainable development and geotourism.")
para(d, "Geotourism is sustainable tourism centred on geosites, with an emphasis on teaching visitors about what they "
        "see. Unlike general nature tourism, it focuses on the geological features of a place, so geoheritage is both "
        "a scientific resource and a public attraction. Any geoconservation strategy starts with an inventory of "
        "geosites and an assessment of their value and of the risk that they are damaged (Brilha, 2016).")

h(d, "2.1.2 Challenges in communicating geoheritage", 3)
para(d, "Geoheritage is hard to bring to non-specialists. Geological features often need expert knowledge to be "
        "understood, many geosites are remote or difficult to reach, and their scale, from small mineral structures to "
        "kilometre-wide outcrops, makes them hard to grasp without visual aids.")
para(d, "Traditional tools such as information boards, printed guides and museum exhibits cannot show "
        "three-dimensional relationships or how geological processes work. Digital tools, such as web maps, "
        "photogrammetric 3D models and immersive visualisation, open new ways of reaching a wider public (Martin et al., "
        "2014).")

h(d, "2.1.3 Digital promotion of geosites", 3)
para(d, "The first online geoheritage projects used two-dimensional web maps. Martin et al. (2014) built a multi-scale "
        "web map on the Google Maps API to share Swiss geosite inventories and showed that standard web technology can "
        "deliver geoheritage content without special software. Web maps help people find sites, but they cannot show "
        "the three-dimensional form of a geological feature.")
para(d, "More recent work adds 3D models. Pasquaré Mariotto and Bonali (2021) published drone photogrammetry models of "
        "five Icelandic magma outcrops on a website that works on phones, tablets and computers. The same group combined "
        "3D models of nine volcanic geosites on Santorini with a WebGIS for teaching (Pasquaré Mariotto et al., 2021). "
        "These studies offer a working framework for web-based 3D geosites, but they did not evaluate usability.")
para(d, "Cocal-Smith et al. (2023) created two digital products for the Thames Goldfield in New Zealand: a digital "
        "specimen collection and an ArcGIS StoryMap that combines 3D models of museum specimens with the history of "
        "mining in the region. Their work shows how a story and 3D models can be combined for a general audience. A "
        "review of ten years of geosite visualisation (3D models, VR and AR) found that interactive approaches "
        "were consistently well received by non-specialists (Pasquaré Mariotto et al., 2023).")
para(d, "Visitors' own phones are becoming the main screen for 3D geoheritage. Apopei (2026) built a free 'bring your "
        "own device' kiosk in which museum visitors control 3D models of rocks, minerals and fossils with their "
        "smartphones; in 81 % of the sessions visitors turned the models by moving the phone. In teaching, Bond and "
        "Cawood (2021) found that students chose the correct 3D interpretation of a geological structure more often "
        "with a virtual outcrop model (59 %) than with a geological map (50 %) or a field photograph (40 %), and saw "
        "virtual outcrops as an addition to fieldwork, not a replacement (Figure 2.1).")
figure(FIG / "fig1_timeline.png", "Key studies on web-based 3D geoheritage, 2014–2026. The field moved from 2D web maps "
       "to 3D models and repositories, and only recently to studies of how people actually use them.")

# ------------------------------------------------------------------ 2.2
h(d, "2.2 Web-based 3D technologies", 2)
h(d, "2.2.1 3D in the browser", 3)
para(d, "WebGL made hardware-accelerated 3D graphics part of the web standard, so interactive 3D can run in a web page "
        "without plugins. Before WebGL, 3D content needed plugins such as Flash or Java, which were hard to install and "
        "are no longer supported. WebGL works in all major browsers and on phones, and several geoscience tools are "
        "built on it, including Potree and Sketchfab (Nesbit et al., 2020) and V3Geo (Buckley et al., 2022).")
para(d, "Programming WebGL directly needs a lot of expertise, so higher-level libraries are used. three.js is the most "
        "widely used: it handles drawing, scenes, light and model loading, is open source (MIT licence) and is "
        "actively maintained. CesiumJS is an alternative built for geographic data, with a globe and geographic "
        "coordinates.")

h(d, "2.2.2 3D model formats", 3)
para(d, "The file format matters for the web. glTF and its binary form GLB, developed by the Khronos Group (2021), "
        "have become the standard for 3D on the web: they are compact, support realistic materials and are read by "
        "three.js, model-viewer and most 3D tools. OBJ and FBX are still common when models are made, but they are "
        "less efficient to send over the web.")
para(d, "Point clouds from LiDAR or drone scanning are usually stored as LAS or LAZ files. Potree, an open-source web "
        "viewer, shows very large point clouds in the browser by streaming them in tiles at several levels of detail "
        "(Nesbit et al., 2020).")

h(d, "2.2.3 Platforms for sharing 3D models in geoscience", 3)
para(d, "Nesbit et al. (2020) compared three platforms (Sketchfab, Potree and Unity) with a drone photogrammetry model "
        "of a Late Cretaceous river outcrop. They found a basic trade-off: browser platforms such as Sketchfab and Potree "
        "are easy to share and need no installation, but limit model size, resolution and features; game engines such "
        "as Unity are more flexible but need much more technical skill.")
para(d, "V3Geo (Buckley et al., 2022) is a repository: it offers cloud storage, a metadata scheme for geoscience and a "
        "web viewer for photogrammetry and laser-scan models. Its measuring tools, classification and public or private "
        "sharing suit researchers. Because it is made for geoscientists, it puts data quality and detailed metadata "
        "before the simple, guided experience that students, geotourists and the general public need.")
para(d, "What is missing is an easy-to-use browser viewer for geoheritage that is made for non-specialists. This gap "
        "is the main motivation for this thesis. Figure 2.2 shows the trade-off between ease of use and the freedom to "
        "build one's own features, and where our prototype ends up.")
figure(FIG / "fig2_platforms.png", "Ease of use for visitors versus freedom to build own features. three.js gives the "
       "most freedom but has no ready interface; adding a guided tour, measuring, a map and texts moves the prototype "
       "of this thesis into the target area. Positions are rough, based on Nesbit et al. (2020), Buckley et al. (2022) "
       "and our platform tests.", width=13)

h(d, "2.2.4 Delivering 3D models to phones", 3)
para(d, "Photogrammetric outcrop models are often tens of megabytes, with hundreds of thousands of triangles and large "
        "photo textures. On phones, both the download and the work of unpacking and drawing such files limit "
        "performance: Ponchio and Dellepiane (2016) showed that for web-based 3D, decoding speed matters as much as file "
        "size, especially on low-power devices. A common answer is to show a coarse version first and refine it while "
        "the user already interacts. Lemoine and Wijnants (2023) proposed progressive streaming of textured meshes in "
        "glTF, so that drawing can start before the whole file has arrived. Geoheritage studies rarely report loading "
        "times on phones, although most visitors will use one; we therefore measure them and use a small preview model "
        "and a lighter phone version (Chapter 3).")

# ------------------------------------------------------------------ 2.3
h(d, "2.3 Usability evaluation", 2)
h(d, "2.3.1 What usability means", 3)
para(d, "ISO 9241-11 (ISO, 2018) defines usability as the extent to which a product can be used by specified users to "
        "achieve specified goals with effectiveness, efficiency and satisfaction in a specified context of use. For web "
        "applications, usability evaluation asks how well the interface supports its users in real tasks (Unrau & "
        "Kray, 2020). A usable application asks less mental effort, leads to fewer errors and is more pleasant to use, "
        "which matters most when the users have no technical background.")
para(d, "Usability also includes accessibility. The Web Content Accessibility Guidelines (W3C, 2023) describe how web "
        "content can be used with a keyboard only, with a screen reader or with reduced motion. This is important for "
        "a 3D viewer, whose main content is a picture.")

h(d, "2.3.2 Task-based testing, in the lab or online", 3)
para(d, "In task-based testing, participants do realistic tasks with the application while their performance is "
        "recorded. Common measures are task success, time on task and the number of errors. In the lab, this is often "
        "combined with thinking aloud: participants say what they think while they work, which shows why they hesitate "
        "or make mistakes. Small groups are enough to find most problems; about 10 ± 2 participants are usually "
        "sufficient (Hwang & Salvendy, 2010).")
para(d, "Tests can also be run remotely, with participants working alone on their own devices while the software "
        "records times and answers. This reaches more people and real devices, but it gives less insight into why a "
        "task was difficult. Sauer et al. (2019) compared remote and field tests with lab tests on a website and on "
        "phones: under normal conditions the results did not differ, and differences appeared only when tasks were "
        "very demanding. For a short study of a public website, an unsupervised online test is therefore a "
        "reasonable choice.")
para(d, "Map-based applications add a difficulty. Unrau and Kray (2020) showed that WebGIS interfaces are harder to "
        "evaluate than ordinary websites, because users work with both normal controls and the map at the same time. "
        "Tasks that require using the map, as in our study, help to show such problems.")

h(d, "2.3.3 The System Usability Scale (SUS)", 3)
para(d, "The System Usability Scale (SUS) is the most widely used questionnaire for the overall usability of a system. "
        "It has ten statements, rated from 1 to 5, that alternate between positive and negative wording. The answers "
        "are turned into one score from 0 to 100; 68 is the average of many studies (Lewis, 2018) and scores above 80 "
        "are usually seen as good (Figure 2.3).")
para(d, "SUS is quick, free and works for any kind of system. Questionnaires with a similar structure have already "
        "been used for 3D geosite platforms (Hajdú & Pál, 2024). SUS is filled in right after the tasks, while the "
        "experience is still fresh. Benchmarks for the single statements (Lewis & Sauro, 2018) and statistical methods "
        "for small samples (Sauro & Lewis, 2016) help to interpret results from studies with few participants.")
figure(FIG / "fig3_sus_scale.png", "How SUS scores are usually read. 68 is the average of many studies and the target "
       "of this study; 68–80 counts as good and higher scores as excellent.", width=14)

h(d, "2.3.4 Usability studies of geoheritage applications", 3)
para(d, "Formal usability evaluation of geoheritage web applications is still rare. Most studies that build such "
        "platforms, including those in Section 2.1.3, describe the technology but do not test it with users. An "
        "exception is Hajdú and Pál (2024), who surveyed users of a 3D geosite website of the Bakony–Balaton UNESCO "
        "Global Geopark about its structure, model quality and usability. Of the 128 respondents, tourists and "
        "professionals of all ages, only half were satisfied with the model quality, and many missed annotations, an "
        "overview map and basic geological background. Their study confirms the interest in 3D geosite websites, but it "
        "used a questionnaire only, without tasks.")
para(d, "Because so little usability work exists in this field, this thesis contributes in two ways: it builds an "
        "easy-to-use 3D geoheritage web application, and it tests that application with tasks and the SUS, which leads "
        "to evidence-based recommendations for future platforms.")

# ------------------------------------------------------------------ 2.4
h(d, "2.4 Summary and research gap", 2)
para(d, "The literature shows a clear development: from 2D web maps of geosite inventories (Martin et al., 2014), "
        "through comparisons of platforms for sharing 3D models in geoscience (Nesbit et al., 2020), to the first 3D "
        "geosite websites for non-specialists (Pasquaré Mariotto & Bonali, 2021; Pasquaré Mariotto et al., 2021). "
        "Repositories such as V3Geo (Buckley et al., 2022) show what cloud-based 3D delivery can do, but they mainly "
        "serve researchers.")
para(d, "Three gaps stand out. First, existing 3D geoheritage platforms are either made for specialists, with complex "
        "interfaces and research metadata, or are simple demonstrations that were not designed for non-specialists. "
        "Second, no study has yet evaluated a 3D geoheritage web application with tasks and a standard usability "
        "questionnaire. Third, studies rarely report how quickly 3D geosite models load on phones, although phones are "
        "the device most visitors carry (Apopei, 2026).")
para(d, "This thesis addresses these gaps. We design and build an easy-to-use web application for exploring 3D "
        "geosite models, aimed at geotourists, geoscience students and the general public; we measure its loading times "
        "on computers and phones; and we evaluate it with an online usability study that combines tasks with the "
        "System Usability Scale.")

# ------------------------------------------------------------------ references
h(d, "References", 2)
REFS = [
    "Apopei, A. I. (2026). GYRO3DSCOPE: A bring your own device interactive kiosk for enhancing 3D geoheritage engagement. Heritage, 9(7), 283. https://doi.org/10.3390/heritage9070283",
    "Bond, C. E., & Cawood, A. J. (2021). A role for virtual outcrop models in blended learning – improved 3D thinking and positive perceptions of learning. Geoscience Communication, 4, 233–244. https://doi.org/10.5194/gc-4-233-2021",
    "Brilha, J. (2016). Inventory and quantitative assessment of geosites and geodiversity sites: A review. Geoheritage, 8(2), 119–134. https://doi.org/10.1007/s12371-014-0139-3",
    "Buckley, S. J., Howell, J. A., Naumann, N., Lewis, C., Chmielewska, M., Ringdal, K., Vanbiervliet, J., Tong, B., Mulelid-Tynes, O. S., Foster, D., Maxwell, G., & Pugsley, J. (2022). V3Geo: A cloud-based repository for virtual 3D models in geoscience. Geoscience Communication, 5, 67–82. https://doi.org/10.5194/gc-5-67-2022",
    "Cocal-Smith, V., Hinchliffe, G., & Petterson, M. G. (2023). Digital tools for the promotion of geological and mining heritage: Case study from the Thames Goldfield, Aotearoa, New Zealand. Geosciences, 13(8), 253. https://doi.org/10.3390/geosciences13080253",
    "Hajdú, E., & Pál, M. (2024). What do people think about 3D geosite models? EGU General Assembly 2024. https://doi.org/10.5194/egusphere-egu24-1370",
    "Hwang, W., & Salvendy, G. (2010). Number of people required for usability evaluation: The 10±2 rule. Communications of the ACM, 53(5), 130–133. https://doi.org/10.1145/1735223.1735255",
    "ISO. (2018). ISO 9241-11:2018 Ergonomics of human-system interaction – Part 11: Usability: Definitions and concepts. International Organization for Standardization.",
    "Khronos Group. (2021). glTF 2.0 specification (Version 2.0.1). https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html",
    "Lemoine, W., & Wijnants, M. (2023). Progressive network streaming of textured meshes in the binary glTF 2.0 format. In Proceedings of the 28th International ACM Conference on 3D Web Technology (Web3D '23) (pp. 1–11). ACM. https://doi.org/10.1145/3611314.3615907",
    "Lewis, J. R. (2018). The System Usability Scale: Past, present, and future. International Journal of Human–Computer Interaction, 34(7), 577–590. https://doi.org/10.1080/10447318.2018.1455307",
    "Lewis, J. R., & Sauro, J. (2018). Item benchmarks for the System Usability Scale. Journal of Usability Studies, 13(3), 158–167.",
    "Martin, S., Reynard, E., Pellitero Ondicol, R., & Ghiraldi, L. (2014). Multi-scale web mapping for geoheritage visualisation and promotion. Geoheritage, 6, 141–148. https://doi.org/10.1007/s12371-014-0102-3",
    "Nesbit, P. R., Boulding, A., Hugenholtz, C., Durkin, P., & Hubbard, S. (2020). Visualization and sharing of 3D digital outcrop models to promote open science. GSA Today, 30(6), 4–10. https://doi.org/10.1130/GSATG425A.1",
    "Pasquaré Mariotto, F., Antoniou, V., Drymoni, K., Bonali, F. L., Nomikou, P., Fallati, L., Karatzaferis, O., & Vlasopoulos, O. (2021). Virtual geosite communication through a WebGIS platform: A case study from Santorini Island (Greece). Applied Sciences, 11(12), 5466. https://doi.org/10.3390/app11125466",
    "Pasquaré Mariotto, F., & Bonali, F. L. (2021). Virtual geosites as innovative tools for geoheritage popularization: A case study from Eastern Iceland. Geosciences, 11(4), 149. https://doi.org/10.3390/geosciences11040149",
    "Pasquaré Mariotto, F., Corti, N., & Drymoni, K. (2023). Advanced technologies for geosite visualization and valorization: A review. Applied Sciences, 13(9), 5598. https://doi.org/10.3390/app13095598",
    "Ponchio, F., & Dellepiane, M. (2016). Multiresolution and fast decompression for optimal web-based rendering. Graphical Models, 88, 1–11. https://doi.org/10.1016/j.gmod.2016.09.002",
    "Sauer, J., Sonderegger, A., Heyden, K., Biller, J., Klotz, J., & Uebelbacher, A. (2019). Extra-laboratorial usability tests: An empirical comparison of remote and classical field testing with lab testing. Applied Ergonomics, 74, 85–96. https://doi.org/10.1016/j.apergo.2018.08.011",
    "Sauro, J., & Lewis, J. R. (2016). Quantifying the user experience: Practical statistics for user research (2nd ed.). Morgan Kaufmann.",
    "Unrau, R., & Kray, C. (2020). Enhancing usability evaluation of web-based geographic information systems (WebGIS) with visual analytics. LIPIcs: GIScience 2021, 177, 15:1–15:16. https://doi.org/10.4230/LIPICS.GISCIENCE.2021.I.15",
    "W3C. (2023). Web Content Accessibility Guidelines (WCAG) 2.2. World Wide Web Consortium. https://www.w3.org/TR/WCAG22/",
]
for ref in REFS:
    p = para(d, ref, size=9.5)
    p.paragraph_format.left_indent = Cm(1); p.paragraph_format.first_line_indent = Cm(-1)

d.save(OUT)
from thesis_style import restyle
restyle(OUT)
print("written", OUT)
