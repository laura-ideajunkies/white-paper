---
name: wp-new
description: Start a new whitepaper project. Use when Laura gives a topic, prompt or source material for a new whitepaper, or says "new whitepaper".
---

1. Agree a slug and title from the prompt (slug: lowercase, hyphens). Ask a question only if the topic is unclear.
2. Run `python3 tools/wp.py new <slug> --title "<Title>" --client "<client>"`. Leave `--client` out if there is no sponsor.
3. If Laura supplied source material (files, links, transcript names, findings topics), put files in `projects/<slug>/sources/` and list the rest in the brief's "Source material supplied". Before saving anything given in confidence, read the data plan rules in `CLAUDE.md`: confidential material is anonymised on the way in.
4. Check the repo's visibility. `git remote get-url origin` gives the owner and repo; then `gh api repos/<owner>/<repo> --jq .visibility`. If it is public, or you cannot tell (no remote, or the check fails), do not commit the project folder: keep the project local, tell Laura, and send her an archive at each gate.
5. Ask Laura whether she has a topic or wants a shortlist, unless her message already says. If she has one, record it under "Chosen topic" in `00-topic.md` ("supplied by Laura"), pre-fill `00-brief.md` from the prompt and continue with `/wp-brief`. If she wants ideas, continue with `/wp-topic`.
