"""Update writing/Chapter2_Literature_Review.docx (18 Dec 2026): new sources on phones/education, web 3D delivery,
usability methods and accessibility; references list extended. Existing text and figures are kept.
RUN ONCE ONLY (it inserts text); the reference order was then corrected to APA by hand (Lewis before Lewis & Sauro,
Pasquaré Mariotto papers by second author)."""
import copy, re
from pathlib import Path
import docx
from docx.text.paragraph import Paragraph

DOC = Path(__file__).resolve().parents[4] / "writing" / "Chapter2_Literature_Review.docx"
d = docx.Document(DOC)
P = d.paragraphs


def find(start):
    hits = [p for p in d.paragraphs if p.text.strip().startswith(start)]
    assert len(hits) == 1, (start, len(hits))
    return hits[0]


def after(par, text, like=None):
    """Insert a paragraph after par, formatted like `like` (default: par)."""
    src = like or par
    new = copy.deepcopy(src._p)
    for r in new.findall(".//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}r"):
        new.remove(r) if r.getparent() is new else r.getparent().remove(r)
    par._p.addnext(new)
    np = Paragraph(new, par._parent)
    np.add_run(text)
    return np


def replace(par, old, new):
    t = par.text
    assert old in t, old
    for r in par.runs[1:]:
        r._r.getparent().remove(r._r)
    par.runs[0].text = t.replace(old, new)


body = find("Geoheritage refers to")            # a normal body paragraph to copy the format from

replace(find("DRAFT"), "DRAFT — November 2026", "DRAFT — November 2026, updated December 2026")

# 1.3 phones as the main screen; education
p = find("Cocal-Smith et al. (2023) took")
p = after(p, "Visitors' own phones are becoming the main screen for 3D geoheritage. Apopei (2026) built a free "
             "'bring your own device' kiosk in which museum visitors control 3D models of rocks, minerals and fossils "
             "with their smartphones; in most sessions (81 %) visitors turned the models by moving the phone. For "
             "teaching, Bond and Cawood (2021) found that participants chose the correct 3D interpretation of a "
             "geological structure more often with a virtual outcrop model (59 %) than with a geological map (50 %) or "
             "a field photograph (40 %), and saw virtual outcrops as an addition to fieldwork, not a replacement.", body)

# 2.4 delivering 3D models to phones (new sub-section before chapter 3)
h3 = find("3. Usability Evaluation Methods")
h24 = copy.deepcopy(find("2.3 Platforms for 3D model sharing")._p)
h3._p.addprevious(h24)
hp = Paragraph(h24, h3._parent)
for r in hp.runs[1:]:
    r._r.getparent().remove(r._r)
hp.runs[0].text = "2.4 Delivering 3D models to phones"
after(hp, "Photogrammetric outcrop models are often tens of megabytes, with hundreds of thousands of triangles and "
          "large photo textures. On phones, both the download and the work needed to unpack and draw such files limit "
          "performance: Ponchio and Dellepiane (2016) showed that for web-based 3D, decoding speed matters as much as "
          "file size, especially on low-power devices. A common answer is to show a coarse version first and refine it "
          "while the user already interacts. Lemoine and Wijnants (2023) proposed progressive streaming of textured "
          "meshes in the binary glTF 2.0 format (Khronos Group, 2021), so that drawing can start before the whole file "
          "has arrived. Geoheritage studies rarely report loading times on phones, although most visitors will use one; "
          "the present thesis therefore measures them and uses a small preview model and device-specific versions "
          "(Chapter 3).", body)

# 3.1 ISO year + accessibility
p = find("Usability is formally defined")
replace(p, "ISO 9241-11 as", "ISO 9241-11 (ISO, 2018) as")
after(p, "Usability also includes accessibility. The Web Content Accessibility Guidelines (W3C, 2023) describe how "
         "web content can be used with a keyboard only, with a screen reader or with reduced motion, which matters "
         "for an interactive 3D viewer whose main content is a picture.", body)

# 3.2 think-aloud and sample size
p = find("The concurrent think-aloud protocol")
replace(p, "of usability problems in an interface.",
        "of usability problems in an interface; about 10 ± 2 participants are usually enough (Hwang & Salvendy, 2010).")
