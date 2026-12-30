"""Chapter 6 – Discussion and conclusion (writing/Chapter6_Discussion_and_Conclusion.docx).

First draft (27 Dec 2026), written before the usability study: the parts that need the study results are
marked [After the study: ...] and are completed once Chapter 5 exists.
Run:  python make_chapter6.py
"""
from pathlib import Path

from docx.shared import Cm, Pt, RGBColor

from write_docs import new_doc, h, para, bullet

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "writing" / "Chapter6_Discussion_and_Conclusion.docx"

d = new_doc()


def todo(text):
    para(d, f"[After the study: {text}]", italic=True)


t = d.add_paragraph()
r = t.add_run("Chapter 6 – Discussion and conclusion"); r.bold = True; r.font.size = Pt(20); r.font.color.rgb = RGBColor(0x2B, 0x6A, 0x4A)
para(d, "This chapter answers the three research questions set in the introduction, compares the results with earlier work, "
        "names the limits of the study and suggests what could be done next.")

# ------------------------------------------------------------------ 6.1
h(d, "6.1 Answers to the research questions", 2)
para(d, "Which web platform is most suitable for showing 3D geosite models to non-specialists? For textured "
        "meshes, the speed tests did not separate the open platforms: three.js and model-viewer showed the models in "
        "under a second and drew them at 60 frames per second. The choice therefore rests on what "
        "visitors need around the model. A guided tour, labels, measuring, a map and offline use are easier to build "
        "with three.js, at the cost of more programming. model-viewer is a good choice for a team that only wants "
        "to show a model with a few labels, and Potree is needed only for large LiDAR point clouds. For this "
        "thesis, three.js is the most suitable platform.", bold_lead="RQ1. ")
para(d, "How can such an application be built so that the models load quickly and can be understood on phones "
        "and computers? Three measures made the biggest difference. First, every model exists in three sizes: a "
        "small preview that appears within about a second, a lighter phone version and a full version. Together "
        "with compression this made the files 3 to 11 times smaller. Second, the page itself loads "
        "before the 3D code, so visitors can read about the site while the model arrives. Third, the model is "
        "explained step by step in a short guided tour, with a map, a search and a Geology tab for background. "
        "Offline use and QR codes make the app useful at the sites, where the mobile connection is often weak.",
     bold_lead="RQ2. ")
para(d, "How usable do the intended users find the application?", bold_lead="RQ3. ")
todo("SUS mean and interval compared with 68, share of tasks solved, the hardest task and why, differences "
     "between students and other visitors and between phones and computers (from the usability study).")

# ------------------------------------------------------------------ 6.2
h(d, "6.2 Comparison with earlier work", 2)
para(d, "Nesbit et al. (2020) described a trade-off between browser platforms, which are easy to share but "
        "limited, and game engines, which are flexible but need much more skill. Our results show that this "
        "trade-off has become smaller: an open JavaScript library such as three.js runs in any browser and still "
        "allows the features we needed. The price is the programming work, which a geopark would have to pay for "
        "or share.")
para(d, "Repositories such as V3Geo serve researchers with detailed metadata (Buckley et al., 2022), and Sketchfab "
        "is often used to share virtual geosites with the public (Pasquaré Mariotto & Bonali, 2021). Visitors of a "
        "Hungarian geopark website asked for explanations on the model, an overview map and basic geological "
        "background (Hajdú & Pál, 2024). The prototype offers exactly these three things, which neither kind of "
        "platform provides on its own.")
para(d, "Apopei (2026) showed that visitors are willing to use their own phones at a geosite. Our loading tests "
        "show why this needs care: on a slow connection a full model can take close to a minute. "
        "Progressive streaming of a single model is one answer (Lemoine & Wijnants, 2023); three separate files "
        "and offline saving are a simpler one that works on any web host.")
todo("compare the SUS score with other geoheritage or WebGIS studies, if they report one, and with the "
     "benchmarks of Lewis (2018).")

# ------------------------------------------------------------------ 6.3
h(d, "6.3 Limitations", 2)
para(d, "The speed tests were made on one laptop with a simulated network and phone. Real phones, especially "
        "older ones, will be slower. Only five platforms were compared; others, such as CesiumJS or Babylon.js, "
        "could give different results. The usability study was short and unsupervised, so it shows which tasks "
        "failed but not always why; remote tests find fewer problems than tests in the lab, although the ratings "
        "are similar (Sauer et al., 2019). With about 20 participants, differences between groups are only "
        "tendencies.")
