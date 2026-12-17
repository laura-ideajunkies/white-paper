# Whitepaper harness

A Claude Code project for producing B2B industry whitepapers from a prompt and source material. Every paper starts with a literature review. A brief can add original analysis by any of four methods, with expert commentary on top. It is built on Laura's whitepaper playbook (see `docs/playbook-rules.md`).

## Use

Open Claude Code in this folder, then:

```
/wp-run            start or resume a whitepaper; stops at each gate
```

Or step by step: `/wp-new` → `/wp-topic` (if you want topic ideas) → `/wp-brief` → `/wp-research` → `/wp-protocol` → the method skills → `/wp-thesis` → `/wp-outline` → `/wp-draft` → `/wp-audit` → `/wp-package` → `/wp-publish-check`.

## Choosing a topic

If you have no topic yet, `/wp-topic` builds a shortlist of three. It names the obvious topic first, checks what competitors have already published, and builds options from the client's own facts, evidence gaps and random seeds (`tools/wp_topic.py`), so the shortlist avoids the pitch every agency would make. A moves log stops one project's escape becoming the next project's default. The approach is adapted from [antialgorithm](https://github.com/mankidev/antialgorithm) (MIT licence).

## Research methods

| Method | Skill | What it produces |
|---|---|---|
| Literature review (every project) | `/wp-research` | Source log, evidence ledger, research notes |
| Coded synthesis | `/wp-coded-synthesis` | A coded table of published studies and findings by code |
| Open data reanalysis | `/wp-open-data` | New cuts of official or open datasets, from saved scripts |
| Document corpus analysis | `/wp-document-corpus` | A coded set of comparable documents |
| Case studies | `/wp-case-studies` | Cases answered against one fixed set of questions |

The brief picks one method or a mix, and sets a data plan for what the paper may name or must anonymise. A person runs any interviews; the harness mines the transcripts.

## Gates

Claude prepares and recommends. You decide at four gates: brief, protocol, thesis and publication. You also fill the spot-check on coded work: 10% of items to start, more or fewer if you ask.

## Commands

```
python3 tools/wp.py status [slug]
python3 tools/wp.py methods <slug> <method ...>
python3 tools/wp.py import-research <slug>
python3 tools/wp.py verify <slug>
python3 tools/wp.py agreement <slug> <method>
python3 tools/wp.py spotcheck <slug> <method> [--pct N] [--report]
python3 tools/wp.py analysis-run <slug> [--check]
python3 tools/wp.py method-check <slug>
python3 tools/wp.py ledger-check <slug>
python3 tools/wp.py draft-check <slug>
python3 tools/wp.py endnotes <slug> --version v1
python3 tools/wp.py approve <slug> brief|protocol|thesis|publication
python3 tests/smoke.py
```

## How it enforces the playbook

| Rule | Mechanism |
|---|---|
| Brief the decision first | Research waits for the brief gate |
| Literature review first | The protocol gate refuses until the research notes exist |
| Decide the rules before collecting | Method work waits for the protocol gate |
| Every claim is traceable | Evidence ledger; `draft-check` fails on a claim with no verified row |
| Quotes and cases need permission | `permission` column; `draft-check` fails on `needed` |
| Two coders, then a person | `agreement` compares the coders; `method-check` waits for the spot-check |
| Full text only in a coded synthesis | `method-check` fails on an included paper with no full text |
| Analysis can be re-run | `analysis-run --check` compares outputs with the recorded run |
| Independent audit | The auditor sees the draft and ledger, not the thesis rationale |
| Readers see endnotes | `endnotes` writes the reader copy |

## What it does not do

- Survey fieldwork or interviews. A person does those.
- Simulated respondents or made-up data, ever.
- Design. It hands over hierarchy, boxes, captions and a standalone worksheet.

## Project material and privacy

A project folder holds transcripts, contributor names and working data. Keep it out of a public repo. `.gitignore` leaves `sources/` out; check the repo's visibility before committing anything else from `projects/`.
