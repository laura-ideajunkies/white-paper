---
name: wp-protocol
description: Write the protocol for each analysis method a project uses, after the literature review and before any data collection. Ends at the protocol gate.
---

Precondition: brief approved and the literature review written (`01-research-notes.md`). The review informs the protocols, so it comes first.

Read `docs/design/research-methods-phase-1.md`, the brief's research design and data plan, and the research notes.

For each method listed by `python3 tools/wp.py methods <slug>`:

1. Fill `protocols/<method>.md`. Decide the sample, the rules and the analysis plan now. Nothing is collected until Laura approves.
2. For coded methods, draft `data/<method>/codebook.md`: each variable with a definition, allowed values, a decision rule and an example. Use the literature review to choose variables that can answer the question.
3. Name the access tools. For academic papers: OpenAlex for the documented search; Consensus, SciSpace and Wiley connectors for full text where connected. If a tool is untested on this subject, plan a short trial and say so.
4. Apply the data plan field by field: what is kept, anonymised or dropped, and when.
5. State how disagreements between coders are settled.
6. Write the limits the paper will have to state.

Then write a short integration note at the top of the first protocol: how the methods' findings will combine, and what would count as the methods disagreeing.

Stop at the **protocol gate**. Show Laura the protocols and codebooks, say what you recommend, and tell her that `python3 tools/wp.py approve <slug> protocol` records approval. Run it only when she has told you, in this conversation, that she approves.
