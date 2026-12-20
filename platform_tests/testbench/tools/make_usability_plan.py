"""Writes writing/Usability_Study_Plan.docx (Phase 2, Step 11): the plan plus the session materials
(task cards, observation sheet, questionnaires, consent form)."""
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
p("Phase 2, Step 11 · prepared 17 December 2026, updated 20 December · sessions planned for March 2027", italic=True)

doc.add_heading("1. Goal", 1)
p("Find out whether the people the app is made for can use it without help, and what stops them:")
bullets([
    "Q1 – Can first-time users complete the main tasks (find a site, explore the 3D model, read the geology, check the data source)?",
    "Q2 – How easy do they find the app overall? Target: System Usability Scale (SUS) score of at least 68, the average of many studies (requirement N5).",
    "Q3 – Which problems are the most serious, and do they differ between user groups and between phone and laptop?",
])

doc.add_heading("2. Method", 1)
bullets([
    "One person at a time, about 30 minutes, in person or by video call with screen sharing.",
    "Think-aloud (Alhadreti & Mayhew, 2018): participants say what they look for and expect. The researcher only asks “What are you thinking?” and helps only after 2 minutes of being stuck.",
    "Afterwards: SUS questionnaire, two learning questions and three open questions.",
    "The online app from the end of Phase 3 is tested, so it also runs on the participant's own phone.",
])

doc.add_heading("3. Participants", 1)
table(["Group", "Who", "How to find them", "Number"], [
    ["G1 Public / geotourists", "Adults without geology training who like nature or travel", "Friends, family, hiking groups", "5–7"],
    ["G2 Geoscience students", "BSc/MSc students in geology, geography or environmental science", "Fellow students, department mailing list", "5–7"],
    ["G3 Teachers / researchers", "School teachers, lecturers, PhD students", "Supervisor's contacts, department staff", "5–6"],
], widths=[4, 5.5, 4.5, 2])
bullets([
    "15–20 people in total: 10 ± 2 usually find most problems (Hwang & Salvendy, 2010), and 5–7 per group allow a rough comparison.",
    "About half use a phone, half a laptop, in every group.",
    "2 pilot sessions first (one student, one non-geologist) to check tasks, timing and wording.",
])

doc.add_heading("4. Tasks", 1)
p("Eight short tasks, always in this order (they follow a natural visit: find → explore → learn → share). "
  "Each task tests a user story and features from the requirements document.")
table(["#", "Task (as read to the participant)", "Correct result", "Tests"], [
    ["1", "Find all geosites made of limestone. How many are there?", "4", "S1 · F1, F7"],
    ["2", "Using the map, find the geosite closest to Budapest and open it.", "Csévi Cliffs rock shelter", "T1 · F2"],
    ["3", "Open the Baradla 'Dragon's Head'. Turn the model to look at it from another side, zoom in, then go back to the start view.", "All three done", "T2 · F3"],
    ["4", "Follow the guided tour of the Dragon's Head. What is shown at point 3?", "Flowstone base", "T3, S4 · F4"],
    ["5", "How old are the rocks at Broadhaven?", "About 310 million years (Late Carboniferous)", "T4, S3 · F5"],
    ["6", "At the Teufelstisch, measure roughly how tall the whole rock is.", "About 14 m for the table rock; the scan with its base is up to ~18 m (accept 10–20 m)", "S2 · F8"],
    ["7", "Who made the 3D model of the Lesvos site, and are you allowed to reuse it?", "Lesvos Natural History Museum; yes, CC BY with credit", "R1 · F6"],
    ["8", "Send a friend a link that opens the Steinerne Rose at point 2 of the tour.", "Link copied that ends in /steinerne_rose/2 (or /steinerne_rose/2@… if the model was turned)", "R2 · F10"],
], widths=[0.8, 7.5, 4.5, 2.6])

doc.add_heading("5. What is measured", 1)
table(["Measure", "How", "Used for"], [
    ["Task success", "Observer scores each task: 1 = done alone, 0.5 = done with a hint or partly, 0 = failed / gave up", "Q1"],
    ["Time on task", "Stopwatch, from end of reading the task to the answer", "Q1, Q3"],
    ["Problems", "Observer notes what went wrong and where (Appendix B)", "Q3"],
    ["SUS", "10 standard statements, 1–5 scale, converted to a 0–100 score (Appendix C)", "Q2"],
    ["Learning value", "2 extra statements, 1–5 scale (Appendix C)", "Q2"],
    ["Opinions", "3 open questions: best thing, most annoying thing, what is missing", "Q3"],
    ["Loading", "Seconds until the first model is visible and frame rate while turning it, read from the app's test view (?timing=1) on the participant's device", "Requirements N1, N2"],
], widths=[3, 9.5, 3])

