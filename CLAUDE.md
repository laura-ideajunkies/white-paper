# Whitepaper harness

Produces B2B industry whitepapers from a prompt plus source material. The work is desk research (published studies, official statistics, regulator and standards material, vendor and analyst reports with disclosed methods) plus expert commentary (interview transcripts, voice notes, the findings database). It does not run primary research. If a brief needs original survey data, say so and stop; never simulate it.

Each whitepaper is one project in `projects/<slug>/`. The harness is generic. Nothing in it is specific to one client, sector or paper.

## Pipeline

| Stage | Skill | Output | Human gate |
|---|---|---|---|
| Brief | `/wp-brief` | `00-brief.md` | **brief** |
| Research | `/wp-research` | `source-log.csv`, `evidence-ledger.csv`, `01-research-notes.md` | |
| Argument | `/wp-thesis` | `02-thesis.md` (three candidates, one chosen) | **thesis** |
| Plan | `/wp-outline` | `03-outline.md` | |
| Draft | `/wp-draft` | `04-draft.md` | |
| Audit | `/wp-audit` | `05-audit.md` | |
| Package | `/wp-package` | `07-action-asset.md`, `06-methods-note.md` | |
| Release | `/wp-publish-check` | `08-publication-check.md` | **publication** |

`/wp-new` scaffolds a project. `/wp-run` walks the whole pipeline and stops at each gate. `python3 tools/wp.py status <slug>` shows where a project is and the next step.

Gates are Laura's decisions. Never approve a gate yourself. Present the material, say what you recommend and why, then stop.

## Hard rules

1. **Evidence ledger is the single source of claims.** Every statistic, expert view and case in a draft carries an `[E-xxx]` tag that resolves to a verified ledger row. No tag, no claim. Run `wp.py draft-check` before declaring any draft done.
2. **Never invent or reconstruct a source.** A URL, figure, quote or author you did not read in this session does not go in the ledger. If a page could not be fetched, log it with `read=paywalled` or `abstract-only` and do not cite details you could not see.
3. **Record what each source does not show.** Sample, denominator, date, measured versus reported, and the limit of the claim. Put the caveat in the sentence beside the number.
4. **Scope discipline.** Do not turn one vendor's customer base, one platform's registrations or one incident into a general claim about the market. Label illustrative scenarios and practitioner interpretation as such.
5. **Contradictions are material.** When a source or expert cuts against the thesis, record it in the research notes and show the difference in the paper.
6. **The auditor does not see the thesis rationale.** `/wp-audit` gives the `evidence-auditor` agent the draft and ledger only, so it checks the claims instead of agreeing with the argument.
7. **Third-party quotes and the findings database.** See "Expert commentary" below. These rules override convenience.

## Expert commentary (findings MCP, transcripts)

- Any finding with `permission_needed: true` is a third-party quote. Log it with `permission=needed`, keep the caveat text inside the quote exactly as supplied, and never use it in a draft until the ledger row says `granted`. `draft-check` blocks it.
- Transcript passages are raw and unattributed. The meetings corpus has no speaker labels. Never attribute transcript words to a named person unless the findings layer confirms it. Transcripts are internal context only; quote from findings, not from raw passages.
- Prefer `search_findings` for anything quotable. Use `search_transcripts`, `get_transcript` and `get_finding` for surrounding context.
- Log the finding ID or file name in `source-log.csv` (`url_or_ref`) so the methods note can say who contributed and how.
- Each expert gets a distinct job in the paper (the decision, trade-off or consequence they supply). Do not add a quote that supplies none.

## Source tiers

1. Primary data, official statistics, regulators, standards bodies, peer-reviewed work.
2. Vendor, analyst or association research with a disclosed method. Note who commissioned it.
3. Trade press, practitioner writing, conference talks.
4. Unsourced, marketing copy, aggregator posts. Leads only. Not citable as evidence.

Default evidence bar, unless the brief says otherwise: each claim the thesis rests on has two independent sources, or one tier 1 source plus a stated limit. Flag sources older than three years unless the claim is historical.

## Conventions

- UK English throughout. Concise, plain, direct. No emojis.
- The phrases in `docs/banned-phrases.txt` are Laura's banned list. `draft-check` flags them. Also avoid "Not X. Not Y. Just Z" constructions and lists of three used as rhythm.
- **Active voice by default.** Name who does what ("the IT provider restores the mailbox", not "the mailbox is restored"). Use passive only where the actor is unknown or irrelevant, and say so rather than hide the actor. `draft-check` flags likely passives as warnings.
- **Run `ai-ism-checker:ai-ism-checker` over every piece of reader-facing text before it is shown to Laura**: the draft, any summary or entry-point copy, the methods note, the worksheet and CTA, and again after any audit fix that rewrites text. Reference material for Laura (research notes, audit reports, ledger) is exempt.
- **Run `ai-ism-checker:ai-ism-checker` before every commit and every update to this repo.** It covers the commit message, the pull request title and description, `README.md` and any other prose you change. Fix what the checker flags, then commit. Mention the check in one line. Ignore findings that fire on markdown formatting, such as tables and command lists. If the skill is not available in the session, say so and ask Laura before committing.
- **Readers see numbered endnotes, never `[E-xxx]` tags.** The tags stay in `04-draft.md` so the checks can trace each claim. `python3 tools/wp.py endnotes <slug> --version vN` writes the copy for Laura, contributors and the designer, with one numbered endnote for each source.
- Working files keep stable names. Deliverables are exported with `wp.py export`, which names them `PROJECT NAME - Document name - version - mon-yy`.
- Ask one question at a time, and only when the answer changes what you do next.
- Playbook rules live in `docs/playbook-rules.md`. Read it before `/wp-brief` and `/wp-thesis`.

## Layout

```
CLAUDE.md  README.md
docs/        playbook-rules.md, banned-phrases.txt
templates/   copied into each new project
tools/wp.py  scaffold, ledger, checks, gates, export
.claude/     agents/ and skills/
examples/    worked brief
projects/    one folder per whitepaper (sources/ holds raw material, read-only)
```
