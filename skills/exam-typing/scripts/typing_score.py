#!/usr/bin/env python3
"""Score a typed passage with full and half mistakes, in any script."""
import argparse
import re
import sys
import unicodedata

HALF = ("punctuation", "spacing", "capitals", "swapped")


# Word processors swap these in. The person pressed the plain key.
PLAIN = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-", "\u2014": "-", "\u2011": "-",
                       "\u2026": "...", "\u00a0": " ", "\u200b": None, "\u200c": None, "\u200d": None, "\ufeff": None})


def plain(text):
    text = unicodedata.normalize("NFC", text).translate(PLAIN)
    if re.search("[\u0900-\u097f]", text):  # many Hindi layouts type | for the full stop
        text = text.replace("||", "\u0965").replace("|", "\u0964")
    return text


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
    band = max(32, len(t) - len(p) + 1)
    while True:  # leaving the middle by one word costs at least 0.5, so a cheap enough result is the best one
        end, cost, found = align_near(p, t, half, band)
        if cost <= band / 2 or band > len(p) + len(t):
            return end, found
        band = int(min(2 * cost, len(p) + len(t))) + 1  # the best result costs no more than this one


def joined(two, one, space, half):
    """Two words typed as one, or one as two. Returns the cost and the kinds, or None."""
    if two == one:
        return space, "spacing"
    if bare(two).casefold() == bare(one).casefold() != "":
        cost, kind = word_cost(two, one, half)
        return space + cost, "spacing+" + kind
    return None


def align_near(p, t, half, band):
    n, m = len(p), len(t)
    best = [{} for _ in range(n + 1)]
    back = [{} for _ in range(n + 1)]
    best[0][0] = 0
    far = float("inf")

    def relax(i, j, di, dj, cost, kind):
        if best[i][j] + cost < best[i + di].get(j + dj, far):
            best[i + di][j + dj] = best[i][j] + cost
            back[i + di][j + dj] = (di, dj, cost, kind)

    space = 0.5 if "spacing" in half else 1
    swap = 0.5 if "swapped" in half else 2
    for i in range(n + 1):
        for j in range(max(0, i - band), min(m, i + band) + 1):
            if j not in best[i]:
                continue
            if i < n and j < m:
                relax(i, j, 1, 1, *word_cost(p[i], t[j], half))
            if i < n:
                relax(i, j, 1, 0, 1, "left out")
            if j < m:
                relax(i, j, 0, 1, 1, "extra word")
            if i + 1 < n and j < m and (hit := joined(p[i] + p[i + 1], t[j], space, half)):
                relax(i, j, 2, 1, *hit)
            if i < n and j + 1 < m and (hit := joined(p[i], t[j] + t[j + 1], space, half)):
                relax(i, j, 1, 2, *hit)
            if i + 1 < n and j + 1 < m and p[i] != p[i + 1] and (p[i], p[i + 1]) == (t[j + 1], t[j]):
                relax(i, j, 2, 2, swap, "swapped")
    end = min(range(n + 1), key=lambda i: (best[i].get(m, far), -i))
    i, j, found = end, m, []
    while i or j:
        di, dj, cost, kind = back[i][j]
        words = " ".join(p[i - di:i]), " ".join(t[j - dj:j])
        if kind and "+" in kind:
            found.append((kind.split("+")[1], cost - space, *words))
            kind, cost = "spacing", space
        if kind:
            found.append((kind, cost, *words))
        i, j = i - di, j - dj
    return end, best[end].get(m, far), found[::-1]


def score(passage, typed, minutes, half=HALF):
    passage, typed = plain(passage), plain(typed)
    attempted, found = align(passage, typed, half)
    gaps = re.findall(r"\S+[ \t]{2,}\S+", typed)
    for gap in gaps[len(re.findall(r"\S+[ \t]{2,}\S+", passage)):]:
        found.append(("spacing", 0.5 if "spacing" in half else 1, "one space", gap))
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
        texts = [open(f, encoding="utf-8-sig").read() for f in (a.passage, a.typed)]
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
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
