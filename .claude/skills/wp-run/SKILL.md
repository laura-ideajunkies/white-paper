---
name: wp-run
description: Run a whole whitepaper project end to end from a prompt and source material, stopping at each human gate. Use when Laura asks for a whitepaper, or says "run the pipeline".
---

1. If no project exists, run `/wp-new`. If one does, run `python3 tools/wp.py status <slug>`.
2. Follow the `next` line it prints, invoking the matching skill:
   `/wp-topic` (only if Laura wants topic ideas) → `/wp-brief` → `/wp-research` (literature review, every project) → `/wp-protocol` → the method skills the brief chose (`/wp-coded-synthesis`, `/wp-open-data`, `/wp-document-corpus`, `/wp-case-studies`) → `/wp-thesis` → `/wp-outline` → `/wp-draft` → `/wp-audit` → `/wp-package` → `/wp-publish-check`.
3. Stop at each gate (brief, protocol, thesis, publication). Summarise what is ready, give a recommendation and ask Laura to approve. Record the approval only when she has given it in this conversation, then resume.
4. Laura also acts inside two stages: she runs any interviews, and she fills the spot-check verdicts for coded methods. Tell her plainly when the work is waiting on her.
5. After each stage, run `status` again and report the one line of progress.
6. Keep the work safe. If the repo is public, the project folder is not committed; send Laura an archive of the project at each gate.
