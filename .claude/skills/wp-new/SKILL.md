---
name: wp-new
description: Start a new whitepaper project. Use when Laura gives a topic, prompt or source material for a new whitepaper, or says "new whitepaper".
---

1. Agree a slug and title from the prompt (slug: lowercase, hyphens). Ask a question only if the topic is genuinely ambiguous.
2. Run `python3 tools/wp.py new <slug> --title "<Title>" --client "<client>"`.
3. If source material was supplied (files, links, transcript names, findings topics), put files in `projects/<slug>/sources/` and list the rest in the brief's "Source material supplied".
4. Pre-fill `00-brief.md` from the prompt as far as it goes, then continue with `/wp-brief`.
