"""Two short texts for early January 2027 -> working_docs/January_Messages.docx (edit and send by hand):
1. invitation to the online usability study (English and Hungarian), 2. e-mail that sends Chapter 2 to the supervisor.
"""
from docx import Document

from thesis_style import WORKING, restyle

OUT = WORKING / "January_Messages.docx"
LINK = "https://yasminegarsaa.github.io/geosite_viewer/study.html"

d = Document()
d.add_heading("Messages for early January", 1)
d.add_paragraph("The pilot answers were cleared on 27 Dec (copy in working_docs/pilot_answers_dec2026.txt). "
                "Use the normal link below, not the one with ?pilot.").italic = True

d.add_heading("1. Study invitation – English", 2)
for t in [
    "Hi! For my master's thesis I built a small website that shows geosites (special rock formations) in 3D, "
    "and I need people to test it.",
    "It takes about 10 minutes on your phone or computer: five short tasks and ten quick questions. No sign-up, "
    "no name – just a nickname. You don't need to know anything about geology.",
    LINK,
    "Thank you very much – and feel free to pass it on!",
]:
    d.add_paragraph(t)

d.add_heading("1. Study invitation – Hungarian (please have it checked by a native speaker)", 2)
for t in [
    "Szia! A mesterszakos szakdolgozatomhoz készítettem egy kis weboldalt, amely geológiai látnivalókat "
    "(különleges sziklaalakzatokat) mutat be 3D-ben, és szükségem van tesztelőkre.",
    "Kb. 10 perc telefonon vagy számítógépen: öt rövid feladat és tíz gyors kérdés. Nem kell regisztrálni, "
    "nevet sem kell megadni, csak egy becenevet. Geológiai előismeret nem szükséges. A tesztoldal angol nyelvű.",
    LINK,
    "Nagyon köszönöm, és nyugodtan küldd tovább!",
]:
    d.add_paragraph(t)

d.add_heading("2. E-mail to the supervisor with Chapter 2", 2)
d.add_paragraph("Subject: Thesis – Chapter 2 (Literature review)")
for t in [
    "Dear Professor,",
    "I hope you had a good start to the new year.",
    "As planned, I attach Chapter 2, the literature review. It covers geoheritage and how it is communicated, "
    "web technologies for 3D models, and usability evaluation, and it ends with the research gap the thesis "
    "addresses. I would be grateful for your comments whenever you have time.",
    "The online usability study is now open; I will share the first results with Chapter 5. "
    "Chapter 3 (Methodology) follows in mid-January.",
    "Best regards,",
    "Yasmine",
]:
    d.add_paragraph(t)

d.save(OUT)
restyle(OUT)
print("saved", OUT)
