"""Chapter 5 – Usability study (writing/Chapter5_Usability_Study.docx), built from the study answers.

Run (after downloading the Google Form CSV into project/study/data):
    python make_chapter5.py                       -> writing/Chapter5_Usability_Study.docx
    python make_chapter5.py FOLDER --out FILE.docx  (e.g. a test with made-up answers; figures go next to FILE)
Pilot answers (link opened with ?pilot) are always left out.
The numbers and tables are written by the script; the section on comments needs our own reading of them
(the grouped themes in THEMES below are filled in by hand after the study).
"""
import statistics as st
import sys
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

from thesis_style import use_matplotlib, hexc, C
from write_docs import new_doc, table, h, para

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "project" / "study"))
from analyse import records, mean_ci, TASK_NAMES, GROUPS   # same reading of the answers as the analysis script

argv = sys.argv[1:]
OUT = ROOT / "writing" / "Chapter5_Usability_Study.docx"
if "--out" in argv:
    k = argv.index("--out"); OUT = Path(argv[k + 1]); del argv[k:k + 2]
args = [a for a in argv if not a.startswith("--")]
DATA = Path(args[0]) if args else ROOT / "project" / "study" / "data"
FIG = OUT.parent / "figures" / "usability" if "--out" not in sys.argv else OUT.parent / "ch5_figures"
FIG.mkdir(parents=True, exist_ok=True)

GREEN, BLUE = "#2B7A4B", "#4A86D0"   # validated thesis greens/blues (see make_results_figures.py)
INK, GREY, LINE = hexc(C.INK), hexc(C.GREY), hexc(C.LINE)
use_matplotlib()

# Themes in the open comments: filled in by hand after reading comments.txt, e.g.
# ("Measuring tool hard to find on a phone", 4, "made the button bigger")
THEMES = []

# Curved grading scale for SUS (Sauro & Lewis, 2016; Lewis, 2018)
GRADES = [(84.1, "A+"), (80.8, "A"), (78.9, "A−"), (77.2, "B+"), (74.1, "B"), (72.6, "B−"), (71.1, "C+"),
          (65.0, "C"), (62.7, "C−"), (51.7, "D"), (0, "F")]
DEVICES = {"phone": "Phone", "tablet": "Tablet", "computer": "Computer"}

rs = [r for r in records(DATA) if not r.get("pilot")]
if not rs:
    sys.exit(f"No answers (without pilots) found in {DATA}")
n = len(rs)


def grade(x):
    return next(g for lim, g in GRADES if x >= lim)


def pct(a, b):
    return f"{round(100 * a / b)} %"


def s1(x):
    return f"{x:.1f}"


# ------------------------------------------------------------------ numbers
groups = Counter(r.get("group") for r in rs)
devices = Counter(r.get("device") for r in rs)
used3d = Counter(r.get("used3d") for r in rs)
minutes = [r["minutes"] for r in rs if r.get("minutes")]

task = []
for i, name in enumerate(TASK_NAMES, 1):
    ts = [t for r in rs for t in r["tasks"] if t["task"] == i]
    ok = [t for t in ts if t["ok"]]
    task.append(dict(i=i, name=name, n=len(ts), ok=len(ok), skipped=sum(t["skipped"] for t in ts),
                     med=st.median(t["seconds"] for t in ok) if ok else None,
                     phone=[t for r in rs if r.get("device") == "phone" for t in r["tasks"] if t["task"] == i]))
sus = [(r.get("group"), r.get("device"), r["sus_score"]) for r in rs if r.get("sus_score") is not None]
sus_all = [s[2] for s in sus]
m, ci = mean_ci(sus_all)
fv = [r["first_view_ms"] / 1000 for r in rs if r.get("first_view_ms")]
md = [r["model_ms"] / 1000 for r in rs if r.get("model_ms")]
comments = [r for r in rs if r.get("improve", "").strip()]


# ------------------------------------------------------------------ figures
def fig_tasks(path):
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    ys = list(range(len(task)))[::-1]
    for y, t in zip(ys, task):
        rate = t["ok"] / t["n"] if t["n"] else 0
        ax.barh(y, rate * 100, height=0.55, color=GREEN)
        ax.text(rate * 100 + 1.5, y, f"{t['ok']}/{t['n']}", va="center", fontsize=8.5, color=INK)
    ax.set_yticks(ys, [f"{t['i']}. {t['name']}" for t in task], fontsize=9)
    ax.set_xlim(0, 112); ax.set_xticks([0, 25, 50, 75, 100], ["0 %", "25 %", "50 %", "75 %", "100 %"])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=LINE, lw=0.6); ax.set_axisbelow(True)
    ax.set_xlabel("Participants who solved the task", fontsize=9)
    fig.savefig(path); plt.close(fig)


