"""Analyse the usability sessions exported from study/session.html.

Usage (in the project folder):   python study/analyse.py study/data
  study/data = folder with the exported .json files (one per session, or one "all sessions" file, or both).
Pilot sessions are left out unless --with-pilots is given.

Writes to study/data/results/:
  tasks.csv     success rate and median time per task: all, per group, per device
  sus.csv       SUS score per participant
  problems.csv  every problem with task, severity and participant, most severe first
  summary.txt   the same in short, ready to read
Follows section 7 of the study plan: success rate and median time per task; SUS mean with 95 % confidence interval
compared with 68; problems by severity (3–4 are fixed).
"""
import csv
import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

# two-sided 95 % t values for n-1 degrees of freedom (n up to 30); larger n uses 1.96
T95 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
       11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131, 16: 2.120, 17: 2.110, 18: 2.101, 19: 2.093, 20: 2.086,
       21: 2.080, 22: 2.074, 23: 2.069, 24: 2.064, 25: 2.060, 26: 2.056, 27: 2.052, 28: 2.048, 29: 2.045}
TASKS = 8


def load(folder, with_pilots):
    sessions = {}
    for f in sorted(Path(folder).glob("*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        for s in data if isinstance(data, list) else [data]:
            if isinstance(s, dict) and s.get("code") and s.get("tasks"):
                sessions[s["code"]] = s          # a later file replaces an earlier copy of the same participant
    return [s for s in sessions.values() if with_pilots or not s.get("pilot")]


def sus(s):
    if any(v is None for v in s["sus"]):
        return None
    return sum((v - 1) if i % 2 == 0 else (5 - v) for i, v in enumerate(s["sus"])) * 2.5


def mean_ci(values):
    n = len(values)
    if n == 0:
        return None, None, 0
    m = st.mean(values)
    if n == 1:
        return m, None, 1
    half = T95.get(n - 1, 1.96) * st.stdev(values) / n ** 0.5
    return m, half, n


def task_rows(sessions, label):
    rows = []
    for i in range(TASKS):
        done = [s["tasks"][i] for s in sessions if s["tasks"][i]["success"] is not None]
        if not done:
            continue
        rate = sum(t["success"] for t in done) / len(done)
        times = [t["ms"] / 1000 for t in done if t["ms"] > 0]
        rows.append({"who": label, "task": i + 1, "n": len(done), "success_rate_pct": round(rate * 100),
                     "done_alone": sum(t["success"] == 1 for t in done),
                     "with_hint": sum(t["success"] == 0.5 for t in done),
                     "failed": sum(t["success"] == 0 for t in done),
                     "median_time_s": round(st.median(times)) if times else "",
                     "hints": sum(t["hints"] for t in done)})
    return rows


def write_csv(path, rows):
    if not rows:
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def main():
    sys.stdout.reconfigure(encoding="utf-8")   # the Windows console cannot print ≥ and – otherwise
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    folder = Path(args[0] if args else Path(__file__).parent / "data")
    sessions = load(folder, "--with-pilots" in sys.argv)
    if not sessions:
        sys.exit(f"No sessions found in {folder}")
    out = folder / "results"
    out.mkdir(exist_ok=True)

    # tasks: everyone, then per group and per device
    groups = defaultdict(list)
    for s in sessions:
        groups[s.get("group") or "no group"].append(s)
        groups[s.get("device") or "no device"].append(s)
    rows = task_rows(sessions, "all")
    for key in sorted(groups):
        rows += task_rows(groups[key], key)
    write_csv(out / "tasks.csv", rows)

    # SUS
    sus_rows = [{"code": s["code"], "group": s.get("group", ""), "device": s.get("device", ""), "sus": sus(s),
                 "L1": s["learn"][0], "L2": s["learn"][1]} for s in sorted(sessions, key=lambda s: s["code"])]
    write_csv(out / "sus.csv", sus_rows)

    # problems, most severe first
    probs = [{"severity": p["sev"], "task": i + 1, "code": s["code"], "group": s.get("group", ""),
              "device": s.get("device", ""), "problem": p["text"]}
             for s in sessions for i, t in enumerate(s["tasks"]) for p in t["problems"] if p.get("text", "").strip()]
    probs.sort(key=lambda p: (-p["severity"], p["task"], p["code"]))
    write_csv(out / "problems.csv", probs)

    # summary
    lines = [f"Usability study – {len(sessions)} sessions"
             + ("" if "--with-pilots" in sys.argv else " (pilots left out)"), ""]
    for key in ("G1", "G2", "G3", "phone", "laptop"):
        if key in groups:
            lines.append(f"  {key}: {len(groups[key])}")
    lines += ["", "Tasks (all participants)", "  task  success  median time  done alone / with hint / failed"]
    for r in (r for r in rows if r["who"] == "all"):
        t = f"{r['median_time_s']} s" if r["median_time_s"] != "" else "–"
        lines.append(f"  {r['task']:>4}  {r['success_rate_pct']:>6} %  {t:>11}  {r['done_alone']} / {r['with_hint']} / {r['failed']}")

    lines += ["", "System Usability Scale (target ≥ 68)"]
    for label, group in [("all", sessions)] + [(k, groups[k]) for k in ("G1", "G2", "G3", "phone", "laptop") if k in groups]:
        vals = [v for v in (sus(s) for s in group) if v is not None]
        m, half, n = mean_ci(vals)
        if m is None:
            continue
        ci = f" (95 % CI {m - half:.1f}–{m + half:.1f})" if half is not None else ""
        lines.append(f"  {label:<7} mean {m:.1f}{ci}, n = {n}")

    for k, name in ((0, "L1 model helped to see the site"), (1, "L2 understand better how the rock formed")):
        vals = [s["learn"][k] for s in sessions if s["learn"][k] is not None]
        if vals:
            lines.append(f"  {name}: mean {st.mean(vals):.1f} of 5")

    lines += ["", "Problems by severity (fix 3 and 4)"]
    for sev, name in ((4, "prevents task"), (3, "serious"), (2, "slows down"), (1, "cosmetic")):
        lines.append(f"  {sev} {name}: {sum(p['severity'] == sev for p in probs)}")
    first = [s.get("firstModelSec") for s in sessions if str(s.get("firstModelSec", "")).strip()]
    if first:
        vals = [float(v) for v in first]
        lines += ["", f"First 3D model visible: median {st.median(vals):.1f} s, slowest {max(vals):.1f} s "
                      f"(target ≤ 5 s), n = {len(vals)}"]
    text = "\n".join(lines) + "\n"
    (out / "summary.txt").write_text(text, encoding="utf-8")
    print(text)
    print(f"Files written to {out}")


if __name__ == "__main__":
    main()
