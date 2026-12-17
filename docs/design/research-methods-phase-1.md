# Design spec: research methods, phase 1

Status: built. Laura settled the open decisions on 17 December 2026; they are recorded below.

## Purpose

The harness runs one research method today: desk research with expert commentary on top. This spec adds four methods that produce original analysis, and it changes the harness so a brief can choose one method or several.

Phase 1 methods:

1. Coded synthesis of published research
2. Open data reanalysis
3. Document corpus analysis
4. Case studies

Phase 2, specified later: search results analysis and social listening.

Out of scope: analysis of survey data or other evidence collected by people, and any simulated respondents. A person still runs every interview. The harness keeps mining transcripts for expert commentary as it does now.

## Principles

1. **Desk research comes first, always.** Every project starts with a literature review, even where another method leads the paper. The review maps what is already known, and it shapes the protocols and the interview questions that follow.
2. **The brief picks the method or methods.** A project may use one method or a mix. The research question decides, and the brief records the reason.
3. **Each method has a stated job.** In a mixed design the brief says what each method is there to show and which method leads the argument.
4. **Decide the rules before collecting.** A protocol fixes the sample, the codes and the analysis plan before the harness gathers any data. Laura approves it at a new gate.
5. **Decide the data handling in the brief.** A data plan says what the project needs, where it comes from, who is identifiable and what the paper may publish.
6. **Anyone can re-run the analysis.** Saved scripts produce every figure. The audit re-runs them.
7. **A person checks the coding.** Two agents agreeing does not make a code right.

## Pipeline

| Stage | Output | Gate |
|---|---|---|
| Brief, with method choice and data plan | `00-brief.md` | brief |
| Literature review (every project) | research notes, source log, ledger | |
| Protocols, one for each method | `protocols/<method>.md` | **protocol** (new) |
| Collect, code and analyse, method by method | corpus table, coded data, analysis outputs, ledger rows | |
| Thesis | `02-thesis.md` | thesis |
| Outline, draft, audit, package | as now | |
| Publication check | `08-publication-check.md` | publication |

The protocol gate sits after the literature review, since the review informs the protocols. Laura approves all of a project's protocols together, with a short note on how the findings will combine.

## The data plan

The brief answers four questions.

1. What data does the question need? The harness collects only that.
2. Where does it come from: public material, or material given in confidence?
3. Who is identifiable: companies, named people, or both?
4. What may the paper publish? Each identifier is marked as named, anonymised or aggregated only.

Rules that apply to every project:

- The harness strips confidential material on the way in, before anything reaches the ledger or the repo.
- It removes individuals' names and usernames by default, whatever the rule for companies.
- A public source does not settle the question alone. Where the analysis ranks or criticises named firms, the brief records a second look at the commercial and legal risk.
- Where a small sample makes a firm recognisable without its name, the paper reports that group in aggregate.

## Shared parts

Every method uses the same parts.

- **Protocol.** The question, the source of the material, inclusion and exclusion rules, the codebook or question set, the analysis plan, the access tools and the known limits.
- **Corpus table.** One row for each item found, marked included or excluded with the reason. It supplies the counts for the methods note.
- **Codebook.** Each code has a definition, an example and a decision rule. The harness pilots it on about ten items, revises it once and then freezes it.
- **Coding.** Two agents code each item independently. The harness reports their agreement rate and lists every disagreement. A rule in the protocol settles disagreements.
- **Spot-check.** Laura checks a sample of coded items. The sample starts at 10% of the corpus, with a floor of five items. After seeing it she can raise or lower the size.
- **Analysis scripts.** Python scripts in the project folder produce each table and figure.
- **Ledger.** Findings enter the evidence ledger as a new claim type, `original-analysis`, with a `method` column. Each row points to the dataset, the codebook and the script behind it.
- **Methods note.** The harness builds it from the protocols and the corpus table.

## Method 1: coded synthesis

Use it when the question is "what does the published research say, taken together?". This is a systematic review with coding. It is a meta-analysis only when studies report effect sizes that can be pooled, and the paper should use the accurate name.

