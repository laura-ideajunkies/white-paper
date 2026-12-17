---
name: wp-selftest
description: Re-run the harness's evaluation set after changing the skills, agents, templates or tools - fresh agents build a small whitepaper with each method, then a script checks the results. Use when Laura asks to test the harness, or before merging a change to how the harness works.
---

The evaluation set lives in `tests/`. It is how we find out whether the instructions still work for an agent that has never seen this repo.

1. Run the quick check first: `python3 tests/smoke.py`. Fix any failure before going on.
2. Remove leftovers from a previous run: `python3 tests/check_trials.py --clean`.
3. For each file in `tests/trials/`, launch one general-purpose agent in parallel, giving it the file's full text as its task. These are trial projects with stand-in approvals; they never touch a real project.
   If this session cannot launch agents, say so and stop: a trial run by the same session that wrote the instructions does not test them.
4. When all have reported, run `python3 tests/check_trials.py`.
5. Report to Laura: which trials passed, then the friction each agent reported, grouped as instruction gaps, tool faults and misleading output. Propose fixes; do not change the harness until she agrees, unless she asked you to fix what the trials find.
6. Leave the trial projects in place until Laura has seen the results, then delete them with `python3 tests/check_trials.py --clean`. Never commit them.
