"""Writes writing/Usability_Study_Plan.docx: the plan of the online usability study (public/study.html)."""
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_BREAK

ROOT = Path(__file__).resolve().parents[4]          # thesis/
OUT = ROOT / "writing/Usability_Study_Plan.docx"

doc = Document()
doc.styles["Normal"].font.name = "Calibri"
doc.styles["Normal"].font.size = Pt(11)
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(2.2)
    s.top_margin = s.bottom_margin = Cm(2)


def p(text="", bold=None, italic=False, size=None):
    para = doc.add_paragraph()
    if bold:
        para.add_run(bold).bold = True
    r = para.add_run(text)
    r.italic = italic
    if size:
        r.font.size = Pt(size)
    return para


def bullets(items, style="List Bullet"):
    for it in items:
        doc.add_paragraph(it, style=style)


def table(header, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Light Grid Accent 1"
    for c, h in zip(t.rows[0].cells, header):
        c.text = h
    for r in rows:
        for c, v in zip(t.add_row().cells, r):
            c.text = str(v)
    if widths:
        for row in t.rows:
            for c, w in zip(row.cells, widths):
                c.width = Cm(w)
    doc.add_paragraph()
    return t


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


# ------------------------------------------------------------------ plan
doc.add_heading("Usability Study Plan – Geosite Viewer", 0)
p("Online study, early January 2027 · about 10 minutes per person", italic=True)

doc.add_heading("1. Goal", 1)
p("We want to know whether the people the app is made for can use it without help:")
bullets([
    "Q1 – Can first-time users do the main tasks (find a site, follow the tour, measure, read the information)?",
    "Q2 – How easy do they find the app? Target: a System Usability Scale (SUS) score of at least 68, the average "
    "of many studies (Lewis, 2018).",
    "Q3 – What should be improved, and are there differences between user groups and between phone and computer?",
])

doc.add_heading("2. How it works", 1)
bullets([
    "Participants open one link on their own phone or computer, at home, alone. No meeting is needed.",
    "The study page shows the app with one task at a time at the bottom of the screen. It measures the time of "
    "each task and checks the answer automatically. A task can be skipped.",
    "After the 5 tasks: the 10 SUS statements and one open question (“What should we improve?”).",
    "At the end the answers are sent to a Google Form. Participants give only a nickname, no real names or e-mail addresses.",
])

doc.add_heading("3. Participants", 1)
bullets([
    "Around 20 adults, in three groups: geography and geology students, people without a geology background, "
    "and teachers or researchers.",
    "Found through fellow students, the department, friends and hiking groups; the link can simply be forwarded.",
    "Two people try the pilot link first (in February) to check that the tasks are clear.",
])

doc.add_heading("4. Tasks", 1)
table(["#", "Task", "Correct answer", "Tests"], [
    ["1", "Using the map, find the geosite closest to Budapest and open its page.", "Csévi Cliffs (detected automatically)", "Map, catalogue"],
    ["2", "How many geosites are made of limestone?", "4", "Filters"],
    ["3", "Open the Baradla Cave ‘Dragon’s Head’ and follow its guided tour. What is shown at point 3?", "Flowstone base", "3D viewer, guided tour"],
    ["4", "Open the Teufelstisch and use the measuring tool: roughly how tall is the rock, in metres?", "10–20 m", "Measuring"],
    ["5", "Who made the 3D model of the Kis-Gerecse limestone wall?", "Nagyteso", "Model creator and data"],
], widths=[0.8, 8.2, 4.2, 3])

doc.add_heading("5. What is measured", 1)
table(["Measure", "How"], [
    ["Task success", "Correct answer = success; wrong answer or skipped = failure"],
    ["Time on task", "Seconds from showing the task to pressing Done (measured by the page)"],
    ["SUS", "10 standard statements, 1–5, converted to a score from 0 to 100"],
    ["Improvements", "One open question"],
    ["Background", "User group, earlier use of 3D models on websites, device type (detected), loading time of the first model"],
], widths=[3.5, 12.7])

doc.add_heading("6. Analysis", 1)
bullets([
    "Success rate and median time per task, for everyone and per group and device.",
    "SUS: average with a 95 % confidence interval, compared with 68 (Sauro & Lewis, 2016). With about 20 people, "
    "group differences are only a tendency.",
    "The improvement comments are grouped by topic; the most common problems are fixed.",
    "A small script calculates everything from the Google Form export; pilot answers are left out.",
])

doc.add_heading("7. Consent and data", 1)
bullets([
    "The first screen explains the study. Participants choose a nickname so the answers can be told apart; by pressing Start they agree to take part.",
    "Answers are anonymous (only a nickname), nothing is sent before the end, and people can stop at any time by closing the page.",
    "The data is used only for this thesis and is reported only as group results.",
])

doc.add_heading("8. Timeline", 1)
table(["When", "What"], [
    ["February", "Set up the Google Form, 2 pilot participants, share the link"],
    ["Early January", "Study open (20 participants)"],
    ["End of January", "Analysis and fixes of the most common problems"],
], widths=[4, 12.2])

doc.add_heading("References", 1)
for ref in [
    "Lewis, J. R. (2018). The System Usability Scale: Past, present, and future. "
    "International Journal of Human–Computer Interaction, 34(7), 577–590.",
    "Sauro, J., & Lewis, J. R. (2016). Quantifying the user experience: Practical statistics for user research (2nd ed.). Morgan Kaufmann.",
]:
    p(ref, size=10)

doc.save(OUT)
from thesis_style import restyle
restyle(OUT)
print("saved", OUT)
