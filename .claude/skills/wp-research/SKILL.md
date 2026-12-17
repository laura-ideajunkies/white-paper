---
name: wp-research
description: Run the literature review that opens every whitepaper project: desk research and expert-commentary review, building the source log and evidence ledger. Use after the brief gate is approved.
---

Precondition: `python3 tools/wp.py status <slug>` shows brief=yes. If not, stop.

The literature review comes first on every project, even when another method leads the paper. It maps what is known, and it shapes the protocols and any interview questions.

1. **Check access before you start.** Try one fetch of a source you will need. If the session blocks research sites, tell Laura which hosts are blocked and carry on with what is reachable. Research agents do not request network or environment changes; they list unreachable hosts in their output.
2. From the brief, write 4 to 8 research questions: the reader's starting point, the scale of the problem, what changes outcomes, what readers can do, what a sceptic would say, and "what would make the intended insight wrong?". Where the brief is interview-led, turn each practitioner claim into a question: what published evidence supports, qualifies or contradicts it?
3. Launch one `source-scout` agent for each question, in parallel. Each writes one JSON file to `projects/<slug>/research/`. Agents never edit the CSV files: several agents writing at once corrupt them.
4. If the brief names experts, transcripts, files in `sources/` or findings topics, launch `transcript-analyst` agents, which also write JSON to `research/`.
5. Merge: `python3 tools/wp.py import-research <slug>`. Sources nobody opened go to `research/unopened-leads.json` and are not citable.
6. Verify. `python3 tools/wp.py verify <slug>` re-opens each source and marks a row verified only where the quoted wording or every figure is on the page. Check the rest by hand; a row is `verified` only after you have seen the claim in the source. Abstract-only papers are acceptable here, marked `read=abstract-only`.
7. Run `python3 tools/wp.py ledger-check <slug>` and fix every error.
8. Write `01-research-notes.md`: evidence by theme, what each expert adds, contradictions, gaps, sources set aside. Keep gaps as gaps.
9. If the design includes expert commentary and interviews are still to run, draft the interview guide and advance briefs from the review, for Laura to use.
10. Report to Laura: counts, strongest findings, contradictions, gaps, permissions outstanding. Then `/wp-protocol` if the brief chose an analysis method, otherwise ask Laura to approve the protocol gate (which records that no analysis method is planned) and go to `/wp-thesis`.
