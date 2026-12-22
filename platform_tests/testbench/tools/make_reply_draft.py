"""Draft reply to the supervisor's feedback of 20 Dec 2026 -> writing/Reply_to_Supervisor_draft.docx (to edit and send by hand)."""
from docx import Document
from docx.shared import Pt

from thesis_style import WRITING, restyle

OUT = WRITING / "Reply_to_Supervisor_draft.docx"
d = Document()
d.add_heading("Reply to supervisor – draft", 1)
d.add_paragraph("Subject: Re: Thesis progress – thank you, and my plan")

body = [
    "Dear Professor,",
    "Thank you very much for your kind words and your answers.",
    "I will send the chapters one by one. I would write the introduction after the methodology, as it summarises the whole thesis:",
    ("list", ["Chapter 2, Literature review: early January",
              "Chapter 3, Methodology: mid-January",
              "Chapter 1, Introduction: end of January",
              "Chapter 4, Platform comparison and prototype: mid-February",
              "Chapter 5, Usability study: mid-March",
              "Chapter 6, Discussion and conclusion, and the full draft: end of March",
              ]),
    "This leaves April and May for your comments and the final changes.",
    "I attach the usability study plan. To make it easy to take part, the study is online: participants open a "
    "link on their phone or computer and, in about 10 minutes, do five short tasks (such as finding a site, "
    "following the tour and taking a measurement) and fill in the SUS questionnaire. I aim for 20 people: "
    "students, people without a geology background, and teachers or researchers. The study will be open in early January.",
    "The platform comparison will list the criteria, the measured values and the test conditions. The loading "
    "part of the code is already kept separate, and the code and the source and licence of every model are on GitHub.",
    "I would be happy to discuss your other ideas (QR codes, offline use, a Hungarian version) when we meet.",
    "Thank you again, and happy holidays.",
    "Best regards,",
    "Yasmine",
]
for item in body:
    if isinstance(item, tuple):
        for line in item[1]:
            d.add_paragraph(line, style="List Bullet")
    else:
        d.add_paragraph(item)
d.save(OUT)
restyle(OUT)
print("saved", OUT)
