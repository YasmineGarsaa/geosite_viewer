"""Chapter 1 – Introduction (writing/Chapter1_Introduction.docx). Same layout as the other chapters.
Run:  python make_chapter1.py
"""
from pathlib import Path

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

from write_docs import new_doc, table, h, para

ROOT = Path(__file__).resolve().parents[4]
FIG = ROOT / "writing" / "figures" / "introduction"
OUT = ROOT / "writing" / "Chapter1_Introduction.docx"

d = new_doc()
n_fig, n_tab = [0], [0]


def figure(path, caption, width=15):
    d.add_picture(str(path), width=Cm(width))
    d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    d.paragraphs[-1].paragraph_format.keep_with_next = True
    n_fig[0] += 1
    c = d.add_paragraph()
    r = c.add_run(f"Figure 1.{n_fig[0]}. "); r.bold = True; r.font.size = Pt(9)
    r = c.add_run(caption); r.font.size = Pt(9); r.italic = True
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER


def tcaption(text):
    n_tab[0] += 1
    c = d.add_paragraph()
    c.paragraph_format.keep_with_next = True
    r = c.add_run(f"Table 1.{n_tab[0]}. "); r.bold = True; r.font.size = Pt(9)
    r = c.add_run(text); r.font.size = Pt(9); r.italic = True


t = d.add_paragraph()
r = t.add_run("Chapter 1 – Introduction"); r.bold = True; r.font.size = Pt(20); r.font.color.rgb = RGBColor(0x2B, 0x6A, 0x4A)

# ------------------------------------------------------------------ 1.1
h(d, "1.1 Background", 2)
para(d, "Geosites are places where rocks and landforms show how the Earth has changed: a fold in a sea cliff, a cave "
        "full of dripstone, a sandstone pillar shaped by weathering. Many of them are protected and promoted as "
        "geoheritage, for example in UNESCO Global Geoparks, because they matter for science, teaching and tourism "
        "(Brilha, 2016). Yet geosites are often remote or hard to reach, and their meaning is not obvious to someone "
        "without geological training.")
para(d, "3D models offer a way to bring these places to more people. With photogrammetry, a series of photos from a "
        "phone or a drone becomes a textured 3D model that can be turned and measured on a screen. Many such "
        "models of outcrops and landforms are already shared online (Buckley et al., 2022), and modern web browsers can show them without "
        "any installation. Visitors increasingly carry the screen with them: their own phone (Apopei, 2026).")

# ------------------------------------------------------------------ 1.2
h(d, "1.2 Problem", 2)
para(d, "The tools that show these models are mostly made for specialists. Research repositories such as V3Geo "
        "focus on data quality and detailed metadata, while general 3D platforms such as Sketchfab show the model but "
        "little of its geology (Nesbit et al., 2020; Buckley et al., 2022). Users of a Hungarian geopark website "
        "missed exactly what a non-specialist needs: explanations on the model, an overview map and basic geological "
        "background (Hajdú & Pál, 2024).")
para(d, "Two further gaps stand out in the literature. First, few 3D geoheritage websites have been "
        "tested with their users in a structured way. Second, studies rarely report how long the models take to load "
        "on a phone, although large photogrammetry models can take a long time to download on a mobile connection. "
        "At the sites themselves, mobile coverage is often weak, so a website that only works online is of little help there.")

# ------------------------------------------------------------------ 1.3
h(d, "1.3 Aim and research questions", 2)
para(d, "The aim of this thesis is to design, build and evaluate an easy-to-use web application for exploring 3D "
        "geosite models, aimed at geotourists, geoscience students and the general public. The thesis answers three "
        "research questions (Table 1.1).")
tcaption("Research questions and where they are answered.")
table(d, [["", "Research question", "Answered in"],
          ["RQ1", "Which web platform is most suitable for showing 3D geosite models to non-specialists, judged on "
                  "measurable criteria?", "Platform comparison"],
          ["RQ2", "How can such an application be built so that the models load quickly and can be understood on "
                  "phones and computers?", "Methodology, prototype results"],
          ["RQ3", "How usable do the intended users find the application?", "Usability study"]],
      widths=[1.2, 11.3, 3.5])