- **Protocol adds:** databases, search strings, date range, two screening stages (title and abstract, then full text), a quality rating for each study, extraction fields.
- **Steps:** run the documented search, screen, obtain full text, extract and code, analyse.
- **Outputs:** a flow count (found, screened, excluded with reasons, included), a coded table of studies, findings by code.
- **Access:** OpenAlex for the documented search, as anyone can repeat it. Consensus for full text and for following references and citations. SciSpace for a first-pass extraction table, which the coders check against the papers. Wiley for Wiley journals. None of the last three has been tested on our subject areas. The first project to use them runs a short trial before the protocol relies on them.
- **Rule on abstracts:** the harness codes full text only. A paper read only as an abstract is excluded and counted in the flow. It can still inform the literature review.
- **Limits to state:** the search and the codebook bound the result. Publication bias applies.

## Method 2: open data reanalysis

Use it when official or open datasets hold the answer and nobody has published the cut the question needs.

- **Protocol adds:** a dataset register (publisher, licence, wave, fieldwork dates, sample and base sizes, question wording), the planned comparisons, the smallest base size the project will report.
- **Steps:** download the published tables, record them in the register, run the scripts, check each figure against the publisher's own headline numbers.
- **Outputs:** tables and charts, each with its base size and question wording.
- **Access:** published tables need no login. Record-level data often needs a registered person to download it, so Laura supplies those files.
- **Limits to state:** the project inherits the questions someone else asked. Two surveys that ask different questions cannot be added together or ranked.

## Method 3: document corpus analysis

Use it when a set of comparable documents can answer the question, such as suppliers' terms, job adverts, policies or incident reports.

- **Protocol adds:** the sampling frame (which documents, and why those), the capture date, the codebook, and the data plan's rule for each field.
- **Steps:** build the frame, save a dated copy of every document, code, analyse.
- **Outputs:** the corpus table, coded data, findings by code, and anonymised examples where the data plan requires them.
- **Limits to state:** the frame decides the result, so the paper describes it. Documents record what an organisation says, and they may differ from what it does.

## Method 4: case studies

Use it when the question is "how did this play out?" and a sequence of decisions matters more than a count.

- **Protocol adds:** selection rules, the number of cases, one fixed set of questions asked of every case, and the source rule (primary accounts first).
- **Steps:** list candidate cases, select against the rules and record why each was chosen or dropped, answer the fixed questions for each case from sources, compare across cases.
- **Outputs:** one structured write-up for each case and a cross-case comparison.
- **Limits to state:** a case shows what happened once. The paper separates what a source documents from what it does not, and it never presents a case as typical.

## Mixed methods and expert commentary

- The brief names each method's job and the order of work.
- Expert commentary sits on top of any design. The literature review and the analysis shape the interview guide. A person runs the interviews, and the harness mines the transcripts.
- The ledger's `method` column lets the thesis stage show where methods agree and where they conflict. Conflicts go into the paper.

## What was built

- `templates/`: research design and data plan in the brief; a protocol for each method; a codebook; a case write-up.
- `tools/wp.py` and `tools/wp_methods.py`: the protocol gate; the `method` column and `original-analysis` claim type; corpus tables and a dataset register; coder agreement with kappa; the spot-check sample; re-runnable analysis; `method-check`; `import-research` and `verify` for the literature review.
- `.claude/skills/`: `wp-protocol` and one skill for each method. `wp-research` is the literature review.
- `.claude/agents/`: `coder`, used twice with no sight of the other coder's work.
- `tests/smoke.py`: an end-to-end check of the tools across all four methods.

## Decisions

1. Spot-check size: 10% to start, with a floor of five items. Laura can raise or lower it for each method after seeing the sample.
2. Abstract-only papers: excluded from a coded synthesis, allowed in the literature review.
3. Worked examples: either earlier paper in the series can serve.
4. Protocol approval is a formal gate, after the literature review.
5. Naming: decided for each project in the brief's data plan.
