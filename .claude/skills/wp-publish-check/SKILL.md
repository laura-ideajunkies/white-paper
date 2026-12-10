---
name: wp-publish-check
description: Pre-publication checklist for a whitepaper project. Ends at the publication gate.
---

Write `08-publication-check.md` with a pass / fail / needs-Laura line for each:

- `python3 tools/wp.py ledger-check <slug>` and `draft-check <slug>` both exit 0.
- Every cited expert view or case has `permission=granted`. List any outstanding.
- Contributor names, titles, quotes and intended use confirmed with each contributor. List who still needs asking.
- No internal links (Notion, email, working docs, findings IDs) in the paper or methods note.
- Source links open and go to the cited page. Quantitative wording matches the ledger.
- Methods note present, short, and does not imply representativeness.
- Calls to action are reader-owned first and genuinely useful.
- Worksheet works as a standalone page.
- `ai-ism-checker:ai-ism-checker` has been run on the final text of every reader-facing file, and `draft-check` shows no unexplained passive warnings.
- Third-party material and any named contributor approved for external use.

Stop at the **publication gate**. Do not run `approve` yourself. After approval, `python3 tools/wp.py export <slug> --version v1` writes the deliverables with the house file names.
