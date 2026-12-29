#!/usr/bin/env python3
"""Check an age limit on the cut-off date of an exam notice."""
import argparse
import datetime as dt
import sys


def day(text):
    for pattern in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y"):
        try:
            return dt.datetime.strptime(text, pattern).date()
        except ValueError:
            pass
    raise argparse.ArgumentTypeError(f"{text!r} is not a date like 01-08-2026")


def shift_years(date, years):
    try:
        return date.replace(year=date.year + years)
    except ValueError:  # 29 February in a year without one
        return date.replace(year=date.year + years, month=3, day=1)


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
    """First and last birth date allowed.

    Follows the common wording: completed the lower age, not yet reached the
    upper age. "18 to 27 on 01-08-2026" is 02-08-1999 to 01-08-2008.
    """
    first = shift_years(cutoff, -(oldest + relax)) + dt.timedelta(days=1)
    return first, shift_years(cutoff, -youngest)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--born", required=True, type=day)
    ap.add_argument("--on", required=True, type=day, help="cut-off date in the notice")
    ap.add_argument("--min", required=True, type=int)
    ap.add_argument("--max", required=True, type=int)
    ap.add_argument("--relax", type=int, default=0, help="extra years from the notice")
    a = ap.parse_args(argv)
    try:
        years, months, days = age_on(a.born, a.on)
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2
    first, last = window(a.on, a.min, a.max, a.relax)
    ok = first <= a.born <= last
    print(f"Age on {a.on:%d-%m-%Y}: {years} years, {months} months, {days} days")
    print(f"Birth dates allowed: {first:%d-%m-%Y} to {last:%d-%m-%Y}")
    print("AGE OK" if ok else "NOT ELIGIBLE BY AGE")
    if not ok:
        print("Too old for this limit." if a.born < first else "Too young for this limit.")
    print("Compare these two dates with the ones printed in the notice. The notice wins.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
