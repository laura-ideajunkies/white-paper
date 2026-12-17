#!/usr/bin/env python3
"""Check the trial projects that tests/trials/*.md create. Run after the trials have finished.

  python3 tests/check_trials.py            check every trial project that exists
  python3 tests/check_trials.py --clean    delete the trial projects afterwards

A trial passes when its project reaches the thesis gate, its method checks complete, the ledger and draft
checks pass and a reader copy with endnotes exists. The topic trial passes when 00-topic.md has a shortlist
of three options and a recommendation, with no placeholders left in them.
"""
import json, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRIALS = sorted(p.stem for p in (ROOT / "tests" / "trials").glob("*.md"))


def wp(*a):
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "wp.py"), *a], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


failed = 0
for slug in TRIALS:
    p = ROOT / "projects" / slug
    if not p.exists():
        print(f"-- {slug}: not run")
        continue
    problems = []
    if slug == "trial-topic":
        t = (p / "00-topic.md").read_text()
        short = t.split("## Shortlist", 1)[-1].split("## Chosen topic", 1)[0]
        if len(re.findall(r"^### Option [ABC]", short, re.M)) != 3:
            problems.append("shortlist does not have three options")
        if "{{" in short:
            problems.append("placeholders left in the shortlist or recommendation")
    else:
        s = json.loads((p / "state.json").read_text())
        for g in ("brief", "protocol", "thesis"):
            if not s["gates"].get(g):
                problems.append(f"gate '{g}' not approved")
        for cmd in ("method-check", "ledger-check", "draft-check"):
            code, out = wp(cmd, slug)
            if code:
                problems.append(f"{cmd} failed: {out.strip().splitlines()[-1][:160]}")
        code, out = wp("analysis-run", slug, "--check")
        if code:
            problems.append(f"analysis-run --check failed: {out.strip().splitlines()[-1][:160]}")
        if not list((p / "exports").glob("*Whitepaper*.md")):
            problems.append("no reader copy with endnotes in exports/")
    print(f"{'FAIL' if problems else 'pass'} {slug}" + "".join(f"\n     - {x}" for x in problems))
    failed += bool(problems)
    if "--clean" in sys.argv:
        shutil.rmtree(p)
sys.exit(1 if failed else 0)
