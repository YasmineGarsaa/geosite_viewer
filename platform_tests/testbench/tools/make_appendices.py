"""Appendices (writing/Appendices.docx): study questionnaire, study tasks, credits, code and data.

The SUS statements and tasks are read from project/public/study.html and the credits from project/CREDITS.md,
so the appendices always match what participants saw and what the app shows. Nothing is changed in those files.
Run:  python make_appendices.py
"""
import re
from pathlib import Path

from docx.shared import Pt, RGBColor

from write_docs import new_doc, table, h, para, bullet

ROOT = Path(__file__).resolve().parents[4]
P = ROOT / "project"
OUT = ROOT / "writing" / "Appendices.docx"
study = (P / "public" / "study.html").read_text(encoding="utf-8")
credits = (P / "CREDITS.md").read_text(encoding="utf-8")

# ------------------------------------------------------------------ read the study page
sus = re.findall(r"^\s*'(.+?)',?\s*$", study[study.index("const SUS = ["):study.index("];", study.index("const SUS = ["))], re.M)
tasks_src = study[study.index("const TASKS = ["):study.index("];", study.index("const TASKS = ["))]
tasks = [re.sub(r"\\'", "'", m) for m in re.findall(r"text: (?:'((?:[^'\\]|\\.)*)'|\"([^\"]*)\")", tasks_src) for m in m if m]
ACCEPTED = ["Csévi Cliffs (with or without the accent)",
            "4 (or “four”)",
            "An answer containing “flowstone” (point 3: Flowstone base)",
            "Any value from 8 to 20 m (the foot of the rock can be judged differently)",
            "Nagyteso (small spelling differences accepted)"]
TESTS = ["Map, map search", "Search and filters", "3D viewer, guided tour", "Measuring", "Model creator and data"]
assert len(sus) == 10 and len(tasks) == 5, (len(sus), len(tasks))


def md_table(title):
    """Rows of the Markdown table under a '## title' heading in CREDITS.md, links reduced to their text."""
    part = credits.split(f"## {title}", 1)[1].split("\n## ", 1)[0]
    rows = [l for l in part.splitlines() if l.startswith("|") and not set(l) <= set("|- ")]
    out = []
    for l in rows:
        cells = [re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", c).strip() for c in l.strip("|").split("|")]
        out.append(cells)
    return out


def links(title):
    part = credits.split(f"## {title}", 1)[1].split("\n## ", 1)[0]
    return re.findall(r"\]\((https://(?:sketchfab|commons)[^)]+)\)", part)


d = new_doc()
t = d.add_paragraph()
r = t.add_run("Appendices"); r.bold = True; r.font.size = Pt(20); r.font.color.rgb = RGBColor(0x2B, 0x6A, 0x4A)

# ------------------------------------------------------------------ A
h(d, "Appendix A – Questionnaire of the usability study", 2)
para(d, "After the five tasks, participants rated ten statements from 1 (strongly disagree) to 5 (strongly agree). "
        "They are the System Usability Scale (Lewis, 2018) with “system” replaced by “website”; statement 8 uses "
        "“awkward” instead of “cumbersome”, a common simpler wording. The study page then asked one open question: "
        "“What should we improve?” Before the tasks it asked for an optional name or initials, the user group (student, no "
        "geology background, teacher or researcher) and whether the person had used 3D models on websites before.")
table(d, [["#", "Statement"]] + [[str(i), s] for i, s in enumerate(sus, 1)], widths=[1, 15.5])
para(d, "Score: odd statements count (answer − 1), even statements (5 − answer); the sum × 2.5 gives 0–100.",
     size=9, italic=True)

# ------------------------------------------------------------------ B
h(d, "Appendix B – Tasks of the usability study", 2)
para(d, "Each task was shown in a bar below the app. The study page measured the time and checked the answer as "
        "shown below; participants could skip a task.")
table(d, [["#", "Task as shown", "Accepted answer", "Tests"]] +
      [[str(i), tasks[i - 1], ACCEPTED[i - 1], TESTS[i - 1]] for i in range(1, 6)], widths=[0.8, 7.6, 5, 3.1])
para(d, "Study page: yasminegarsaa.github.io/geosite_viewer/study.html (the app always opens in English there).",
     size=9, italic=True)

# ------------------------------------------------------------------ C
h(d, "Appendix C – Sources and licences of the 3D models and photos", 2)
para(d, "All models come from Sketchfab under CC BY 4.0. They were compressed and simplified for the web "
        "(as described in the methodology); the content was not changed. Each site page shows the same credits below the guided tour.")
m = md_table("3D models")
table(d, [["Site", "Model by", "Licence"]] + [[r_[0], r_[1], r_[2]] for r_ in m[1:]], widths=[6, 7.5, 3])
para(d, "Model pages: " + " · ".join(u.replace("https://", "") for u in links("3D models")), size=8)
ph = md_table("Photos (Wikimedia Commons)")
table(d, [["Site", "Photo", "Author", "Licence"]] + [r_[:4] for r_ in ph[1:]], widths=[4.2, 6.3, 3.2, 2.8])

# ------------------------------------------------------------------ D
h(d, "Appendix D – Code, data and measurements", 2)
for lead, txt in [
    ("App: ", "yasminegarsaa.github.io/geosite_viewer"),
    ("Code: ", "github.com/YasmineGarsaa/geosite_viewer (README with setup, CREDITS.md, guide for adding a geosite in docs/)."),
    ("Site data: ", "public/data/sites/<id>.json – texts in English and Hungarian, points of the tour, credits."),
    ("Measurements: ", "platform_tests/results – platform comparison, loading times, frame times and Lighthouse scores "
                       "as CSV files, with the scripts that produced them in platform_tests/testbench/tools."),
    ("Study analysis: ", "study/analyse.py and the usability chapter script; the answers themselves are not published."),
]:
    bullet(d, txt, lead)

h(d, "References", 2)
p = para(d, "Lewis, J. R. (2018). The System Usability Scale: Past, present, and future. International Journal of "
            "Human–Computer Interaction, 34(7), 577–590. https://doi.org/10.1080/10447318.2018.1455307", size=9)

d.save(OUT)
from thesis_style import restyle
restyle(OUT)
print("saved", OUT, f"({len(m) - 1} models, {len(ph) - 1} photos)")
