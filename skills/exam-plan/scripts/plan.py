#!/usr/bin/env python3
"""Turn an exam date, daily hours and weak subjects into a dated study plan."""
import argparse
import datetime as dt
import json
import sys


DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")


def weight(subject):
    """More marks and a lower present score both earn more hours."""
    return subject["marks"] * (1.2 - subject["score"] / 100)


def validate(data):
    start = dt.date.fromisoformat(data["start"])
    exam = dt.date.fromisoformat(data["exam"])
    if (exam - start).days < 7:
        raise ValueError("A plan needs at least 7 days before the exam.")
    if not 0 < data["hours"] <= 16:
        raise ValueError("hours must be the real hours you have in a day, up to 16.")
    if not data["subjects"]:
        raise ValueError("Name at least one subject.")
    if set(data.get("off", [])) - set(DAYS):
        raise ValueError("off takes weekdays like Sun or Wed.")
    for s in data["subjects"]:
        if s["marks"] <= 0 or not 0 <= s["score"] <= 100:
            raise ValueError(f"{s['name']}: marks must be above 0 and score from 0 to 100.")
    return start, exam


def build(data):
    start, exam = validate(data)
    subjects, hours = data["subjects"], data["hours"]
    total_days = (exam - start).days
    final = min(15, max(3, total_days // 8))
    total_weight = sum(weight(s) for s in subjects)
    given = {s["name"]: 0.0 for s in subjects}
    share = {s["name"]: weight(s) / total_weight for s in subjects}
    off = {DAYS.index(d) for d in data.get("off", [])}
    rows, study, last_mock = [], 0.0, -1
    for n in range(total_days):
        date = start + dt.timedelta(days=n)
        if n == total_days - 1:
            rows.append((date, "Light", [("Papers, admit card, travel, sleep", 0)]))
            continue
        if date.weekday() in off:
            rows.append((date, "Off", [("Rest", 0)]))
            continue
        if n == 0 and data.get("mock_first"):
            last_mock = n
            rows.append((date, "Mock", [("First mock, to get real scores", hours)]))
            continue
        if n >= total_days - final:
            kind = "Mock" if (total_days - n) % 3 == 0 else "Revise"
            rows.append((date, kind, [("Full mock, then every mistake" if kind == "Mock" else "Own notes and mistake list", hours)]))
            continue
        full_mock_tomorrow = n + 1 == total_days - final and final % 3 == 0
        if n - last_mock >= 7 and not full_mock_tomorrow:
            last_mock = n
            rows.append((date, "Mock", [("Mock or sectional, then every mistake", hours)]))
            continue
        blocks = []
        for _ in range(min(2, len(subjects))):
            study += hours / min(2, len(subjects))
            used = {name for name, _ in blocks}
            name = max((s for s in given if s not in used), key=lambda s: share[s] * study - given[s])
            given[name] += hours / min(2, len(subjects))
            blocks.append((name, hours / min(2, len(subjects))))
        rows.append((date, "Study", blocks))
    return rows, given


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", help="JSON with start, exam, hours and subjects")
    a = ap.parse_args(argv)
    try:
        with open(a.file, encoding="utf-8") as handle:
            rows, given = build(json.load(handle))
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Cannot plan: {error}", file=sys.stderr)
        return 2
    print("Study hours by subject")
    for name, hours in sorted(given.items(), key=lambda item: -item[1]):
        print(f"  {name:22} {hours:.0f}")
    print()
    for date, kind, blocks in rows:
        text = ", ".join(name + (f" {hours:g} h" if hours else "") for name, hours in blocks)
        print(f"{date:%a %d %b %Y}  {kind:6}  {text}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
