"""Draft reply to the supervisor's feedback of 20 Dec 2026 -> writing/Reply_to_Supervisor_draft.docx (to edit and send by hand)."""
from docx import Document
from docx.shared import Pt

from thesis_style import WRITING, restyle

OUT = WRITING / "Reply_to_Supervisor_draft.docx"
d = Document()
d.add_heading("Reply to supervisor – draft", 1)
p = d.add_paragraph(); r = p.add_run("Edit freely before sending. Attach: Usability_Study_Plan.docx."); r.italic = True; r.font.size = Pt(9.5)
d.add_paragraph("Subject: Re: Thesis progress – thank you, and my plan")

body = [
    "Dear Professor,",
    "Thank you very much for your kind words and for the detailed answers. They help me a lot.",
    "I will send the chapters one by one, as you suggested. My rough plan is:",
    ("list", ["Chapter 3, Methodology: early January",
              "Chapter 2, Literature review: mid-January",
              "Chapter 4, Platform comparison: mid-February",
              "Chapter 1, Introduction: end of February",
              "Chapter 5, Usability study results: early April",
              "Chapter 6, Discussion and conclusion: mid-April",
              "Full draft: end of April, so there is time to revise before submission in May"]),
    "Platform comparison: I have now written down the six criteria (loading time, frame rate, file size, behaviour "
    "on a phone, features for visitors, control and cost) and the exact test conditions. In January I will repeat "
    "the measurements on a mid-range phone, so the choice of three.js is backed by numbers.",
    "Usability study: I had already prepared a plan, and I attach it. In short, participants do eight short tasks "
    "(among them finding a site, following the guided tour and taking a measurement), think aloud while doing "
    "them, and then fill in the SUS questionnaire. I plan 15–20 participants in three groups: geography and "
    "geology students, people without a geology background, and teachers or researchers. If you prefer, I can "
    "focus more on students. Could you also tell me whether the faculty needs ethics approval for such a study?",
    "Uploading: thank you, I will keep the loading part of the code separate, so a server option can be added later.",
    "Your other ideas: QR codes that open the right model on site are quick to add, so I would do them in January. "
    "Offline use would take a few more days; I would look at it after the study if there is time. For a Hungarian "
    "version I would need a native speaker to check the texts. I am happy to discuss which of these fit.",
    "Geology: thank you for offering to check it. Two points I am not sure about are the thrust fault at Broadhaven "
    "and the exact rock unit of the Kis-Gerecse wall.",
    "The code is public on GitHub with a README, and the source and licence of every model are listed in the app "
    "and in the repository.",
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
