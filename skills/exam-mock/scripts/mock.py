#!/usr/bin/env python3
"""Show where the marks went in a mock test, from a CSV with a row per question."""
import argparse
import csv
import sys
from collections import defaultdict

RESULTS = {"right", "wrong", "skipped"}


def load(handle):
    rows = []
    for line, row in enumerate(csv.DictReader(handle), 2):
        try:
            item = {
                "subject": row["subject"].strip(), "topic": row["topic"].strip(),
                "result": row["result"].strip().lower(), "marks": float(row["marks"]),
                "negative": abs(float(row["negative"] or 0)), "seconds": float(row["seconds"] or 0),
                "reason": (row.get("reason") or "").strip().lower() or "not noted",
            }
        except (KeyError, ValueError, AttributeError, TypeError) as error:
            raise ValueError(f"Line {line}: {error}")
        if item["result"] not in RESULTS:
            raise ValueError(f"Line {line}: result must be right, wrong or skipped.")
        rows.append(item)
    if not rows:
        raise ValueError("The file has no questions.")
    return rows


def lost(row):
    """Marks between this answer and a right one."""
    return {"right": 0, "skipped": row["marks"], "wrong": row["marks"] + row["negative"]}[row["result"]]


def summary(rows):
    score = sum(r["marks"] if r["result"] == "right" else -r["negative"] if r["result"] == "wrong" else 0 for r in rows)
    reasons, topics = defaultdict(float), defaultdict(lambda: [0, 0.0])
    names, subjects = {}, {}
    for r in rows:
        if r["result"] == "wrong":
            reasons[r["reason"]] += lost(r)
        part = subjects.setdefault(" ".join(r["subject"].lower().split()), [r["subject"], 0, 0, 0, 0.0])
        part[1 + ("right", "wrong", "skipped").index(r["result"])] += 1
        part[4] += {"right": r["marks"], "wrong": -r["negative"], "skipped": 0}[r["result"]]
        if not r["topic"]:
            continue
        name = (r["subject"], r["topic"])  # "ratio" and "Ratio " are one topic
        entry = topics[names.setdefault(tuple(" ".join(x.lower().split()) for x in name), name)]
        entry[0] += 1
        entry[1] += lost(r)
    attempted = [r for r in rows if r["result"] != "skipped"]
    right = sum(r["result"] == "right" for r in rows)
    return {
        "score": score, "full": sum(r["marks"] for r in rows),
        "accuracy": right / len(attempted) if attempted else 0, "attempted": len(attempted),
        "negative": sum(r["negative"] for r in rows if r["result"] == "wrong"),
        "right": right, "subjects": subjects, "no_topic": sum(not r["topic"] for r in rows),
        "cost": sum(lost(r) for r in rows if r["result"] == "wrong"), "open": sum(lost(r) for r in rows if r["result"] == "skipped"),
        "wasted": sum(r["seconds"] for r in rows if r["result"] == "wrong"),
        "reasons": sorted(reasons.items(), key=lambda x: -x[1]),
        "topics": sorted(((k, *v) for k, v in topics.items() if v[1]), key=lambda x: -x[2]),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file")
    ap.add_argument("--before", help="an older mock with the same pattern, to compare")
    a = ap.parse_args(argv)
    try:
        with open(a.file, encoding="utf-8-sig", newline="") as handle:
            rows = load(handle)
        old = None
        if a.before:
            with open(a.before, encoding="utf-8-sig", newline="") as handle:
                old = summary(load(handle))
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    s = summary(rows)
    print(f"Score {s['score']:g} of {s['full']:g}. Attempted {s['attempted']} of {len(rows)}, {s['accuracy']:.0%} right.")
    wrong = s["attempted"] - s["right"]
    print(f"{s['right']} right, {wrong} wrong (cost {s['cost']:g} marks against a right answer), {len(rows) - s['attempted']} skipped ({s['open']:g} marks left open).")
    print(f"Negative marking took {s['negative']:g}." + (f" Wrong answers used {s['wasted'] / 60:.1f} minutes." if s["wasted"] else ""))
    print("\nBy subject             right  wrong  skipped  accuracy  score")
    for key, (name, good, bad, skip, marks) in s["subjects"].items():
        line = lambda g, b, k, m: f"{g:5}  {b:5}  {k:7}  {(g / (g + b) if g + b else 0):8.0%}  {m:5g}"
        print(f"  {name[:20]:20} {line(good, bad, skip, marks)}")
        if old and key in old["subjects"]:
            before = old["subjects"][key]
            print(f"  {'  before':20} {line(*before[1:])}  change {marks - before[4]:+g} marks, {good + bad - before[1] - before[2]:+} attempts")
    if old:
        print(f"  Whole paper: {old['score']:g} before, {s['score']:g} now, {s['score'] - old['score']:+g}")
    print("\nWrong answers by reason (marks lost, penalty included)")
    for reason, marks in s["reasons"]:
        print(f"  {reason:14} {marks:g}")
    print("\nTopics to fix first (marks lost, wrong and skipped)")
    if s["no_topic"]:
        print(f"  {s['no_topic']} of {len(rows)} questions have no topic, so this list is not complete.")
    for (subject, topic), count, marks in s["topics"][:8]:
        print(f"  {marks:5g}  {subject}: {topic} ({count} question{'s' if count > 1 else ''}{', thin evidence' if count < 3 else ''})")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
