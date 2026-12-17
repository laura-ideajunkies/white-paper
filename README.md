# Whitepaper harness

## What this is

This is a set of instructions and a few small tools that turn Claude Code into a research assistant for writing whitepapers.

Claude Code is Anthropic's AI assistant for working with files. It's usually used for software, but it can also search the web, read reports and PDFs, keep records and write documents. This repo gives it a step-by-step way of working: it finds and checks evidence, keeps a record of where every claim came from, drafts the paper, and stops at each point where a person needs to make the call.

You talk to it in plain English. You don't need to write code.

## Why I built it

I write research-led whitepapers for B2B clients. Most AI research tools give you a confident report with citations that may or may not say what the report claims. That doesn't work for a whitepaper with a client's name on it, so every claim in a draft here points to a row in an evidence ledger. Each row records the claim's source and what that source doesn't show. If a claim can't be traced, it doesn't go in.

The process follows my whitepaper playbook (`docs/playbook-rules.md`).

## What you need

- A Claude plan that includes Claude Code. See [claude.com](https://claude.com) for which plans do.
- A free [GitHub](https://github.com) account, so Claude Code can get a copy of this repo.
- Optional: Notion, Google Drive or Gmail connected to Claude, if your interview notes or source material live there.

## Getting started

1. **Make your own copy.** Sign in to GitHub, come back to this page and click **Fork** (top right). This puts a copy of the harness in your own account.
2. **Open it in Claude Code.** The simplest route is Claude Code on the web: go to [claude.ai/code](https://claude.ai/code), connect your GitHub account when it asks, choose your copy of this repo and start a session. You can also use Claude Code in the Claude desktop app or in a terminal; the [Claude Code docs](https://code.claude.com/docs) explain each one.
3. **Start a paper.** Type `/wp-run`, or just say what you want, for example: "I'd like to write a whitepaper for a client who runs IT support for small firms". Claude asks what it needs and tells you what happens next.
4. **Make the decisions it brings you.** It stops at four points (the brief, the research rules, the argument and final sign-off) and waits for you to say yes or ask for changes.
5. **Keep your files.** A session on the web doesn't last for ever. Claude sends you a download of the project at each decision point: save it somewhere safe. If your material is confidential, use Claude Code on your own computer, so the files never leave it.

Your copy on GitHub is public if you forked it from a public repo, so the harness never saves client material there. Project files stay in the session, or on your computer.

## How a paper gets made

`/wp-run` works out where a project has got to and runs the next stage, stopping whenever a decision is yours.

The stages, in order:

1. `/wp-new` sets up the project folder.
2. `/wp-topic` builds a shortlist of three topics, if you haven't got one already.
3. `/wp-brief` agrees who the paper is for, what they should decide, how we'll research it and what we're allowed to name.
4. `/wp-research` does the literature review. Every paper starts with one, even when another method leads.
5. `/wp-protocol` writes down the rules for any original analysis before any data is collected.
6. The method skills do that analysis (see below).
7. `/wp-thesis` puts forward three possible arguments, and you pick one.
8. `/wp-outline`, `/wp-draft`, `/wp-audit` and `/wp-package` write the paper, check it, and produce the worksheet and methods note.
9. `/wp-publish-check` runs the final checks before anything goes out.

You sign off four gates: the brief, the protocols, the thesis and publication. Claude prepares each one and says what it recommends, but it doesn't approve anything on your behalf.

## Research methods

Desk research is always first. On top of that, a brief can use one of these or a mix:

| Method | Skill | What you get |
|---|---|---|
| Coded synthesis | `/wp-coded-synthesis` | Published studies, found by a search anyone could repeat and then coded |
| Open data reanalysis | `/wp-open-data` | New cuts of official datasets, from scripts that can be re-run |
| Document corpus analysis | `/wp-document-corpus` | A set of comparable documents (terms, policies, job adverts) coded against the same questions |
| Case studies | `/wp-case-studies` | Documented events, each answered against one fixed set of questions |

Expert interviews sit on top of any of these. You run the interviews and the harness works through the transcripts.

For coded work, two agents code everything separately, without seeing each other's answers. The tools report how far they agree, and then you check a sample by hand (10% to start; you can ask for more or fewer once you've seen it).

## Choosing a topic

The obvious topic for a client is the one every agency would pitch, which usually means their buyers have read it already. `/wp-topic` writes that topic down first and takes it off the table. Then it checks what the sector has published recently, and builds options from what the client can see that others can't, from gaps in the evidence, and from random prompts (`tools/wp_topic.py`) that push it away from the first idea. A log of past choices stops last time's fresh angle turning into this time's default.

That approach is adapted from [antialgorithm](https://github.com/mankidev/antialgorithm) (MIT licence).

## What it won't do

- Fieldwork. Surveys and interviews need a person, and the harness never simulates respondents or makes up data.
- Design. It hands the designer a structure and a worksheet that works as a standalone page.
- Publish anything. The last say is always yours.

## Keeping client material private

A project folder holds transcripts, contributor names and working data, so projects stay out of this repo. `.gitignore` excludes `sources/`, and the skills check whether the repo is public before committing anything from `projects/`.

## Commands

The skills call these, but they're useful on their own too.

```
python3 tools/wp.py status [slug]                      where a project is, and what's next
python3 tools/wp.py approve <slug> <gate>              record a sign-off (brief, protocol, thesis, publication)
python3 tools/wp.py methods <slug> <method ...>        choose the research methods
python3 tools/wp.py import-research <slug>             merge research agents' findings into the ledger
python3 tools/wp.py verify <slug>                      re-open sources and check quoted wording
python3 tools/wp.py followups <slug>                   gaps and contradictions for a second research round
python3 tools/wp.py agreement <slug> <method>          compare the two coders
python3 tools/wp.py spotcheck <slug> <method>          draw your spot-check sample (--pct N to resize)
python3 tools/wp.py analysis-run <slug> --check        re-run the analysis and confirm the outputs match
python3 tools/wp.py method-check <slug>                is each method's work complete?
python3 tools/wp.py ledger-check <slug>                check the evidence ledger
python3 tools/wp.py draft-check <slug>                 check a draft against the ledger
python3 tools/wp.py endnotes <slug> --version v1       reader copy with numbered endnotes
python3 tools/wp_search.py search "<query>" --index all        academic search, saved if you add --save DIR
python3 tools/wp_search.py chain <doi>                 what a paper cites, and what cites it
python3 tools/wp_passages.py "<question>" <file ...>   find the right passages in a long document
```

## Testing changes

`python3 tests/smoke.py` checks the tools in a few seconds. The fuller check is `/wp-selftest`. It gives a fresh agent nothing but this repo and asks it to build a small whitepaper with each method, then `tests/check_trials.py` checks what came out. Run it after any change to how the harness works, because instructions that make sense to whoever wrote them don't always make sense to an agent seeing them cold.

## Credits

The academic search, citation chaining, passage ranking, second research round and test set follow ideas from [gpt-researcher](https://github.com/assafelovic/gpt-researcher) (Apache 2.0). No code was copied from it.

## Ideas and fixes welcome

If something doesn't work, an instruction is unclear, or you have an idea for a new research method or a better way of doing something, please [open an issue](https://github.com/laura-ideajunkies/white-paper/issues/new). No technical knowledge needed: describe what happened or what you'd change, in your own words. If you've made the change yourself, a pull request is welcome too.

Please don't paste client material, interview transcripts or anything confidential into an issue. Issues on this repo are public.

## Licence

MIT. You can use, copy and change this harness, including for paid client work, as long as you keep the licence notice. See `LICENSE`.