para(d, "All models came from Sketchfab, so their quality and scale depend on their creators, and they carry no "
        "position or direction. For this reason they cannot be placed exactly in the real landscape, for example "
        "on a terrain model or in Google Earth. Finally, the site texts were checked against published sources "
        "but not reviewed by a geologist.")

# ------------------------------------------------------------------ 6.4
h(d, "6.4 Future work", 2)
para(d, "Several directions follow from these limits:")
bullet(d, " try the app at a Hungarian geosite with the QR signs, with a real mobile connection and in daylight.", "Field test:")
bullet(d, " watch a few people think aloud while they use the app, to understand why tasks fail.", "Supervised sessions:")
bullet(d, " the code keeps the loading of data in one place, so the models could later come from a faculty server, "
          "where staff add new geosites without changing the app.", "Server:")
bullet(d, " use models with GPS positions, so they can be placed on a terrain model of the surrounding landscape.",
       "Georeferenced models:")
bullet(d, " add LiDAR point clouds with Potree, and more languages for international visitors.", "More data:")

# ------------------------------------------------------------------ 6.5
h(d, "6.5 Conclusion", 2)
para(d, "This thesis set out to build an easy-to-use web application for exploring 3D geosite models and to test "
        "it with its users. A comparison of five platforms with the same data showed that, for meshes, the open "
        "platforms are equally fast, so the choice rests on features: three.js was chosen. The resulting prototype, "
        "Geosite Viewer, shows eight geosites in English and Hungarian, loads a first view within about a second, "
        "explains each site in a short guided tour and works offline at the sites. Everything is built from free "
        "tools and openly licensed models, and the code and the preparation steps are public, so other geoparks "
        "can reuse them.")
todo("one or two sentences on the usability result and what it means for geoparks.")

h(d, "References", 2)
for r_ in [
    "Apopei, A. I. (2026). GYRO3DSCOPE: A bring your own device interactive kiosk for enhancing 3D geoheritage engagement. Heritage, 9(7), 283. https://doi.org/10.3390/heritage9070283",
    "Buckley, S. J., Howell, J. A., Naumann, N., Lewis, C., Chmielewska, M., Ringdal, K., Vanbiervliet, J., Tong, B., Mulelid-Tynes, O. S., Foster, D., Maxwell, G., & Pugsley, J. (2022). V3Geo: A cloud-based repository for virtual 3D models in geoscience. Geoscience Communication, 5, 67–82. https://doi.org/10.5194/gc-5-67-2022",
    "Hajdú, E., & Pál, M. (2024). What do people think about 3D geosite models? EGU General Assembly 2024. https://doi.org/10.5194/egusphere-egu24-1370",
    "Lemoine, W., & Wijnants, M. (2023). Progressive network streaming of textured meshes in the binary glTF 2.0 format. In Proceedings of the 28th International ACM Conference on 3D Web Technology (Web3D '23) (pp. 1–11). ACM. https://doi.org/10.1145/3611314.3615907",
    "Lewis, J. R. (2018). The System Usability Scale: Past, present, and future. International Journal of Human–Computer Interaction, 34(7), 577–590. https://doi.org/10.1080/10447318.2018.1455307",
    "Nesbit, P. R., Boulding, A., Hugenholtz, C., Durkin, P., & Hubbard, S. (2020). Visualization and sharing of 3D digital outcrop models to promote open science. GSA Today, 30(6), 4–10. https://doi.org/10.1130/GSATG425A.1",
    "Pasquaré Mariotto, F., & Bonali, F. L. (2021). Virtual geosites as innovative tools for geoheritage popularization: A case study from Eastern Iceland. Geosciences, 11(4), 149. https://doi.org/10.3390/geosciences11040149",
    "Sauer, J., Sonderegger, A., Heyden, K., Biller, J., Klotz, J., & Uebelbacher, A. (2019). Extra-laboratorial usability tests: An empirical comparison of remote and classical field testing with lab testing. Applied Ergonomics, 74, 85–96. https://doi.org/10.1016/j.apergo.2018.08.011",
]:
    p = para(d, r_, size=9)
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.first_line_indent = Cm(-0.8)

d.save(OUT)
from thesis_style import restyle
restyle(OUT)
print("saved", OUT)
