---
name: wp-brief
description: Write the decision brief for a whitepaper project, including the research design and the data plan, before any research. Use after /wp-new or when 00-brief.md has placeholders.
---

Read `docs/playbook-rules.md` section 1, `docs/design/research-methods-phase-1.md` and `00-brief.md`.

1. Fill every field from what Laura has given you. Where something is missing, ask one question at a time, most consequential first: reader, then action, then purpose.
2. **Research design.** Pick the method or methods that fit the question. One method is fine; so is a mix. The literature review is always first. For each method chosen, state its job in the paper and the order of work, and say which method leads the argument.
   - Coded synthesis: "what does the published research say, taken together?"
   - Open data reanalysis: official or open datasets hold the answer and nobody has published the cut needed.
   - Document corpus analysis: a set of comparable documents can answer it (terms, job adverts, policies, reports).
   - Case studies: "how did this play out?", where a sequence of decisions matters more than a count.
   - Expert commentary: a person runs the interviews; the harness mines the transcripts.
   If the question needs survey fieldwork or any other evidence a person must collect, say so. Never simulate respondents.
3. **Data plan.** Answer the four questions. Decide, with Laura, what the paper may name, what it anonymises and what it reports only in aggregate. Public material may keep company names where they add to the research. Material given in confidence is stripped on the way in. Individuals are removed by default.
4. Challenge the brief the way a supervisor would. Flag two readers or two purposes, an "insight" that is a topic and not a claim, a method chosen for convenience, or a design that cannot answer the question.
5. Record the methods: `python3 tools/wp.py methods <slug> <method ...>` (for a desk-only paper, run it with `literature-review`). This creates `protocols/` and `data/` for each analysis method.
6. Stop at the **brief gate**. Tell Laura the brief is ready and that `python3 tools/wp.py approve <slug> brief` records her approval. Run it only when she has told you, in this conversation, that she approves.
