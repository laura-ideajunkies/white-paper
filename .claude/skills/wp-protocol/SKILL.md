---
name: wp-protocol
description: Write the protocol for each analysis method a project uses, after the literature review and before any data collection. Ends at the protocol gate.
---

Precondition: brief approved and the literature review written (`01-research-notes.md`). The review informs the protocols, so it comes first.

Read `docs/design/research-methods-phase-1.md`, the brief's research design and data plan, and the research notes.

For each method listed by `python3 tools/wp.py methods <slug>`:

1. Fill `protocols/<method>.md`. Decide the sample, the rules and the analysis plan now. Nothing is collected until Laura approves.
   - **A scoping look is allowed, and expected.** Before fixing the plan you may check what exists and what you can reach: which tables and base sizes a dataset has, whether the planned full-text route opens two or three sample papers, how many documents the frame is likely to hold. Record what you looked at in the protocol. Do not run the planned comparisons or code anything.
2. For coded methods, draft `data/<method>/codebook.md`: each variable with a definition, allowed values, a decision rule and an example. Say what counts as evidence for each variable (for example, whether an abstract's summary counts). Take examples from the literature review, or write "to add at the pilot". Use the literature review to choose variables that can answer the question.
3. Name the access tools. For academic papers: OpenAlex for the documented search; Consensus, SciSpace and Wiley connectors for full text where connected. If a tool is untested on this subject, plan a short trial and say so.
4. Apply the data plan field by field: what is kept, anonymised or dropped, and when.
5. State how disagreements between coders are settled.
6. Write the limits the paper will have to state.

Where the project uses more than one method (expert commentary counts), add a short integration note at the top of the first protocol: how the findings will combine, and what would count as the methods disagreeing.

**Amending a protocol after approval.** If a protocol proves unworkable, stop. Add an "Amendments" section at the end of the protocol with the date, what changes and why, and what had already been collected. Laura approves the amendment; record it with `python3 tools/wp.py approve <slug> protocol --note "<what changed>"`, which logs the re-approval. The methods note reports every amendment.

Stop at the **protocol gate**. Show Laura the protocols and codebooks, say what you recommend, and tell her that `python3 tools/wp.py approve <slug> protocol` records approval. Run it only when she has told you, in this conversation, that she approves.