def fig_sus(path):
    fig, ax = plt.subplots(figsize=(6.4, 2.0))
    xs = sorted(sus_all)
    seen = Counter()
    for x in xs:                       # stack equal scores so every person is visible
        ax.plot(x, 0.25 * seen[x], "o", ms=7, color=GREEN, mec="white", mew=1.2); seen[x] += 1
    top = 0.25 * max(seen.values()) + 0.5
    if ci:
        ax.axvspan(ci[0], ci[1], color=GREEN, alpha=.12, lw=0)
    ax.plot([m, m], [-0.4, top], color=GREEN, lw=2)
    ax.text(m, top + 0.08, f"mean {s1(m)}", ha="center", va="bottom", fontsize=8.5, color=INK)
    ax.plot([68, 68], [-0.4, top], color=GREY, lw=1, ls=(0, (4, 3)))
    ax.text(67, top, "average of\nother systems (68)", ha="right", va="top", fontsize=8, color=GREY)
    ax.set_xlim(min(30, min(xs) - 5), 100); ax.set_ylim(-0.5, top + 0.6); ax.set_yticks([])
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.set_xlabel("SUS score (0–100), one dot per participant", fontsize=9)
    fig.savefig(path); plt.close(fig)


fig_tasks(FIG / "fig1_task_success.png")
fig_sus(FIG / "fig2_sus_scores.png")

# ------------------------------------------------------------------ document
d = new_doc()
n_fig, n_tab = [0], [0]


def figure(path, caption, width=15):
    d.add_picture(str(path), width=Cm(width))
    d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    d.paragraphs[-1].paragraph_format.keep_with_next = True
    n_fig[0] += 1
    c = d.add_paragraph()
    r = c.add_run(f"Figure 5.{n_fig[0]}. "); r.bold = True; r.font.size = Pt(9)
    r = c.add_run(caption); r.font.size = Pt(9); r.italic = True
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER


def tcaption(text):
    n_tab[0] += 1
    c = d.add_paragraph()
    c.paragraph_format.keep_with_next = True
    r = c.add_run(f"Table 5.{n_tab[0]}. "); r.bold = True; r.font.size = Pt(9)
    r = c.add_run(text); r.font.size = Pt(9); r.italic = True


def keep_table():
    for row in d.tables[-1].rows[:-1]:
        for c in row.cells:
            for q in c.paragraphs:
                q.paragraph_format.keep_with_next = True


t = d.add_paragraph()
r = t.add_run("Chapter 5 – Usability study"); r.bold = True; r.font.size = Pt(20); r.font.color.rgb = RGBColor(0x2B, 0x6A, 0x4A)
dates = sorted(r.get("date", "") for r in rs if r.get("date"))
para(d, f"This chapter reports the online usability study described in the methodology. {n} people took part"
        + (f" between {dates[0]} and {dates[-1]}" if dates and dates[0] != dates[-1] else "")
        + ". Each person did five tasks in the app on their own device and then filled in the System Usability "
        "Scale (SUS). Pilot answers are not included.")

# 5.1
h(d, "5.1 Participants", 2)
phone_share = devices.get("phone", 0)
para(d, f"Table 5.1 shows who took part. {groups.get('student', 0)} of the {n} participants were students, "
        f"and {phone_share} used a phone. {used3d.get('yes', 0)} had used a 3D viewer before. The whole study took a "
        f"median of {s1(st.median(minutes))} minutes" + (f" (range {s1(min(minutes))}–{s1(max(minutes))})." if minutes else "."))
tcaption("Participants by group and device.")
gl = [[GROUPS.get(g, g or "not given"), str(k)] for g, k in sorted(groups.items(), key=lambda x: -x[1])]
dl = [[DEVICES.get(dv, dv or "not given"), str(k)] for dv, k in sorted(devices.items(), key=lambda x: -x[1])]
gl += [["", ""]] * (len(dl) - len(gl)); dl += [["", ""]] * (len(gl) - len(dl))
tb = [["Group", "n", "Device", "n"]] + [a + b for a, b in zip(gl, dl)] + [["Total", str(n), "Total", str(n)]]
table(d, tb, widths=[5.2, 1.6, 3.4, 1.6]); keep_table()
para(d, "")

# 5.2
h(d, "5.2 Tasks", 2)
best = max(task, key=lambda t: t["ok"] / t["n"])
worst = min(task, key=lambda t: t["ok"] / t["n"])
para(d, f"Figure 5.1 and Table 5.2 show how many people solved each task and how long it took them. "
        f"Task {best['i']} ({best['name'].lower()}) was solved most often, by {pct(best['ok'], best['n'])}. "
        + (f"Task {worst['i']} ({worst['name'].lower()}) was the hardest: {pct(worst['ok'], worst['n'])} solved it"
           + (f" and {worst['skipped']} skipped it." if worst["skipped"] else ".") if worst is not best else ""))
