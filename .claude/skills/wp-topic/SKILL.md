---
name: wp-topic
description: Help Laura choose a whitepaper topic by building a shortlist of three non-obvious options from the client's own facts. Use at the start of a project when Laura asks for topic ideas, says she has no topic yet, or asks "what should the paper be about?". Skip it when she has already given a topic.
---

The obvious topic for a client is the one every agency, and every AI asked cold, would pitch. It feels right because it is familiar, and that is the problem: the client's buyers have read it already. This stage names that pick first, then moves away from it for a reason taken from the client's own facts.

The method is adapted from antialgorithm (https://github.com/mankidev/antialgorithm, MIT licence). The seed lists in `tools/wp_topic.py` are written for whitepapers.

## 1. Has Laura already got a topic?

If she has, write it under "Chosen topic" in `00-topic.md`, note "supplied by Laura" and go straight to `/wp-brief`. This stage is only for when she wants ideas.

## 2. Client intake

Fill the intake table in `00-topic.md`. Look before asking:
- the client's wiki or project pages in Notion, if connected
- earlier papers in the series and how they performed
- Laura's findings database, for what she has said about the client
- the client's website and recent announcements

Mark any answer you could not confirm as GUESS and anything unknown as UNKNOWN. Ask Laura only for what you still cannot fill, one question at a time, most important first: what the paper is for, then who should read it, then what the client can see that others cannot. If she wants ideas now and cannot answer, say which answers are guesses and build the shortlist anyway; then ask the one question that would change it most.

## 3. Name the default

Write the obvious topic in one line under "The default", plus one or two more. These are now off the table unless a client fact truly asks for one.

Do not swap the default for its well-known opposite. "AI is overhyped" is the second most common pitch after "AI is transforming everything".

## 4. Check what is already published

Search for what the client's competitors and the sector have published in the last 18 months: whitepapers, reports, surveys. Competitors are the firms the client loses work to; if the intake does not name them, search the sector and say so. Record five to ten in the table, with each one's main claim. Many vendor and press sites block automated reading: an item seen only in search results is recorded as "search result only", and its claim is described only as far as the search result shows it. A candidate that repeats one of them needs a new angle or goes.

## 5. Build the long list

Eight to twelve candidates, from three origins:

- **Client facts.** What the client sees that others do not: its client base, its data, its staff's daily work, its partners. A topic only this client could write.
- **Evidence gaps.** From the publication check and one or two official sources (a national survey or statistics release on the client's market): a figure that moved, two sources that disagree, a population nobody has studied, a claim everyone repeats without a source.
- **Seeds.** Run `python3 tools/wp_topic.py seed --count 3`. Seeds are logged to `docs/topic-history.jsonl` so later projects do not get the same ones; add `--no-log` for a test or practice run. Each seed gives an angle, a lens, a tension and an evidence route. Tie a seed to the client with a reason, or drop it. Never use a seed as a topic on its own. Keep an axis fixed with `--keep "lens=a supplier"` if it fits and the rest does not.

Never pick a candidate because it seems most interesting. That instinct lands in the same place for everyone.

## 6. Test every candidate

Reject a candidate that fails any of these, and record which tests it failed in the long-list table (rejected candidates stay in the list, so Laura can see what was considered):

1. It helps a named reader make a decision.
2. The client has a right to say it: a fact about the client explains why this paper comes from them.
3. It could be researched with the methods and access available: a literature review, plus coded synthesis, open data, a document corpus, case studies or interviews Laura can run.
4. It does not repeat something already published.
5. It is a claim, or could become one, and not just a subject.
6. The client would be comfortable publishing where the evidence might lead.
7. It fits the series, if there is one.

## 7. Write the shortlist

Three options, different in kind, not three versions of one idea. One may be the safe option, but say so, and never make it the only real choice. Fill every field for each option, including "the default it moves away from".

Then give one recommendation and its reason, in one sentence that uses a fact about this client.

Before showing Laura, ask of each option:
- Could this be a topic for a different client? If yes, it is too general.
- Is it what most agencies would pitch first? If yes, move it.
- Can I say why it fits this client, using a fact about them? If not, it has no reason.

Then run `python3 tools/wp_topic.py moves` (on the first project it will be empty) and compare the shortlist's main moves with recent projects' moves. If the recommended option repeats a recent move (the same angle, the same lens), it has become a default: pick a different kind of move, or say why this client needs it.

## 8. Laura chooses

Show the shortlist and the recommendation. Laura chooses, combines or rejects. Record her choice in her words under "Chosen topic". Then record the main move, in plain words and without client details:

`python3 tools/wp_topic.py moves add "angle: say-do gap; lens: out-of-hours phone; evidence: case studies"`

Then continue with `/wp-brief`, which turns the chosen topic into the decision statement and research design.

Write all of this in Laura's style: UK English, plain, no banned phrases. The shortlist is reference material for Laura, so the AI-ism checker is not required, but the working titles will become reader-facing, so keep them plain.
