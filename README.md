# Whitepaper agent pipeline

A Claude Code project for producing B2B industry whitepapers from a prompt and source material. Desk research plus expert commentary, built on Laura's whitepaper playbook (see `docs/playbook-rules.md`).

## Use

Open Claude Code in this folder, then:

```
/wp-run            start or resume a whitepaper; stops at each gate
```

or step by step: `/wp-new` → `/wp-brief` → `/wp-research` → `/wp-thesis` → `/wp-outline` → `/wp-draft` → `/wp-audit` → `/wp-package` → `/wp-publish-check`.

Three human gates (brief, thesis, publication) are recorded with `python3 tools/wp.py approve <slug> <gate>`. Claude prepares and recommends; you decide.

```
python3 tools/wp.py status [slug]
python3 tools/wp.py ledger-check <slug>
python3 tools/wp.py draft-check <slug>
python3 tools/wp.py export <slug> --version v1
```

## How it enforces the playbook

| Playbook rule | Mechanism |
|---|---|
| Brief the decision first | Research is blocked until the brief gate is approved |
| Find the argument before the introduction | `/wp-thesis` forces three candidate conclusions; you choose |
| Keep an evidence ledger | `evidence-ledger.csv` and `source-log.csv`; every claim needs sample, basis and "does not show" |
| Quotes and cases need permission | `permission` column; `draft-check` fails on `needed` |
| Caveat beside the number | `draft-check` warns on untagged figures; auditor checks caveats |
| Second reviewer checks the ledger | `evidence-auditor` sees draft and ledger, not the thesis rationale |
| 60-second test | `copy-tester` agent |
| Replace internal links before publication | `/wp-publish-check` |

## What it does not do

- Primary research. Gaps stay as gaps.
- Verify a claim by itself. Ledger rows are `unverified` until the main session has seen the figure in the source.
- Design. It hands over a heading hierarchy, labelled boxes, captioned figures and a standalone worksheet.

## Adding a whitepaper

Drop transcripts and PDFs into `projects/<slug>/sources/`, give Claude the prompt, run `/wp-run`. See `examples/` for a filled brief.
