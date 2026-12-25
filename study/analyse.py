"""Analyse the online usability study (public/study.html).

Usage (in the project folder):   python study/analyse.py study/data
  study/data = folder with
    - the CSV downloaded from the Google Form (Responses -> Download responses (.csv)), and/or
    - .json or .txt files with answers that participants copied by hand (one answer per file).
Pilot answers (link opened with ?pilot) are left out unless --with-pilots is given.

Writes to study/data/results/:
  tasks.csv     success rate and median time per task: all, per group, per device
  sus.csv       SUS score per participant
  comments.txt  the answers to "What should we improve?"
  summary.txt   everything in short, ready to read
"""
import csv
import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

# two-sided 95 % t values for n-1 degrees of freedom; larger n uses 1.96
T95 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
       11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131, 16: 2.120, 17: 2.110, 18: 2.101, 19: 2.093, 20: 2.086,
       21: 2.080, 22: 2.074, 23: 2.069, 24: 2.064, 25: 2.060, 26: 2.056, 27: 2.052, 28: 2.048, 29: 2.045}
TASK_NAMES = ["Find a site on the map", "Filter by rock type", "Follow the guided tour", "Measure", "Find the model credit"]
GROUPS = {"student": "Students", "public": "No geology background", "teacher": "Teachers / researchers"}


def records(folder):
    """Every answer found in the folder, as dicts (a later copy of the same id replaces an earlier one)."""
    out = {}
    for f in sorted(Path(folder).glob("*")):
        texts = []
        if f.suffix.lower() == ".csv":
            with f.open(encoding="utf-8-sig", newline="") as fh:
                for row in csv.reader(fh):
                    texts += [c for c in row if c.strip().startswith("{")]
        elif f.suffix.lower() in (".json", ".txt"):
            texts.append(f.read_text(encoding="utf-8"))
        for t in texts:
            try:
                r = json.loads(t)
            except json.JSONDecodeError:
                print(f"  skipped unreadable answer in {f.name}")
                continue
            if isinstance(r, dict) and r.get("tasks") and r.get("id"):
                out[r["id"]] = r
    return list(out.values())


def mean_ci(xs):
    m = st.mean(xs)
    if len(xs) < 2:
        return m, None
    h = T95.get(len(xs) - 1, 1.96) * st.stdev(xs) / len(xs) ** 0.5
    return m, (max(0.0, m - h), min(100.0, m + h))  # SUS runs from 0 to 100


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    folder = Path(args[0] if args else "study/data")
    rs = records(folder)
    if "--with-pilots" not in sys.argv:
        rs = [r for r in rs if not r.get("pilot")]
    if not rs:
        sys.exit(f"No answers found in {folder}")
    res = folder / "results"
    res.mkdir(exist_ok=True)
    lines = [f"Participants: {len(rs)}"]
    for key, names in (("group", GROUPS), ("device", None)):
        counts = defaultdict(int)
        for r in rs:
            counts[r.get(key)] += 1
        lines.append(f"  by {key}: " + ", ".join(f"{(names or {}).get(k, k)} {n}" for k, n in sorted(counts.items(), key=str)))
    lines.append(f"  median time for the whole study: {st.median(r['minutes'] for r in rs if r.get('minutes')):.1f} min")

    # tasks
    rows = [["task", "name", "subset", "n", "success_rate", "skipped", "median_seconds"]]
    lines.append("\nTasks (success rate, median time of successful attempts):")
    subsets = [("all", lambda r: True)] + [(f"group={g}", lambda r, g=g: r.get("group") == g) for g in GROUPS] \
        + [(f"device={d}", lambda r, d=d: r.get("device") == d) for d in ("phone", "tablet", "computer")]
    for i, name in enumerate(TASK_NAMES, 1):
        for label, keep in subsets:
            ts = [t for r in rs if keep(r) for t in r["tasks"] if t["task"] == i]
            if not ts:
                continue
            ok = [t for t in ts if t["ok"]]
            med = st.median(t["seconds"] for t in ok) if ok else None
            rows.append([i, name, label, len(ts), round(len(ok) / len(ts), 2), sum(t["skipped"] for t in ts), med])
            if label == "all":
                lines.append(f"  {i}. {name}: {len(ok)}/{len(ts)} = {len(ok) / len(ts):.0%}"
                             + (f", median {med:.0f} s" if med is not None else ""))
    with (res / "tasks.csv").open("w", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerows(rows)

    # SUS
    scores = [(r["id"], r.get("nickname", ""), r.get("group"), r.get("device"), r["sus_score"]) for r in rs if r.get("sus_score") is not None]
    with (res / "sus.csv").open("w", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerows([["id", "nickname", "group", "device", "sus"], *scores])
    m, ci = mean_ci([s[4] for s in scores])
    lines.append(f"\nSUS: mean {m:.1f}" + (f" (95 % CI {ci[0]:.1f}–{ci[1]:.1f})" if ci else "")
                 + f", n = {len(scores)}; target 68 → " + ("above" if (ci and ci[0] > 68) else "not clearly above" if m >= 68 else "below"))
    for g, name in GROUPS.items():
        xs = [s[4] for s in scores if s[2] == g]
        if xs:
            lines.append(f"  {name}: mean {st.mean(xs):.1f} (n = {len(xs)})")

    # loading times of the first site each person opened
    fv = [r["first_view_ms"] / 1000 for r in rs if r.get("first_view_ms")]
    md = [r["model_ms"] / 1000 for r in rs if r.get("model_ms")]
    if fv:
        lines.append(f"\nLoading on the participants' devices: first view median {st.median(fv):.1f} s, "
                     f"main model median {st.median(md):.1f} s (n = {len(md)})" if md else "")

    comments = [f"[{r.get('nickname') or r['id']}, {r.get('group')}, {r.get('device')}] {r['improve']}" for r in rs if r.get("improve")]
    (res / "comments.txt").write_text("\n".join(comments) + "\n", encoding="utf-8")
    lines.append(f"\n{len(comments)} improvement comments: see comments.txt")

    text = "\n".join(lines)
    (res / "summary.txt").write_text(text + "\n", encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(text)
    print(f"\nFiles written to {res}")


if __name__ == "__main__":
    main()
