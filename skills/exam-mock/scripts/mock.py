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
                "negative": float(row["negative"] or 0), "seconds": float(row["seconds"] or 0),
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
    for r in rows:
        if r["result"] == "wrong":
            reasons[r["reason"]] += lost(r)
        entry = topics[(r["subject"], r["topic"])]
        entry[0] += 1
        entry[1] += lost(r)
    attempted = [r for r in rows if r["result"] != "skipped"]
    right = sum(r["result"] == "right" for r in rows)
    return {
        "score": score, "full": sum(r["marks"] for r in rows),
        "accuracy": right / len(attempted) if attempted else 0, "attempted": len(attempted),
        "negative": sum(r["negative"] for r in rows if r["result"] == "wrong"),
        "wasted": sum(r["seconds"] for r in rows if r["result"] == "wrong"),
        "reasons": sorted(reasons.items(), key=lambda x: -x[1]),
        "topics": sorted(((k, *v) for k, v in topics.items() if v[1]), key=lambda x: -x[2]),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file")
    a = ap.parse_args(argv)
    try:
        with open(a.file, encoding="utf-8-sig", newline="") as handle:
            rows = load(handle)
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    s = summary(rows)
    print(f"Score {s['score']:g} of {s['full']:g}. Attempted {s['attempted']} of {len(rows)}, {s['accuracy']:.0%} right.")
    print(f"Negative marking took {s['negative']:g}." + (f" Wrong answers used {s['wasted'] / 60:.1f} minutes." if s["wasted"] else ""))
    print("\nWrong answers by reason (marks lost, penalty included)")
    for reason, marks in s["reasons"]:
        print(f"  {reason:14} {marks:g}")
    print("\nTopics to fix first")
    for (subject, topic), count, marks in s["topics"][:8]:
        print(f"  {marks:5g}  {subject}: {topic} ({count} question{'s' if count > 1 else ''}{', thin evidence' if count < 3 else ''})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