doc.add_heading("6. Session plan (about 30 minutes)", 1)
table(["Minutes", "Step"], [
    ["0–3", "Welcome; explain that the app is tested, not the person; consent form (Appendix D)"],
    ["3–5", "Background questions (Appendix C, part 1)"],
    ["5–7", "Short think-aloud practice (e.g. “say aloud how you would find a train time online”)"],
    ["7–22", "Tasks 1–8 with think-aloud; observer fills in Appendix B"],
    ["22–27", "SUS, learning questions, open questions"],
    ["27–30", "Thank you; answer the participant's questions"],
], widths=[2.5, 13])

doc.add_heading("7. Analysis", 1)
bullets([
    "Success rate and median time per task, for everyone and per group / device.",
    "SUS: average with a 95 % confidence interval, compared with 68 and published benchmarks (Lewis & Sauro, 2018; Sauro & Lewis, 2016). "
    "Group differences are only a tendency with 5–7 people per group.",
    "Problems: rated 1 (cosmetic) to 4 (prevents the task) and counted. Problems rated 3–4 are fixed; if time allows, 3–5 new people check the fixes.",
    "All three are calculated by a script (project/study/analyse.py) from the session files; pilot sessions are left out.",
])

doc.add_heading("8. Ethics and data", 1)
bullets([
    "Ask the supervisor whether the faculty needs ethics approval (adults only, no sensitive data).",
    "Written consent; participants can stop at any time. Codes (P01 …) instead of names; only age group, background and device are recorded.",
    "Screen and voice recorded only with permission, deleted after grading. Data stays on the researcher's computer, not on GitHub.",
])

doc.add_heading("9. Timeline and preparation", 1)
table(["When", "What"], [
    ["January", "Ask the supervisor about ethics approval"],
    ["February", "App online (needed for phone tests); recruit participants (no payment); 2 pilot sessions"],
    ["March, weeks 1–3", "15–20 sessions"],
    ["March, week 4", "Analysis, fix critical problems, optional second round"],
], widths=[4, 11.5])
p("Needed: the app online, a laptop and a phone with the app open, printed task cards, consent forms, and the "
  "session form on the researcher's laptop (project/study/session.html: task timer, success, problems, SUS with "
  "automatic score; saved only on that laptop). Paper observation sheets, questionnaires and a stopwatch are the "
  "backup; the choice is made after the two pilot sessions.")

doc.add_heading("References", 1)
for ref in [
    "Alhadreti, O., & Mayhew, P. (2018). Rethinking thinking aloud: A comparison of three think-aloud protocols. "
    "Proceedings of the 2018 CHI Conference on Human Factors in Computing Systems, paper 44.",
    "Hwang, W., & Salvendy, G. (2010). Number of people required for usability evaluation: The 10±2 rule. "
    "Communications of the ACM, 53(5), 130–133.",
    "Lewis, J. R. (2018). The System Usability Scale: Past, present, and future. "
    "International Journal of Human–Computer Interaction, 34(7), 577–590.",
    "Lewis, J. R., & Sauro, J. (2018). Item benchmarks for the System Usability Scale. Journal of Usability Studies, 13(3), 158–167.",
    "Sauro, J., & Lewis, J. R. (2016). Quantifying the user experience: Practical statistics for user research (2nd ed.). Morgan Kaufmann.",
]:
    p(ref, size=10)

# ------------------------------------------------------------------ appendices
page_break()
doc.add_heading("Appendix A – Task cards (one per card, read aloud and handed over)", 1)
for i, t in enumerate([
    "Find all geosites made of limestone. How many are there?",
    "Using the map, find the geosite closest to Budapest and open it.",
    "Open the Baradla 'Dragon's Head'. Turn the model to look at it from another side, zoom in, then go back to the start view.",
    "Follow the guided tour of the Dragon's Head. What is shown at point 3?",
    "How old are the rocks at Broadhaven?",
    "At the Teufelstisch, measure roughly how tall the whole rock is.",
    "Who made the 3D model of the Lesvos site, and are you allowed to reuse it?",
    "Send a friend a link that opens the Steinerne Rose at point 2 of the tour. (Paste it in the chat / notes.)",
], 1):
    p(t, bold=f"Task {i}.  ")