figure(FIG / "fig1_task_success.png", "Share of participants who solved each task.")
tcaption("Task results. Time = median of the people who solved the task.")
tb = [["Task", "Solved", "Skipped", "Time (s)", "Solved on a phone"]]
for t_ in task:
    ph = t_["phone"]
    tb.append([f"{t_['i']}. {t_['name']}", f"{t_['ok']}/{t_['n']} ({pct(t_['ok'], t_['n'])})", str(t_["skipped"]),
               f"{t_['med']:.0f}" if t_["med"] is not None else "–",
               f"{sum(x['ok'] for x in ph)}/{len(ph)}" if ph else "–"])
table(d, tb, widths=[5.6, 3.2, 1.8, 1.8, 3.2]); keep_table()
para(d, "")

# 5.3
h(d, "5.3 SUS score", 2)
above = ci and ci[0] > 68
para(d, f"The mean SUS score was {s1(m)}" + (f" (95 % confidence interval {s1(ci[0])}–{s1(ci[1])})" if ci else "")
        + f", from {len(sus_all)} answers (Figure 5.2). The average for other systems is 68 (Lewis, 2018), "
        + ("and the whole interval lies above it, so the app is clearly easier to use than average. "
           if above else "and the interval includes it, so we cannot say the app is better than average. "
           if m >= 68 else "so the app is below average. ")
        + f"On the curved grading scale of Sauro and Lewis (2016) the mean is grade {grade(m)}. "
        + f"{sum(x >= 68 for x in sus_all)} of the {len(sus_all)} people gave 68 or more.")
figure(FIG / "fig2_sus_scores.png", "SUS score of each participant. Line = mean, band = 95 % confidence interval, "
       "dashed line = average of other systems.")
rows_ = []
for g, name in GROUPS.items():
    xs = [s[2] for s in sus if s[0] == g]
    if xs:
        rows_.append([name, str(len(xs)), s1(st.mean(xs))])
for dv, name in DEVICES.items():
    xs = [s[2] for s in sus if s[1] == dv]
    if xs:
        rows_.append([name, str(len(xs)), s1(st.mean(xs))])
tcaption("Mean SUS score by group and device. Small groups are only a rough guide.")
table(d, [["", "n", "Mean SUS"]] + rows_ + [["All", str(len(sus_all)), s1(m)]], widths=[7, 2, 3]); keep_table()
para(d, "")

# 5.4
if md:
    h(d, "5.4 Loading on the participants' devices", 2)
    para(d, f"The study page also recorded how long the first site took to load on each person's own device and "
            f"connection. The page with the preview appeared after a median of {s1(st.median(fv))} s and the full model "
            f"after {s1(st.median(md))} s (slowest {s1(max(md))} s, n = {len(md)}). "
            + ("This matches the loading tests of the prototype." if st.median(md) <= 5 else
               "This is slower than in the loading tests of the prototype, so slow connections remain a limit."))

# 5.5
h(d, "5.5 What people would improve", 2)
if THEMES:
    para(d, f"{len(comments)} people wrote a comment. We grouped them by theme (Table 5.{n_tab[0] + 1}).")
    tcaption("Themes in the comments and what we changed.")
    table(d, [["Theme", "People", "What we did"]] + [[a, str(b), c] for a, b, c in THEMES], widths=[7, 2, 6]); keep_table()
else:
    para(d, f"{len(comments)} people wrote a comment. [To write after reading comments.txt: the main themes "
            "and what we changed. Fill in THEMES in make_chapter5.py.]", italic=True)
para(d, "")

# 5.6
h(d, "5.6 Summary", 2)
solved = sum(t_["ok"] for t_ in task) / sum(t_["n"] for t_ in task)
para(d, f"{n} people did the study on their own devices in about {round(st.median(minutes))} minutes. Overall "
        f"{pct(round(solved * 100), 100)} of the tasks were solved. The mean SUS score of {s1(m)} is "
        + ("above" if above else "close to" if m >= 68 else "below")
        + f" the target of 68 set in the requirements. The next chapter discusses these results together with the "
        f"technical results.")

h(d, "References", 2)
for r_ in [
    "Lewis, J. R. (2018). The System Usability Scale: Past, present, and future. International Journal of Human–Computer Interaction, 34(7), 577–590. https://doi.org/10.1080/10447318.2018.1455307",
    "Sauro, J., & Lewis, J. R. (2016). Quantifying the user experience: Practical statistics for user research (2nd ed.). Morgan Kaufmann.",
]:
    p = para(d, r_, size=9)
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.first_line_indent = Cm(-0.8)

d.save(OUT)
from thesis_style import restyle
restyle(OUT)
print("saved", OUT)
