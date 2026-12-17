---
name: wp-new
description: Start a new whitepaper project. Use when Laura gives a topic, prompt or source material for a new whitepaper, or says "new whitepaper".
---

1. Agree a slug and title from the prompt (slug: lowercase, hyphens). Ask a question only if the topic is unclear.
2. Run `python3 tools/wp.py new <slug> --title "<Title>" --client "<client>"`.
3. If Laura supplied source material (files, links, transcript names, findings topics), put files in `projects/<slug>/sources/` and list the rest in the brief's "Source material supplied". Before saving anything given in confidence, read the data plan rules in `CLAUDE.md`: confidential material is anonymised on the way in.
4. Check the repo's visibility with `gh api repos/<owner>/<repo> --jq .visibility`. If it is public, do not commit the project folder; tell Laura and keep the project local until she names a private home for it.
5. Pre-fill `00-brief.md` from the prompt as far as it goes, then continue with `/wp-brief`.