after(p, "Think-aloud protocols differ in how much the researcher intervenes. Alhadreti and Mayhew (2018) compared "
         "three such variants; the present study uses the classic variant, in which the researcher only reminds "
         "participants to keep talking.", body)

# 3.3 SUS sources
p = find("The System Usability Scale (SUS) is a widely")
replace(p, "where a score of 68 is considered average", "where a score of 68 is considered average (Lewis, 2018)")
p = find("SUS is technology-agnostic")
after(p, "Benchmarks for the individual SUS items (Lewis & Sauro, 2018) and statistical methods for small samples "
         "(Sauro & Lewis, 2016) help to interpret results from studies with few participants.", body)

# 4 summary: third gap
p = find("Two gaps are consistently evident")
replace(p, "Two gaps are consistently evident", "Three gaps are evident")
p = after(p, "Third, studies rarely report how quickly 3D geosite models load on phones, although phones are the "
             "device most visitors carry (Apopei, 2026).", body)
p = find("The present thesis addresses both gaps")
replace(p, "addresses both gaps", "addresses these gaps")
replace(p, "and the System Usability Scale.", "and the System Usability Scale, and by measuring loading times on computers and phones.")

# references: add and sort
NEW = [
 "Alhadreti, O., & Mayhew, P. (2018). Rethinking thinking aloud: A comparison of three think-aloud protocols. In Proceedings of the 2018 CHI Conference on Human Factors in Computing Systems (pp. 1–12). ACM. https://doi.org/10.1145/3173574.3173618",
 "Apopei, A. I. (2026). GYRO3DSCOPE: A bring your own device interactive kiosk for enhancing 3D geoheritage engagement. Heritage, 9(7), 283. https://doi.org/10.3390/heritage9070283",
 "Bond, C. E., & Cawood, A. J. (2021). A role for virtual outcrop models in blended learning – improved 3D thinking and positive perceptions of learning. Geoscience Communication, 4, 233–244. https://doi.org/10.5194/gc-4-233-2021",
 "Hwang, W., & Salvendy, G. (2010). Number of people required for usability evaluation: The 10±2 rule. Communications of the ACM, 53(5), 130–133. https://doi.org/10.1145/1735223.1735255",
 "ISO. (2018). ISO 9241-11:2018 Ergonomics of human-system interaction – Part 11: Usability: Definitions and concepts. International Organization for Standardization.",
 "Khronos Group. (2021). glTF 2.0 specification. https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html",
 "Lemoine, W., & Wijnants, M. (2023). Progressive network streaming of textured meshes in the binary glTF 2.0 format. In Proceedings of the 28th International ACM Conference on 3D Web Technology (Web3D '23) (pp. 1–11). ACM. https://doi.org/10.1145/3611314.3615907",
 "Lewis, J. R. (2018). The System Usability Scale: Past, present, and future. International Journal of Human–Computer Interaction, 34(7), 577–590. https://doi.org/10.1080/10447318.2018.1455307",
 "Lewis, J. R., & Sauro, J. (2018). Item benchmarks for the System Usability Scale. Journal of Usability Studies, 13(3), 158–167.",
 "Ponchio, F., & Dellepiane, M. (2016). Multiresolution and fast decompression for optimal web-based rendering. Graphical Models, 88, 1–11. https://doi.org/10.1016/j.gmod.2016.09.002",
 "Sauro, J., & Lewis, J. R. (2016). Quantifying the user experience: Practical statistics for user research (2nd ed.). Morgan Kaufmann.",
 "W3C. (2023). Web Content Accessibility Guidelines (WCAG) 2.2. World Wide Web Consortium. https://www.w3.org/TR/WCAG22/",
]
refs_head = find("References")
refs = []
p = refs_head._p.getnext()
while p is not None and p.tag.endswith("}p"):
    par = Paragraph(p, refs_head._parent)
    if par.text.strip(): refs.append(par)
    p = p.getnext()
template = refs[0]
existing = {r.text.strip() for r in refs}
texts = sorted(existing | set(NEW), key=lambda t: re.sub(r"[^a-z0-9 ]", "", t.lower()))
for r in refs[1:]:
    r._p.getparent().remove(r._p)
for r in template.runs[1:]:
    r._r.getparent().remove(r._r)
template.runs[0].text = texts[0]
last = template
for t in texts[1:]:
    last = after(last, t)
d.save(DOC)
print("saved", DOC, "references:", len(texts))
