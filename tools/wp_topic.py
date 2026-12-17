#!/usr/bin/env python3
"""Topic seeds and the moves log for /wp-topic. Standard library only.

The approach is adapted from antialgorithm (https://github.com/mankidev/antialgorithm, MIT licence,
copyright 2026 mankidev): name the obvious pick first, then move away from it for a reason taken from
the client's own facts, and keep a log so that last time's escape does not become this time's default.
The seed lists below are written for whitepapers and are not copied from that project.

  python3 tools/wp_topic.py seed [--count N] [--keep axis=value] [--no-log]
  python3 tools/wp_topic.py moves                 list recent moves
  python3 tools/wp_topic.py moves add "<move>"    record the main move of a chosen topic

History lives in docs/topic-history.jsonl, which holds seeds and moves only, never client details.
"""
import argparse
import datetime as dt
import json
import random
import sys
from pathlib import Path

HISTORY = Path(__file__).resolve().parent.parent / "docs" / "topic-history.jsonl"
rng = random.SystemRandom()

AXES = {
    # the kind of insight the paper could deliver
    "angle": [
        "the gap between what people say and what they do",
        "a cost nobody counts",
        "a decision that belongs to nobody",
        "a dependency nobody has mapped",
        "the group the published research leaves out",
        "what the last public failure changed, and what it did not",
        "a number everyone quotes that has no source",
        "an old practice that matters again",
        "the problem that only shows at a hand-off",
        "what the buyer's own customers now demand",
        "the side effect of a popular fix",
        "where official data and practitioners disagree",
        "something small firms do better than large ones",
        "a rule on its way that few have read",
        "the worst day, not the average one",
        "the hidden work behind a tool sold as simple",
        "who pays when the plan meets reality",
        "what changes when the expert leaves",
    ],
    # whose day the paper looks through
    "lens": [
        "the person who answers the phone out of hours",
        "the finance director",
        "the newest member of staff",
        "a supplier",
        "the customer's customer",
        "the regulator or auditor",
        "the owner who is away",
        "the outside IT or service provider",
        "the operations lead on a Monday morning",
        "the person who signs the contract",
        "the team that inherits the system",
        "the insurer",
    ],
    # what makes the question urgent now
    "tension": [
        "a deadline", "a new or changing rule", "rising cost", "a recent public failure",
        "a shift in what buyers ask for", "staff turnover", "pressure to adopt AI",
        "a supplier that changed its terms", "a budget cut", "growth that outran the process",
        "a merger or a new owner", "a market that moved overnight",
    ],
    # where original evidence could come from
    "evidence": [
        "coded synthesis of published research",
        "reanalysis of an official dataset",
        "a corpus of comparable public documents",
        "case studies of documented events",
        "the client's own practitioners",
        "the client's own records, anonymised",
    ],
}


def load(kind):
    if not HISTORY.exists():
        return []
    out = []
    for line in HISTORY.read_text(encoding="utf-8").splitlines():
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if row.get("type") == kind:
            out.append(row)
    return out


def append(row):
    HISTORY.parent.mkdir(parents=True, exist_ok=True)
    row = {"date": dt.date.today().isoformat(), **row}
    with HISTORY.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def roll(keep, recent):
    seed = {}
    for axis, items in AXES.items():
        if axis in keep:
            seed[axis] = keep[axis]
            continue
        used = {r.get(axis) for r in recent}
        pool = [x for x in items if x not in used] or items
        seed[axis] = rng.choice(pool)
    return seed


def cmd_seed(a):
    keep = {}
    for kv in a.keep:
        k, _, v = kv.partition("=")
        if k not in AXES:
            sys.exit(f"no axis '{k}'; axes: {', '.join(AXES)}")
        keep[k] = v
    recent = load("seed")[-12:]
    for _ in range(a.count):
        s = roll(keep, recent)
        recent.append(s)
        if not a.no_log:
            append({"type": "seed", **s})
        print(json.dumps(s, ensure_ascii=False))


def cmd_moves(a):
    if a.action == "add":
        text = " ".join(a.text).strip()
        if not text:
            sys.exit('add needs the move, for example: moves add "angle: say-do gap; lens: supplier; evidence: document corpus"')
        append({"type": "move", "move": text})
        print(f"saved: {text}")
        return
    rows = load("move")[-a.last:]
    if not rows:
        print("no moves saved yet")
    for r in reversed(rows):
        print(f"{r.get('date', '?')}  {r['move']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    x = sp.add_parser("seed")
    x.add_argument("--count", type=int, default=3)
    x.add_argument("--keep", action="append", default=[], metavar="axis=value")
    x.add_argument("--no-log", action="store_true")
    x.set_defaults(f=cmd_seed)
    x = sp.add_parser("moves")
    x.add_argument("action", nargs="?", default="show", choices=["show", "add"])
    x.add_argument("text", nargs="*")
    x.add_argument("--last", type=int, default=12)
    x.set_defaults(f=cmd_moves)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
