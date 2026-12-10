---
name: wp-audit
description: Independent claims audit and reader test of a finished draft. Use after /wp-draft.
---

1. Launch `evidence-auditor` with only the draft path, ledger and source log. Do not pass the thesis or research notes.
2. In parallel launch `copy-tester` for the 60-second test and skim test.
3. Write `05-audit.md`: the auditor's table, the copy tester's answers, and your decision on each item (fix / accept with reason / reject with reason).
4. Apply the fixes to `04-draft.md`, update the ledger where a claim was weakened, run `ai-ism-checker:ai-ism-checker` over any text you rewrote (keep it active voice), and re-run `python3 tools/wp.py draft-check <slug>`.
5. If the auditor blocks on a claim that cannot be fixed, cut it. Do not soften the audit.
