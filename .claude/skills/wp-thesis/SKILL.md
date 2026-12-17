---
name: wp-thesis
description: Propose three candidate conclusions from the evidence ledger and recommend one. Use after research. Ends at the thesis gate.
---

Precondition: for a project with analysis methods, `python3 tools/wp.py method-check <slug>` reports every method complete.

Read `docs/playbook-rules.md` section 2, `00-brief.md`, `01-research-notes.md`, the protocols and the ledger.

1. Write three candidate conclusions in `02-thesis.md`. Each must be a claim the evidence could support, not a topic. For each: evidence IDs, whether it changes the reader's decision, its weakest point, and the sponsor test.
2. Where the project used more than one method, say for each candidate where the methods agree and where they conflict (the ledger's `method` column shows which method each claim comes from). A conflict between methods is a finding; it goes in the paper.
3. Make at least one candidate uncomfortable for the sponsor or for the brief's starting assumption, if the evidence allows it.
4. Recommend one and say what choosing it costs.
5. Stop at the **thesis gate**. Laura picks (or rewrites) the chosen thesis; fill "Chosen thesis" with her wording. `python3 tools/wp.py approve <slug> thesis` records it. Run it only when she has told you, in this conversation, that she approves.
