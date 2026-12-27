# Usability study (online)

Participants open one link, do 5 short tasks in the app and answer the 10 SUS questions – about 10 minutes, alone, on their own phone or computer. The page is `public/study.html`, published with the app:

- Study link: https://yasminegarsaa.github.io/geosite_viewer/study.html
- Pilot link (answers are marked as pilot and left out of the analysis): https://yasminegarsaa.github.io/geosite_viewer/study.html?pilot

The page records the time and answer of every task, checks the answers, and sends everything at the end as one text to a Google Form. Participants give only a nickname (no real names or e-mail addresses), so the answers can be told apart.

## One-time setup: the Google Form
1. In Google Forms create a blank form, e.g. "Geosite Viewer study". Add **one** question of type **Paragraph**, titled `data`.
2. Settings → Responses: **Collect email addresses: Do not collect**; turn off "Limit to 1 response" (no sign-in needed).
3. ⋮ menu → **Get pre-filled link** → type `test` in the question → **Get link** → copy it.
   The link looks like `https://docs.google.com/forms/d/e/<FORM_ID>/viewform?usp=pp_url&entry.123456789=test`.
4. In `public/study.html`, at the top of the script, set
   - `FORM_ACTION = 'https://docs.google.com/forms/d/e/<FORM_ID>/formResponse'`
   - `FORM_FIELD = 'entry.123456789'`
5. Push, open the pilot link once, and check that a response appears in the form.

If sending fails, the page shows the answers so the participant can copy them and send them by hand; save such answers as `.txt` files in `study/data/`.

## After the study – `analyse.py`
Download the responses (Responses → ⋮ → Download responses (.csv)) into `study/data/`, then in the project folder:
```
python study/analyse.py study/data
```
It writes `tasks.csv`, `sus.csv`, `comments.txt` and `summary.txt` to `study/data/results/`: success rate and median time per task (all, per group, per device), SUS mean with 95 % confidence interval compared with 68, loading times on the participants' devices, and the improvement comments. `study/data/` is excluded from git: the answers never go to GitHub.

## Chapter 5 from the answers

After the study, put the Google Form CSV in `study/data` and run (in `platform_tests/testbench/tools`):

    python make_chapter5.py

This writes `writing/Chapter5_Usability_Study.docx` with the participant, task and SUS tables, two figures
(`writing/figures/usability/`) and the numbers in the text. Pilot answers are left out. The comment themes are
added by hand in `THEMES` at the top of the script after reading `study/data/results/comments.txt`.
