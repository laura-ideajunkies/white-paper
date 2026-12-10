---
name: wp-run
description: Run a whole whitepaper project end to end from a prompt and source material, stopping at each human gate. Use when Laura asks for a whitepaper, or says "run the pipeline".
---

1. If no project exists, run `/wp-new`. If one does, run `python3 tools/wp.py status <slug>`.
2. Follow the `next` line it prints, invoking the matching skill: `/wp-brief`, `/wp-research`, `/wp-thesis`, `/wp-outline`, `/wp-draft`, `/wp-audit`, `/wp-package`, `/wp-publish-check`.
3. Stop at each gate (brief, thesis, publication). Summarise what is ready, give a recommendation, ask Laura to approve. Resume only after she has confirmed and the approval is recorded.
4. After each stage, run `status` again and report the one line of progress.
