# Turning group meeting transcripts into actionable steps

Guidance and a ready-to-paste prompt for pulling actions, decisions and open questions out of multi-person meeting transcripts.

Compiled 3 December 2026 from a research report on transcript-to-action principles. Confidence levels are rough and deliberately conservative.

## The short version

In a group meeting, the hardest questions are who owns each item and whether they agreed to it. A solo voice memo has one speaker who owns nearly everything, so most of the effort there goes into sorting ideas from commitments and catching self-reversals.

## How group meetings differ from solo memos

| | Solo memo | Group meeting |
|---|---|---|
| Owner | Almost always the speaker | Has to be established; "we need to" and "someone should" stay unowned until a name is attached |
| What makes a commitment | The speaker's final stated intent | A request plus the owner's acceptance |
| Where an item's parts sit | One stream of speech | Spread across turns and speakers |
| Typical errors | Abandoned plans kept, ideas mistaken for tasks | Wrong person credited, oblique commitments missed |
| Confirmation | Quick self-review | Read-back to each owner; unconfirmed items stay draft |
| Output | One list plus a someday/maybe pile | Grouped by owner, with a decisions log and a topic record for people who were absent |

## Four changes to make for group meetings

1. **Assemble items across turns.** Purver et al. found that the task, owner, timeframe and agreement usually arrive in separate utterances, often from different people. Reading one line at a time yields incomplete items.
2. **Treat speaker labels as suspect.** A speaker-labelling mistake becomes a wrong owner, and Kirstein et al. list misattribution as its own class of error. A roster of names and roles is the cheapest fix.
3. **Record acceptance explicitly.** "Sam, can you take it?" with no audible reply goes to the needs-confirmation list. Holding silence as unconfirmed extends the agreement rule and has not been tested.
4. **Keep two layers of output.** In a study of an LLM meeting recap system, people wanted a short outcomes view for coordination and a separate topic view to see how decisions were reached.

## Confidence

Listed from most to least likely to hold. Opposing claims are rated alongside.

| Claim | Confidence | Basis |
|---|---|---|
| Ownership, agreement and attribution are the central problems in group meetings | Medium-high (~75-80%) | Meeting-specific research (Purver et al.; Kirstein et al.) |
| A short outcomes view plus a topic record serves a group better than either alone | Medium (~70%) | One user study of a meeting recap system |
| A request with no audible acceptance should be held as unconfirmed | Medium (~60%) | Extension of the agreement rule; untested |
| When one person overturns another's earlier position, the later one wins only if the group settles on it or that person holds the final call | Medium-low (~55%) | Extrapolated from research on single-speaker self-corrections |
| Opposing claim: the most recent statement always wins, whoever said it | Low (~30%) | Leaves out who has standing to decide |
| Opposing claim: silence after a request counts as acceptance | Low (~25%) | Conflicts with agreement being a required part of an action item |

## Prompt for an LLM

### How to use it

1. Fill in the four context blocks at the top. The roster matters most: names, roles, and who can assign work or make the final call.
2. Run the prompt. The model shows its working first, then the record.
3. Read NEEDS CONFIRMATION before anything else, then spot-check each owner in ACTIONS against its quote.
4. Send the read-back messages to the owners. Treat every item as a draft until its owner confirms.
5. Move confirmed actions into the task system each owner already uses, dated items into calendars, and decisions into a lasting log.

### The prompt

```
<transcript>
{{transcript with timestamps and speaker labels}}
</transcript>

<roster>
{{each person's name and role, and who can assign work or make the final call}}
</roster>

<glossary>
{{product names, acronyms, customer names}}
</glossary>

<agenda_and_open_items>
{{agenda and unfinished actions from earlier meetings, or "none"}}
</agenda_and_open_items>

Turn this group meeting transcript into a record people will act on. People will be held to what you write, so every item must rest on words in the transcript. Use only the transcript and the context above. Do steps 1-7 inside <working> tags, then write the final output inside <record> tags.

1. Speakers. Match each speaker label to the roster. Labels come from automatic software and are sometimes wrong, so note any label you cannot match and any place where the content suggests a label is wrong (for example, a speaker addressed by a different name).

2. Topics. List the topics discussed with start timestamps.

3. Quotes. For each topic, copy word for word every utterance that proposes, requests, assigns, accepts, declines, schedules, decides or reverses something. Include short replies such as "sure" or "I can't this week", because they settle who owns what.

4. Assemble. Build each action from its quotes. The task, owner, deadline and acceptance often come from different people several turns apart, so link them across turns. For each action record:
   - Task: starts with a verb and names a visible result.
   - Owner: one named person. "We", "the team" and "someone" count as no owner.
   - Due: the date or trigger as stated.
   - Acceptance: accepted (with quote), self-committed, declined, or not heard.
   - Strength: firm, tentative, or unowned.
   - Basis for each field: stated or inferred.
   Write "not stated" for anything missing. You may suggest an owner if you label it as a suggestion.

5. Reversals. When a speaker corrects themselves, keep their final position. When one person overturns another's earlier position, mark the earlier one superseded only if the group visibly settles on the new one or the roster gives that person the final call. Otherwise record an open disagreement.

6. Recall check. Re-read the transcript from start to end for commitments missing from your list. Look closely at asides, tangents and the last few minutes, where offhand promises tend to appear.

7. Support check. Compare each item with its quote. Remove or downgrade anything the quote does not support. Check names against the roster and glossary, and flag names, numbers and dates that look mis-transcribed.

<record> format:

ACTIONS BY OWNER (firm items that were accepted or self-committed)
[Owner]
- Task | Due | Done when | Why, in one line | Source: timestamp "quote"

NEEDS CONFIRMATION (tentative offers, requests with no acceptance heard, unowned items, uncertain names, numbers or dates; say what is missing)

DECISIONS (decision, who made it, any dissent, what it supersedes, source)

OPEN QUESTIONS AND DISAGREEMENTS

PARKED IDEAS

TOPIC RECORD (two or three sentences per topic on how the group reached its outcomes, written for people who were absent)

READ-BACK MESSAGES (one short message per owner listing what they committed to, with the quote, asking them to confirm or correct)

Keep ACTIONS to real commitments. When unsure whether something belongs there, put it under NEEDS CONFIRMATION.
```

## Known limits

- **Untested.** The prompt has not been run against a real transcript. The strictness of the ACTIONS section and the length of the topic record are the parts most likely to need tuning.
- **Two rules go beyond the evidence.** The cross-speaker reversal rule in step 5 and the "not heard" acceptance value are reasonable defaults drawn by extension from the research.
- **Borrowed evidence.** Parts of the underlying research come from neighbouring fields such as email and clinical documentation, so the size of any benefit in workplace meetings is uncertain.
- **Soft ground truth.** Trained annotators agreed only weakly on what counts as an action item in meeting transcripts, so some disagreement with the output is expected even when it is working well.

## Sources

- Purver et al., "Detecting and Summarizing Action Items in Multi-Party Dialogue" (SIGdial 2007): https://www.researchgate.net/publication/392500580_Detecting_and_Summarizing_Action_Items_in_Multi-Party_Dialogue
- Kirstein et al., work on error types in meeting summarization (EMNLP Findings 2024), author page: https://aclanthology.org/people/frederic-kirstein/
- Microsoft / University of Michigan study of an LLM-powered meeting recap system: https://arxiv.org/html/2307.15793v2
