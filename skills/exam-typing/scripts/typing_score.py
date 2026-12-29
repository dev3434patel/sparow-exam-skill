#!/usr/bin/env python3
"""Score a typed passage with full and half mistakes, in any script."""
import argparse
import sys
import unicodedata

HALF = ("punctuation", "spacing", "capitals", "swapped")


def bare(word):
    """Without the marks around it. A mark inside is part of the word: its and it's, 10.5 and 105 differ."""
    a, b = 0, len(word)
    while a < b and unicodedata.category(word[a]).startswith("P"):
        a += 1
    while b > a and unicodedata.category(word[b - 1]).startswith("P"):
        b -= 1
    return word[a:b]


def word_cost(want, got, half):
    if want == got:
        return 0, None
    if bare(want) and bare(want) == bare(got):
        return (0.5 if "punctuation" in half else 1), "punctuation"
    if bare(want) and bare(want).casefold() == bare(got).casefold():
        return (0.5 if "capitals" in half else 1), "capitals"
    return 1, "wrong word"


def align(passage, typed, half=HALF):
    """Cheapest reading of the typed words. Passage left untyped at the end is free."""
    p, t = passage.split(), typed.split()
    n, m = len(p), len(t)
    best = [[float("inf")] * (m + 1) for _ in range(n + 1)]
    back = [[None] * (m + 1) for _ in range(n + 1)]
    best[0][0] = 0

    def relax(i, j, di, dj, cost, kind):
        if best[i][j] + cost < best[i + di][j + dj]:
            best[i + di][j + dj] = best[i][j] + cost
            back[i + di][j + dj] = (di, dj, cost, kind)

    space = 0.5 if "spacing" in half else 1
    swap = 0.5 if "swapped" in half else 2
    for i in range(n + 1):
        for j in range(m + 1):
            if i < n and j < m:
                relax(i, j, 1, 1, *word_cost(p[i], t[j], half))
            if i < n:
                relax(i, j, 1, 0, 1, "left out")
            if j < m:
                relax(i, j, 0, 1, 1, "extra word")
            if i + 1 < n and j < m and p[i] + p[i + 1] == t[j]:
                relax(i, j, 2, 1, space, "spacing")
            if i < n and j + 1 < m and p[i] == t[j] + t[j + 1]:
                relax(i, j, 1, 2, space, "spacing")
            if i + 1 < n and j + 1 < m and p[i] != p[i + 1] and (p[i], p[i + 1]) == (t[j + 1], t[j]):
                relax(i, j, 2, 2, swap, "swapped")
    end = min(range(n + 1), key=lambda i: (best[i][m], -i))
    i, j, found = end, m, []
    while i or j:
        di, dj, cost, kind = back[i][j]
        if kind:
            found.append((kind, cost, " ".join(p[i - di:i]), " ".join(t[j - dj:j])))
        i, j = i - di, j - dj
    return end, found[::-1]


def score(passage, typed, minutes, half=HALF):
    attempted, found = align(passage, typed, half)
    halves = sum(cost == 0.5 for _, cost, _, _ in found)
    fulls = sum(cost for _, cost, _, _ in found if cost >= 1)
    mistakes = fulls + halves / 2
    keys = len(" ".join(typed.split()))
    gross = keys / 5 / minutes
    return {
        "attempted": attempted, "full": fulls, "half": halves, "mistakes": mistakes,
        "error": 100 * mistakes / attempted if attempted else 0, "gross": gross,
        "net": max(0, gross - mistakes / minutes), "kdph": keys / minutes * 60, "found": found,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("passage")
    ap.add_argument("typed")
    ap.add_argument("--minutes", type=float, required=True)
    ap.add_argument("--full", default="", help="kinds your notice counts as full: " + ",".join(HALF))
    a = ap.parse_args(argv)
    strict = {x.strip() for x in a.full.split(",") if x.strip()}
    if a.minutes <= 0 or strict - set(HALF):
        ap.error("minutes must be above 0 and --full takes only: " + ", ".join(HALF))
    try:
        texts = [unicodedata.normalize("NFC", open(f, encoding="utf-8-sig").read()) for f in (a.passage, a.typed)]
    except (OSError, UnicodeError) as error:
        print(error, file=sys.stderr)
        return 2
    s = score(*texts, a.minutes, tuple(k for k in HALF if k not in strict))
    print(f"Words attempted {s['attempted']}   Full mistakes {s['full']:g}   Half mistakes {s['half']}")
    print(f"Error {s['error']:.2f}%   Gross {s['gross']:.1f} WPM   Net {s['net']:.1f} WPM   {s['kdph']:.0f} key depressions an hour")
    for kind, cost, want, got in s["found"]:
        print(f"  {cost:g}  {kind:12} {want or '-'}  >  {got or '-'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
