# Whitepaper harness

Produces B2B industry whitepapers from a prompt plus source material. Every project starts with desk research (a literature review). A brief can add original analysis by one or more of four methods, and expert commentary on top.

Each whitepaper is one project in `projects/<slug>/`. The harness is generic. Nothing in it is specific to one client, sector or paper.

## Research methods

| Method | Use it when | Skill |
|---|---|---|
| Literature review | Always. It comes first on every project, even if only for context | `/wp-research` |
| Coded synthesis | "What does the published research say, taken together?" | `/wp-coded-synthesis` |
| Open data reanalysis | Open datasets hold the answer and nobody has published the cut needed | `/wp-open-data` |
| Document corpus analysis | A set of comparable documents can answer it | `/wp-document-corpus` |
| Case studies | "How did this play out?" A sequence of decisions matters more than a count | `/wp-case-studies` |
| Expert commentary | A person runs interviews; the harness mines the transcripts | within `/wp-research` |

The brief picks the method or methods that fit the question: one, or a mix. Each method has a stated job and an order. Design detail is in `docs/design/research-methods-phase-1.md`.

Out of scope: survey fieldwork and any other evidence a person must collect. If a brief needs it, say so and stop. Never simulate respondents, interviews or data.

## Pipeline

| Stage | Skill | Output | Human gate |
|---|---|---|---|
| Topic shortlist, if Laura wants ideas | `/wp-topic` | `00-topic.md` (three options, one chosen) | Laura chooses |
| Brief, with research design and data plan | `/wp-brief` | `00-brief.md` | **brief** |
| Literature review | `/wp-research` | `source-log.csv`, `evidence-ledger.csv`, `01-research-notes.md` | |
| Protocols, one for each analysis method | `/wp-protocol` | `protocols/<method>.md`, codebooks | **protocol** |
| Method work | the method skills above | `data/<method>/`, ledger rows | |
| Argument | `/wp-thesis` | `02-thesis.md` (three candidates, one chosen) | **thesis** |
| Plan | `/wp-outline` | `03-outline.md` | |
| Draft | `/wp-draft` | `04-draft.md`, reader copy with endnotes | |
| Audit | `/wp-audit` | `05-audit.md` | |
| Package | `/wp-package` | `07-action-asset.md`, `06-methods-note.md` | |
| Release | `/wp-publish-check` | `08-publication-check.md` | **publication** |

`/wp-new` scaffolds a project. `/wp-run` walks the whole pipeline and stops at each gate. `python3 tools/wp.py status <slug>` shows where a project is and the next step.

Gates are Laura's decisions. Never approve a gate on your own judgement. Present the material, say what you recommend and why, then stop. Record an approval with `wp.py approve` only when Laura has given it in the conversation.

Laura also acts inside the method work: she runs any interviews, and she fills the spot-check verdicts for coded methods.

## Hard rules

1. **Evidence ledger is the single source of claims.** Every statistic, expert view, case and finding in a draft carries an `[E-xxx]` tag that resolves to a verified ledger row. No tag, no claim. Run `wp.py draft-check` before declaring any draft done.
2. **Never invent or reconstruct a source.** A URL, figure, quote or author you did not read in this session does not go in the ledger. If a page could not be fetched, it stays a lead in `research/unopened-leads.json`.
3. **Record what each source does not show.** Sample, denominator, date, measured versus reported, and the limit of the claim. Put the caveat in the sentence beside the number.
4. **Scope discipline.** Do not turn one vendor's customer base, one platform's registrations or one incident into a general claim about the market. Label illustrative scenarios and practitioner interpretation as such.
5. **Contradictions are material.** When a source, an expert or a second method cuts against the thesis, record it in the research notes and show the difference in the paper.
6. **The auditor does not see the thesis rationale.** `/wp-audit` gives the `evidence-auditor` agent the draft and ledger only.
7. **Decide the rules before collecting.** No data collection for an analysis method before Laura approves its protocol. A scoping look at what exists and what is reachable is allowed while writing it. If a protocol proves unworkable, stop and tell her; an amendment is written into the protocol and approved again, never improvised.
8. **Two coders, then a person.** Coded methods use two `coder` agents who never see each other's work or the project's thesis. `wp.py agreement` reports how far they agree. Laura spot-checks a sample: 10% to start, and she can raise or lower it after seeing the sample (`wp.py spotcheck --pct N`).
9. **Full text only in a coded synthesis.** A paper read only as an abstract is excluded from coding and counted in the flow. Abstract-only sources are acceptable in the literature review, marked `read=abstract-only`.
10. **Every figure from original analysis comes from a saved script.** `wp.py analysis-run --check` must reproduce it.
11. **Follow the data plan.** The brief decides what the paper may name, anonymise or report only in aggregate. Confidential material is stripped on the way in, before it reaches the ledger or the repo. Individuals' names and usernames are removed by default.
12. **Third-party quotes and the findings database.** See "Expert commentary" below. These rules override convenience.

## Expert commentary (findings MCP, transcripts)

