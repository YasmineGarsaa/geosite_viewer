"""Full thesis draft: title page, abstract, contents, all chapters, one reference list.

Run:  python make_full_draft.py   -> working_docs/Thesis_Full_Draft.docx (+ .pdf)
Needs Microsoft Word (it joins the chapters, so figures and tables stay as they are). Close Word first.
The chapters themselves are not changed: each one is copied, its own reference list is taken out, and all
references are merged, without duplicates, into one list at the end. A missing chapter gets a placeholder page.
"""
import re
import subprocess
import tempfile
from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.shared import Cm, Pt, RGBColor

from write_docs import new_doc, h, para

ROOT = Path(__file__).resolve().parents[4]
W = ROOT / "writing"
OUT = ROOT / "working_docs" / "Thesis_Full_Draft.docx"
TITLE = "Interactive Web-Based 3D Geoheritage Visualization"
SUBTITLE = "Platform Selection and Usability Evaluation"
CHAPTERS = ["Chapter1_Introduction", "Chapter2_Literature_Review", "Chapter3_Methodology",
            "Chapter4_Platform_and_Prototype", "Chapter5_Usability_Study", "Chapter6_Discussion_and_Conclusion"]
ABSTRACT = (
    "Many geosites are now documented as 3D models, but the tools that show them online are mostly made for "
    "specialists. This thesis designs, builds and evaluates an easy-to-use web application for exploring 3D "
    "geosite models, aimed at geotourists, geoscience students and the general public. Five web platforms were "
    "compared with the same data and measurable criteria. For textured meshes, three.js and model-viewer were "
    "equally fast and smooth, so three.js was chosen for the features it allows. The prototype, Geosite Viewer, "
    "shows eight geosites in Hungary and elsewhere in Europe, in English and Hungarian, with a guided tour, a map, "
    "a measuring tool, QR codes and offline use. Each model was prepared in three sizes, which made the files 3 to "
    "11 times smaller and lets a first view appear within about a second. [After the study: one or two sentences "
    "on the usability study – participants, share of tasks solved, SUS score compared with 68.] The application "
    "uses only free tools and openly licensed models, and its code and preparation steps are public.")
KEYWORDS = "geoheritage, geosites, 3D models, web application, three.js, usability, System Usability Scale"

tmp = Path(tempfile.mkdtemp(prefix="fulldraft-"))
refs, notes, parts = {}, [], []

# ------------------------------------------------------------------ chapters without their reference lists
for i, name in enumerate(CHAPTERS, 1):
    f = W / f"{name}.docx"
    if not f.exists():
        d = new_doc()
        h(d, f"Chapter {i} – {name.split('_', 1)[1].replace('_', ' ').capitalize()}", 1)
        para(d, "[This chapter is written after the usability study in January 2027.]", italic=True)
        d.save(tmp / f"{i}.docx"); parts.append(tmp / f"{i}.docx")
        continue
    d = Document(f)
    ps = d.paragraphs
    first = next(p for p in ps if p.text.strip())
    text = first.text
    for r in first.runs[1:]:
        r._r.getparent().remove(r._r)
    first.style = d.styles["Heading 1"]
    first.runs[0].text = text
    first.runs[0].font.size = None
    k = next((j for j, p in enumerate(ps) if p.text.strip() == "References"), None)
    if k is not None:
        for p in ps[k:]:
            t = p.text.strip()
            if t and t != "References":
                if t.startswith("Software and data"):
                    notes.append(t)
                else:
                    key = re.sub(r"\W+", "", t.split(").")[0].lower())   # authors + year
                    refs.setdefault(key, t)
            p._p.getparent().remove(p._p)
    d.save(tmp / f"{i}.docx"); parts.append(tmp / f"{i}.docx")

# ------------------------------------------------------------------ front matter
d = new_doc()
for _ in range(6):
    d.add_paragraph()
for text, size, bold in [(TITLE, 24, True), (SUBTITLE, 16, False), ("", 12, False), ("Master's thesis", 13, False),
                         ("Yasmine Garsaa", 14, True), ("", 12, False), ("[University, faculty and programme]", 12, False),
                         ("Supervisor: [name]", 12, False), ("", 12, False), (f"Draft, {date.today():%d %B %Y}", 11, False)]:
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text); r.font.size = Pt(size); r.bold = bold
    if size >= 16:
        r.font.color.rgb = RGBColor(0x2B, 0x6A, 0x4A)
d.paragraphs[-1].add_run().add_break(WD_BREAK.PAGE)
h(d, "Abstract", 1)
para(d, ABSTRACT)
para(d, KEYWORDS, bold_lead="Keywords: ")
d.paragraphs[-1].add_run().add_break(WD_BREAK.PAGE)
p = d.add_paragraph(); r = p.add_run("Contents"); r.bold = True; r.font.size = Pt(16); r.font.color.rgb = RGBColor(0x2B, 0x6A, 0x4A)
d.add_paragraph("TOC_HERE")
d.save(tmp / "front.docx")

# ------------------------------------------------------------------ one reference list
d = new_doc()
h(d, "References", 1)
for t in sorted(refs.values(), key=lambda s: s.lower()):
    p = para(d, t, size=9.5)
    p.paragraph_format.left_indent = Cm(0.8); p.paragraph_format.first_line_indent = Cm(-0.8)
for t in notes:
    para(d, t, size=9, italic=True)
d.save(tmp / "refs.docx"); parts.append(tmp / "refs.docx")
if (W / "Appendices.docx").exists():   # appendices after the references, with their own (short) list removed
    d = Document(W / "Appendices.docx")
    first = next(p for p in d.paragraphs if p.text.strip())
    text = first.text
    for r in first.runs[1:]:
        r._r.getparent().remove(r._r)
    first.style = d.styles["Heading 1"]; first.runs[0].text = text; first.runs[0].font.size = None
    ps = d.paragraphs
    k = next((j for j, p in enumerate(ps) if p.text.strip() == "References"), None)
    if k is not None:
        for p in ps[k:]:
            p._p.getparent().remove(p._p)
    d.save(tmp / "app.docx"); parts.append(tmp / "app.docx")

# ------------------------------------------------------------------ join in Word
ps1 = tmp / "join.ps1"
ps1.write_text(f"""
$w = New-Object -ComObject Word.Application; $w.Visible = $false
$d = $w.Documents.Open('{tmp / "front.docx"}')
foreach ($f in @({", ".join(f"'{p}'" for p in parts)})) {{
  $r = $d.Content; $r.Collapse(0); $r.InsertBreak(7)
  $r = $d.Content; $r.Collapse(0); $r.InsertFile($f)
}}
$f = $d.Content.Find
if ($f.Execute('TOC_HERE')) {{ $r = $f.Parent; $r.Text = ''; $null = $d.TablesOfContents.Add($r, $true, 1, 2) }}
foreach ($s in $d.Sections) {{ $null = $s.Footers.Item(1).PageNumbers.Add(1, $true) }}
$d.TablesOfContents.Item(1).Update()
$d.SaveAs2('{OUT}', 16)
$d.SaveAs2('{OUT.with_suffix(".pdf")}', 17)
$d.Close($false); $w.Quit()
""", encoding="utf-8-sig")
subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps1)], check=True)
print(f"saved {OUT} and .pdf  ({len(refs)} references)")