p("Before task 1, the app is open on the home page. After each task the researcher says “Thank you, next task”.", italic=True)

page_break()
doc.add_heading("Appendix B – Observation sheet", 1)
p("Participant: P___    Group: G1 / G2 / G3    Device: phone / laptop    Browser: ________    Date: ________")
p("Seconds until the first 3D model was visible (task 3): ______")
obs = table(["Task", "Success (1 / 0.5 / 0)", "Time (s)", "Hints", "Problems seen / quotes"],
            [[str(i), "", "", "", ""] for i in range(1, 9)], widths=[1.3, 3, 2, 1.5, 7.7])
for row in obs.rows[1:]:          # room for handwriting
    row.height = Cm(2.2)
p("Severity of each problem: 1 cosmetic · 2 slows the user down · 3 serious, task done with difficulty or a hint · 4 prevents the task.", size=10)

page_break()
doc.add_heading("Appendix C – Questionnaires", 1)
doc.add_heading("Part 1 – Background (before the tasks)", 2)
bullets([
    "Age group: 18–24 / 25–34 / 35–49 / 50+",
    "Background: no geology / some (hobby, school) / geology or geography studies / teach or research geology",
    "How often do you use 3D content on the web (models, Google Earth, games)? never / sometimes / often",
    "Have you visited one of these places? (list of the 8 sites)",
])
doc.add_heading("Part 2 – System Usability Scale (after the tasks)", 2)
p("1 = strongly disagree … 5 = strongly agree. Answer quickly; tick the middle if you are unsure.", italic=True)
sus = [
    "I think that I would like to use this website frequently.",
    "I found the website unnecessarily complex.",
    "I thought the website was easy to use.",
    "I think that I would need the support of a technical person to be able to use this website.",
    "I found the various functions in this website were well integrated.",
    "I thought there was too much inconsistency in this website.",
    "I would imagine that most people would learn to use this website very quickly.",
    "I found the website very cumbersome to use.",
    "I felt very confident using the website.",
    "I needed to learn a lot of things before I could get going with this website.",
]
table(["#", "Statement", "1", "2", "3", "4", "5"], [[str(i), s, "", "", "", "", ""] for i, s in enumerate(sus, 1)],
      widths=[0.8, 10.5, 0.9, 0.9, 0.9, 0.9, 0.9])
p("Scoring: odd items: answer − 1; even items: 5 − answer; add up and multiply by 2.5 → 0–100 "
  "(standard SUS wording with “system” replaced by “website”, see Lewis, 2018).", size=10)
doc.add_heading("Part 3 – Learning and open questions", 2)
table(["#", "Statement", "1", "2", "3", "4", "5"], [
    ["L1", "The 3D model helped me understand what the geosite looks like.", "", "", "", "", ""],
    ["L2", "After using the website I understand better how the rock formed.", "", "", "", "", ""],
], widths=[0.8, 10.5, 0.9, 0.9, 0.9, 0.9, 0.9])
bullets(["What did you like most?", "What was the most annoying or confusing thing?",
         "What is missing that you would expect from a website like this?"], style="List Number")

page_break()
doc.add_heading("Appendix D – Consent form", 1)
p("Study: Usability of the Geosite Viewer, a website showing geological sites in 3D (master's thesis, 2026–2027).")
bullets([
    "You will try out a website and do 8 short tasks while saying aloud what you think. It takes about 30 minutes.",
    "We are testing the website, not you. There are no wrong answers.",
    "Taking part is voluntary. You can stop at any time without giving a reason.",
    "Your name is not stored with your answers; you get a code such as P07. Only your age group, background and device are recorded.",
    "With your permission the screen and your voice are recorded. Recordings are only used to analyse the study and are deleted after the thesis is graded.",
    "Results are published only as totals and anonymous quotes.",
])
p("☐ I agree to take part.        ☐ I agree that the screen and my voice are recorded.")
p("Date: ______________    Signature: ______________________")
p("Researcher: ______________________    Contact: ______________________")

OUT.parent.mkdir(exist_ok=True)
doc.save(OUT)
from thesis_style import restyle
restyle(OUT)
print("saved", OUT)