- Any finding with `permission_needed: true` is a third-party quote. Log it with `permission=needed`, keep the caveat text inside the quote exactly as supplied, and never use it in a final draft until the ledger row says `granted`. `draft-check` reports it.
- Transcript passages may be unattributed. Never attribute transcript words to a named person unless the transcript or the findings layer makes the speaker clear.
- Prefer `search_findings` for anything quotable. Use `search_transcripts`, `get_transcript` and `get_finding` for surrounding context.
- Log the finding ID or file name in `source-log.csv` (`url_or_ref`) so the methods note can say who contributed and how.
- Each expert gets a distinct job in the paper (the decision, trade-off or consequence they supply). Do not add a quote that supplies none.
- Disclose each contributor's relationship to the sponsor in the methods note.

## Source tiers

1. Primary data, official statistics, regulators, standards bodies, peer-reviewed work.
2. Vendor, analyst or association research with a disclosed method. Note who commissioned it.
3. Trade press, practitioner writing, conference talks.
4. Unsourced, marketing copy, aggregator posts, AI-generated summaries. Leads only. Not citable as evidence.

Default evidence bar, unless the brief says otherwise: each claim the thesis rests on has two independent sources, or one tier 1 source plus a stated limit. Flag sources older than three years unless the claim is historical.

## Working practice

- **Research agents write JSON, never the CSV files.** Several agents writing the ledger at once corrupt it. Agents write to `projects/<slug>/research/`; `wp.py import-research` merges them; `wp.py verify` re-opens sources and confirms the quoted wording.
- **No helper agents?** Some sessions cannot launch them. Then do each agent's work yourself, one pass at a time, writing the same files. For coding, do the second pass without opening the first and run `wp.py agreement --not-independent`. Tell Laura whenever this happens.
- **Academic search:** `tools/wp_search.py` searches OpenAlex, Semantic Scholar, PubMed Central and arXiv, follows citations, and saves each run so a search can be repeated.
- **Long documents:** `tools/wp_passages.py` ranks the passages of a transcript, report or paper against a question, to show where to read first. It matches words, not meaning.
- **Two research rounds.** After the first round, `wp.py followups` gathers its gaps and contradictions for a second, targeted round. A third round needs Laura's go-ahead.
- **Test changes to the harness.** After changing skills, agents, templates or tools, run `python3 tests/smoke.py`, then `/wp-selftest`, which has fresh agents build a small whitepaper with each method and checks the results.
- **Check access first.** A cloud session may block research sites. Test one fetch, tell Laura which hosts are blocked, and carry on with what is reachable. Agents do not request network changes. For academic papers use the OpenAlex and Crossref APIs, and the Consensus, SciSpace and Wiley connectors where they are connected.
- **Keep project material out of a public repo.** Check the repo's visibility before committing a project folder. If it is public, keep the project local and send Laura an archive at each gate.

## Conventions

- UK English throughout. Concise, plain, direct. No emojis.
- The phrases in `docs/banned-phrases.txt` are Laura's banned list. `draft-check` flags them. Also avoid "Not X. Not Y. Just Z" constructions and lists of three used as rhythm.
- "Harness" as a noun, for this tool, is allowed in repo documents. The verb is still banned.
- **Active voice by default.** Name who does what. Use passive only where the actor is unknown or irrelevant.
- **Run `ai-ism-checker:ai-ism-checker` over every piece of reader-facing text before it is shown to Laura**: the draft, any summary, the methods note, the worksheet and CTA, and again after any audit fix that rewrites text. Reference material for Laura (research notes, protocols, audit reports, ledger) is exempt.
- **Run `ai-ism-checker:ai-ism-checker` before every commit and every update to this repo.** It covers the commit message, the pull request title and description, `README.md` and any other prose you change. Fix what the checker flags, then commit. Mention the check in one line. Ignore findings that fire on markdown formatting, such as tables and command lists, and on "harness" used as a noun. If the skill is not available in the session, say so and ask Laura before committing.
- **Readers see numbered endnotes, never `[E-xxx]` tags.** The tags stay in `04-draft.md` so the checks can trace each claim. `python3 tools/wp.py endnotes <slug> --version vN` writes the copy that Laura, contributors or the designer see, with one numbered endnote for each source. A copy for sharing carries no editorial notes.
- Working files keep stable names. Deliverables are named `PROJECT NAME - Document name - version - mon-yy`.
- Ask one question at a time, and only when the answer changes what you do next.
- Playbook rules live in `docs/playbook-rules.md`. Read it before `/wp-brief` and `/wp-thesis`.

## Layout

```
CLAUDE.md  README.md
docs/        playbook-rules.md, banned-phrases.txt, design/, topic-history.jsonl
templates/   copied into each new project; protocols/ and method/ are copied when methods are chosen
tools/       wp.py (scaffold, ledger, gates, checks, export), wp_methods.py (method commands), wp_topic.py (topic seeds),
             wp_search.py (academic indexes and citation chaining), wp_passages.py (find passages in long documents)
tests/       smoke.py (fast check of the tools), trials/ and check_trials.py (the evaluation set for /wp-selftest)
.claude/     agents/ and skills/
examples/    worked brief
projects/    one folder per whitepaper
               sources/    raw material from Laura (read-only)
               research/   JSON from research agents
               protocols/  one protocol for each analysis method
               data/       one folder for each analysis method
               exports/    reader copies and archives
```
