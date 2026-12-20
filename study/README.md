# Usability study tools

For the sessions in March 2027 (see `writing/Usability_Study_Plan.docx`). Not part of the published app.

## During a session – `session.html`
1. Double-click `study/session.html` to open it in Chrome on the researcher's laptop.
2. **+ New participant** → the next code is suggested (P01, P02 …). Tick **Pilot session** for the 2 pilots.
3. Fill in setup and background, then for each task: **▶ Start** when you have finished reading the task, **■ Stop** at the answer, and click **Done alone / With hint / partly / Failed**. Add problems with a severity (1 cosmetic … 4 prevents the task) and notes.
4. Tick the SUS and learning answers (or type them in afterwards from the paper form); the SUS score appears at once.
5. **Export this session** after every session → save the file in `study/data/`.

Everything is kept only in this browser on this computer; nothing is sent anywhere. Always use the same browser, and export after each session as a backup. `study/data/` is excluded from git: the data never goes to GitHub.

## After all sessions – `analyse.py`
In the project folder:
```
python study/analyse.py study/data
```
It prints a summary and writes `tasks.csv`, `sus.csv`, `problems.csv` and `summary.txt` to `study/data/results/`: success rate and median time per task (all, per group, per device), SUS mean with 95 % confidence interval, problems by severity, first-model loading times. Pilot sessions are left out; add `--with-pilots` to include them.