para(d, "")
para(d, "To answer them, we compared five platforms with the same data and criteria, built a prototype with the "
        "chosen platform and measured its speed; we then evaluate it in an online usability study with tasks and the System "
        "Usability Scale. The prototype, Geosite Viewer, is online and shows eight geosites, four of them in Hungary "
        "(Figure 1.1).")
figure(FIG / "fig1_app_home.jpg", "Home page of the prototype, Geosite Viewer (yasminegarsaa.github.io/geosite_viewer).",
       width=15)
para(d, "The thesis delivers four results:")
for item in ["a reproducible comparison of five web platforms for 3D geosite models, with measured loading times and frame rates;",
             "an open-source web application, in English and Hungarian, that also works offline and can be opened from QR codes at the sites;",
             "a simple, repeatable workflow for preparing large 3D models for phones, described step by step in the project repository;",
             "a usability evaluation of the application with tasks and the System Usability Scale."]:
    d.add_paragraph(item, style="List Bullet")

# ------------------------------------------------------------------ 1.4
h(d, "1.4 Scope", 2)
para(d, "The thesis uses only free, openly licensed data: the geosite models come from Sketchfab under CC BY licences, "
        "and no models were made for this work. It covers eight geosites in Hungary and elsewhere in Europe and focuses "
        "on 3D meshes; LiDAR point clouds were part of the platform tests but not of the prototype. The application runs "
        "in a web browser, in English and Hungarian, without user accounts and without uploading models to a server. "
        "Visitors can open their own model on their device, but sharing it with others is outside the scope. The "
        "usability study is a short, unsupervised online study with about 20 participants.")

# ------------------------------------------------------------------ 1.5
h(d, "1.5 Structure of the thesis", 2)
para(d, "After this introduction, the literature review covers geoheritage communication, web-based 3D technologies "
        "and usability evaluation. The methodology then describes the platform comparison, the requirements, the "
        "preparation of the models, the prototype, the speed measurements and the usability study. The results follow "
        "in two chapters: first the platform comparison and the technical results of the prototype, then the usability "
        "study. The last chapter discusses the results, answers the research questions and gives recommendations for "
        "future work.")

# ------------------------------------------------------------------ references
h(d, "References", 2)
REFS = [
    "Apopei, A. I. (2026). GYRO3DSCOPE: A bring your own device interactive kiosk for enhancing 3D geoheritage engagement. Heritage, 9(7), 283. https://doi.org/10.3390/heritage9070283",
    "Brilha, J. (2016). Inventory and quantitative assessment of geosites and geodiversity sites: A review. Geoheritage, 8(2), 119–134. https://doi.org/10.1007/s12371-014-0139-3",
    "Buckley, S. J., Howell, J. A., Naumann, N., Lewis, C., Chmielewska, M., Ringdal, K., Vanbiervliet, J., Tong, B., Mulelid-Tynes, O. S., Foster, D., Maxwell, G., & Pugsley, J. (2022). V3Geo: A cloud-based repository for virtual 3D models in geoscience. Geoscience Communication, 5, 67–82. https://doi.org/10.5194/gc-5-67-2022",
    "Hajdú, E., & Pál, M. (2024). What do people think about 3D geosite models? EGU General Assembly 2024. https://doi.org/10.5194/egusphere-egu24-1370",
    "Nesbit, P. R., Boulding, A., Hugenholtz, C., Durkin, P., & Hubbard, S. (2020). Visualization and sharing of 3D digital outcrop models to promote open science. GSA Today, 30(6), 4–10. https://doi.org/10.1130/GSATG425A.1",
]
for ref in REFS:
    p = para(d, ref, size=9.5)
    p.paragraph_format.left_indent = Cm(1); p.paragraph_format.first_line_indent = Cm(-1)

d.save(OUT)
from thesis_style import restyle
restyle(OUT)
print("written", OUT)
