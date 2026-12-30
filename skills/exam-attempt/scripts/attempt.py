#!/usr/bin/env python3
"""When a guess pays under negative marking, and what a cut-off asks of you."""
import argparse
import math
import sys
from fractions import Fraction


def number(text):
    """0.33 or 1/3"""
    try:
        return float(Fraction(text.strip()))
    except (ValueError, ZeroDivisionError):
        raise argparse.ArgumentTypeError(f"{text!r} is not a number like 0.5 or 1/3")


def guess_value(options_left, right, wrong):
    """Average marks from guessing among the options you could not rule out."""
    return (right - wrong * (options_left - 1)) / options_left


def break_even(right, wrong):
    """How sure you must be before an answer is worth marking."""
    return wrong / (right + wrong)


def needed(target, accuracy, right, wrong):
    """Questions to attempt for a target score, or None if it cannot be reached."""
    each = accuracy * right - (1 - accuracy) * wrong
    return math.ceil(target / each - 1e-9) if each > 0 else None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--right", type=number, required=True, help="marks for a right answer")
    ap.add_argument("--wrong", type=number, required=True, help="marks taken for a wrong one, like 0.5 or 1/3")
    ap.add_argument("--options", type=int, default=4)
    ap.add_argument("--questions", type=int, help="questions in the paper")
    ap.add_argument("--target", type=float, help="score you want")
    ap.add_argument("--accuracy", type=float, help="your accuracy in mocks, in percent")
    a = ap.parse_args(argv)
    a.wrong = abs(a.wrong)
    if a.right <= 0 or a.options < 2:
        ap.error("marks must be positive and there must be at least 2 options")
    if a.accuracy is not None and not 0 <= a.accuracy <= 100:
        ap.error("accuracy is a percentage from 0 to 100")
    if a.accuracy and a.accuracy <= 1:
        ap.error("accuracy is a percentage: write 80 for 80%")
    print(f"Mark an answer when you are more than {break_even(a.right, a.wrong):.0%} sure.\n")
    print("Options left   Average marks per guess")
    for left in range(a.options, 1, -1):
        value = guess_value(left, a.right, a.wrong)
        word = "no gain" if abs(value) <= 0.004 * a.right else "guess" if value > 0 else "leave it"
        print(f"{left:<14} {value:+.3f}  {word}")
    if a.target is not None and a.accuracy is not None:
        count = needed(a.target, a.accuracy / 100, a.right, a.wrong)
        print()
        if count is None:
            print("At this accuracy every attempt costs marks. Raise accuracy before speed.")
            return 0
        print(f"For {a.target:g} marks at {a.accuracy:g}% accuracy: attempt {count} questions.")
        if a.questions and count > a.questions:
            print(f"The paper has only {a.questions}. This target needs better accuracy.")
            least = (a.target / a.questions + a.wrong) / (a.right + a.wrong)
            print(f"With all {a.questions} attempted you need {math.ceil(least * 1000 - 1e-6) / 10:g}% right." if least <= 1 else "The target is higher than full marks.")
    print("\nThese are averages over many guesses, not a promise for one paper.")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
