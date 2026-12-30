#!/usr/bin/env python3
"""Check an age limit on the cut-off date of an exam notice."""
import argparse
import calendar
import datetime as dt
import sys


def day(text):
    for pattern in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
        try:
            return dt.datetime.strptime(text, pattern).date()
        except ValueError:
            pass
    raise argparse.ArgumentTypeError(f"{text!r} is not a date like 01-08-2026")


def length(text):
    """Years as months: 27, 17.5"""
    try:
        months = float(text) * 12
        if months < 0 or abs(months - round(months)) > 1e-6:
            raise ValueError
    except ValueError:
        raise argparse.ArgumentTypeError("write years like 18 or 17.5")
    return round(months)


def back(date, months):
    """The same day so many months earlier. 29 February becomes the 28th where there is none:
    who was born on 1 March is not yet a year older on 29 February."""
    year, month = divmod(date.year * 12 + date.month - 1 - months, 12)
    return dt.date(year, month + 1, min(date.day, calendar.monthrange(year, month + 1)[1]))


def age_on(born, on):
    """Completed years, months and days."""
    if born > on:
        raise ValueError("The birth date is after the cut-off date.")
    months = (on.year - born.year) * 12 + on.month - born.month
    if on.day < born.day:
        months -= 1
        before = on.replace(day=1) - dt.timedelta(days=1)
        days = max(before.day - born.day, 0) + on.day
    else:
        days = on.day - born.day
    return months // 12, months % 12, days


def window(cutoff, youngest, oldest, relax=0):
    """First and last birth date allowed. The three lengths are in years.

    Follows the common wording: completed the lower age, not yet reached the
    upper age. "18 to 27 on 01-08-2026" is 02-08-1999 to 01-08-2008.
    """
    first = back(cutoff, round((oldest + relax) * 12)) + dt.timedelta(days=1)
    return first, back(cutoff, round(youngest * 12))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--born", required=True, type=day)
    ap.add_argument("--on", required=True, type=day, help="cut-off date in the notice")
    ap.add_argument("--min", required=True, type=length, help="years, like 18 or 17.5")
    ap.add_argument("--max", required=True, type=length)
    ap.add_argument("--relax", type=length, default=0, help="extra years from the notice")
    a = ap.parse_args(argv)
    try:
        years, months, days = age_on(a.born, a.on)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2
    first, last = window(a.on, a.min / 12, a.max / 12, a.relax / 12)
    ok = first <= a.born <= last
    print(f"Age on {a.on:%d-%m-%Y}: {years} years, {months} months, {days} days")
    print(f"Birth dates allowed: {first:%d-%m-%Y} to {last:%d-%m-%Y}")
    print("AGE OK" if ok else "NOT ELIGIBLE BY AGE")
    if not ok:
        print("Too old for this limit." if a.born < first else "Too young for this limit.")
    print("Compare these two dates with the ones printed in the notice. The notice wins.")
    return 0 if ok else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
