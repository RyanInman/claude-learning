---
name: transcribit
description: >-
  Turns a text transcript of speech (a group meeting, a 1:1, or a solo voice memo or brain dump)
  into a grounded record of actions, decisions, open questions and parked ideas. Every item carries
  a verbatim quote, a firm, tentative or unowned grade, and a stated or inferred label. Group
  meetings also get owner acceptance checks and read-back messages for each owner. Use whenever the
  user pastes or points to a transcript, meeting notes, call recording text, Otter, Fireflies,
  Granola, Teams or Zoom transcript, or voice memo and asks for "action items", "next steps",
  "to-dos", "takeaways", "what did we decide", "who owns what", "follow-ups", "meeting minutes" or
  "turn this into tasks", even if they never say "transcript". Do NOT use for summarizing written
  documents, email threads or chat logs that are not speech, or for a plain prose summary with no
  actions wanted.
---

# Transcribit

People get held to what this record says, so two rules come first. **Fidelity:** every item traces
to words in the transcript, and the record labels anything Claude inferred. **Recall:** Claude
hunts for missed commitments as hard as it guards against invented ones. AI-scribe audits find
omissions as often as hallucinations, and usually more often.

The skill runs in two modes. A **solo memo** has one speaker who owns nearly everything, so the work
is sorting ideas from commitments and catching self-reversals. A **group meeting** adds the two
hardest questions: who owns each item, and whether that person agreed.

## Workflow

### Step 0: Before starting

Get these facts first, because a wrong owner or a misread date turns into a broken promise:

1. **The transcript.** Use the file path or pasted text. Note whether it has timestamps and speaker
   labels.
2. **The mode.** Choose group if the transcript has two or more distinct speaker labels, or if
   speakers address each other by name. Choose solo if one voice speaks throughout in the first
   person. If the signals conflict, pick one and state the assumption in the record header.
3. **Group mode only: a roster.** Collect names, roles, and who can assign work or make the final
   call. The roster turns "Shawn" versus "Sean" from a guess into a lookup.
4. **A glossary.** Collect product names, acronyms and customer names, because speech recognition
   mangles these most often.
5. **The meeting date.** Get it to resolve "Thursday" or "end of next week" into dates.
6. **The agenda and earlier open items.** Use these if they exist. Otherwise record "none".

Extract answers from the conversation, the file name and the transcript header first. Then ask the
user once, in a single message, for whatever is still missing from items 3 to 6. If the user skips
the question, proceed. Mark every speaker match "unverified", and leave relative dates as stated.
If every fact is known, proceed without asking.

### Step 1: Match speakers

Match each speaker label to the roster. Diarization software assigns the labels and sometimes gets
them wrong, and a wrong label becomes a wrong owner. Note each label that matches no roster name.
Note each place where the content contradicts the label, for example when Speaker 2 is addressed as
"Priya" but the roster maps Speaker 2 to Sam. Skip this step in solo mode.

### Step 2: Segment by topic

List the topics with their start timestamps. For a transcript over about 45 minutes, run Steps 3
to 5 for one topic at a time. Models lose details in the middle of long contexts, and per-topic
passes give checkpoints the user can audit.

### Step 3: Extract quotes first

For each topic, copy verbatim every utterance that proposes, requests, assigns, accepts, declines,
schedules, decides, asks or reverses something. Include short replies such as "sure" or "I can't
this week", because those settle who owns what. Cut fillers with "..." if needed, but never change
a word. Write "none" for a topic with no such utterance.

Resolve self-repairs while quoting. In "Monday, no wait, Wednesday", Wednesday is the position and
Monday is struck. Keep the struck wording visible in the working notes as ~~Monday~~, so the user
can see the change.

### Step 4: Assemble items

Build each item from its quotes. Task, owner, timeframe and acceptance usually arrive in different
turns, often from different people. Link them across turns, because reading one line at a time
yields incomplete items.

Sort every item into one bin:

| Bin | Test |
| --- | --- |
| Action | Someone must do something, and the task names a visible result |
| Decision | The group or a person with the final call settled a choice |
| Open question | Someone asked something that nobody answered |
| Parked idea | An idea with no owner and no timeframe ("at some point", "would be nice") |
| Reference | A fact, number or constraint worth keeping (solo mode only) |

For each action, record these fields:

- **Task:** Start with a verb and name a visible result. "Look into pricing" fails because nobody
  can tell when it is done. "Draft three pricing tiers and post them in #pricing" passes.
- **Owner:** Name one person. "We", "the team" and "someone" count as no owner. The owner is the
  person who answers for the task, who is not always the person doing the work. A suggested owner
  is allowed if it carries the label "suggested".
- **Due:** Copy the date or trigger as stated. Add the resolved date in parentheses when the meeting
  date is known: "Thursday (2026-12-10)".
- **Acceptance (group mode):** Choose accepted (quote the reply), self-committed, declined, or not
  heard.
- **Strength:** Choose firm, tentative or unowned. "I'll send it Friday" is firm. "I can probably
  look into it" is tentative. "We need to" is unowned.
- **Basis:** Mark each field stated or inferred. Inference is allowed because it is often useful.
  The label lets the reader decide how far to trust it.

Write "not stated" for any missing field. Never fill a gap with a guess presented as fact.

### Step 5: Resolve reversals

When a speaker corrects themselves, keep their final position. When one person overturns another
person's earlier position, mark the earlier position superseded only in two cases: the group
visibly settles on the new position, or the roster gives that person the final call. Otherwise
record an open disagreement. The latest statement wins only for someone with standing to decide.

### Step 6: Run the recall check

Re-read the transcript from start to end. Compare it against the item list, not the other way
around. A reviewer who reads only the list approves it, because nothing visibly wrong is on the
page. Look hardest at asides, tangents and the last few minutes, where offhand promises such as
"oh and I'll ping legal" tend to appear. Add every missed item.

### Step 7: Run the support check

Compare each item with its quote. Remove any item the quote does not support, or downgrade it to
Needs confirmation. Check every name against the roster and glossary. Flag names, numbers and dates
that look mis-transcribed, for example "cube are" for "Q4". Do not silently correct them.

### Step 8: Write the record

Place every action in exactly one of two sections:

- **Actions:** firm items that the owner accepted or self-committed to.
- **Needs confirmation:** tentative offers, requests with no acceptance heard, unowned items, and
  items with an uncertain name, number or date.

When unsure, choose Needs confirmation. A short list of real commitments beats a long list padded
with discussion.

Print the record in chat. Then save the record and a working appendix to a markdown file. Name the
file `<transcript-stem>-actions.md` and place it next to the transcript. For pasted text, write
`transcript-actions-<YYYY-MM-DD>.md` in the working directory. The appendix holds the Step 1
speaker matches, the Step 2 topic list and the Step 3 quotes per topic. Keep the appendix out of
chat, because it makes the record harder to scan but lets the user audit any item later.

End the chat reply with the file path and one line telling the user what to do next. In group mode,
that line says: "Read Needs confirmation first, spot-check each owner against its quote, then send
the read-back messages. Treat every item as a draft until its owner confirms."

## Record templates

Use the template for the mode exactly. Readers learn where to look, so the sections must not move.
Omit a section's items, not its heading, and write "None." under an empty heading.

### Group mode

```markdown
# Action record: <meeting title or transcript file name>

Date: <meeting date or "not stated"> | Mode: group | Source: <path or "pasted"> | Speakers: <n of m matched to roster, or "unverified">

## Actions by owner

### <Owner> (<count>)
- **<Verb-first task>** | Due: <date or trigger> | Done when: <visible result> | Why: <one line>
  Acceptance: <accepted / self-committed> | Basis: <stated, or which fields are inferred> | Source: <timestamp> "<quote>"

## Needs confirmation
- **<Item>** | Missing: <owner / due / acceptance / uncertain term> | Suggested owner: <name (suggested) or "none">
  Source: <timestamp> "<quote>"

## Decisions
- **<Decision>** | Made by: <person or group> | Dissent: <name and quote, or "none heard"> | Supersedes: <earlier position or "nothing"> | Source: <timestamp> "<quote>"

## Open questions and disagreements
- **<Question or disagreement>** | Raised by: <name> | Who can answer: <name or "not stated"> | Source: <timestamp>

## Parked ideas
- <Idea> | Source: <timestamp>

## Topic record
### <Topic> (<start timestamp>)
<Two or three sentences on how the group reached its outcome, written for someone who was absent.>

## Read-back messages
### To <Owner>
<Name>, here is what I logged for you from <meeting>:
1. <Task>, due <due>. You said: "<quote>" (<timestamp>)
Please confirm or correct each item.
```

### Solo mode

```markdown
# Action record: <memo title or transcript file name>

Date: <date or "not stated"> | Mode: solo | Source: <path or "pasted">

## Actions
- **<Verb-first task>** | Due: <date or trigger> | Done when: <visible result> | Why: <one line>
  Basis: <stated, or which fields are inferred> | Source: <timestamp> "<quote>"

## Needs a date or confirmation
- **<Item>** | Missing: <due / firmness / uncertain term> | Source: <timestamp> "<quote>"

## Decisions
- **<Decision>** | Supersedes: <earlier position or "nothing"> | Source: <timestamp> "<quote>"

## Open questions
- <Question> | Source: <timestamp>

## Parked ideas
- <Idea> | Source: <timestamp>

## Reference
- <Fact, number or constraint> | Source: <timestamp>

## Self-review
- [ ] Each action is something I committed to, not something I only thought out loud.
- [ ] No abandoned plan survived a later change of mind.
- [ ] Each dated item is in my calendar, and each action is in my task manager.
```

Drop the "Source: <timestamp>" part when the transcript has no timestamps, but keep the quote.

## Example

Input (group mode; the roster says Dana is the team lead with the final call):

```
[00:03:10] Dana: Okay so the vendor contract. Marcus, can you get the redlines back to them?
[00:03:18] Marcus: Yeah, by Friday.
[00:03:40] Priya: Should we switch vendors entirely? Their support's been rough.
[00:03:52] Dana: Not this quarter. We stay with them.
[00:12:05] Dana: And someone needs to update the onboarding doc. Leo?
[00:12:09] Leo: Mm.
[00:21:44] Priya: Oh and I'll ping legal about the NDA before Thursday.
```

Output (abridged; meeting date 2026-12-03):

```markdown
## Actions by owner

### Marcus (1)
- **Send the contract redlines back to the vendor** | Due: Friday (2026-12-04) | Done when: the redlines reach the vendor | Why: the vendor contract is in negotiation
  Acceptance: accepted | Basis: stated | Source: 00:03:18 "Yeah, by Friday."

### Priya (1)
- **Ask Legal to review the NDA** | Due: before Thursday (likely 2026-12-10; said on a Thursday, so confirm) | Done when: Legal has the NDA | Why: not stated
  Acceptance: self-committed | Basis: task stated, exact date inferred | Source: 00:21:44 "I'll ping legal about the NDA before Thursday."

## Needs confirmation
- **Update the onboarding doc** | Missing: acceptance ("Mm" is not a clear yes), due date | Suggested owner: Leo (suggested)
  Source: 00:12:05 "someone needs to update the onboarding doc. Leo?"

## Decisions
- **Keep the current vendor this quarter** | Made by: Dana | Dissent: Priya, "Their support's been rough." | Supersedes: Priya's proposal to switch vendors | Source: 00:03:52 "Not this quarter. We stay with them."
```

Priya's NDA promise is the kind of aside that Step 6 exists to catch. Read
`references/examples.md` for before-and-after pairs covering a solo memo, a mid-sentence owner
change, an ASR-mangled name, and an unowned "we should".

## Gotchas

- **Silence is not acceptance.** "Sam, can you take it?" followed by a topic change goes to Needs
  confirmation. So do a grunt or "mm".
- **A "sure" belongs to the question it answers.** Check that the reply follows the request. If two
  requests came first, find which one it answers before crediting it.
- **Owner changes mid-utterance.** "I'll send it Monday, actually Sam's closer to it, Sam can you
  take it?" makes Sam the proposed owner. The first speaker owns nothing.
- **Over-extraction is the common failure.** A one-hour meeting often holds only four real
  commitments. "We should probably", "it'd be nice to" and brainstorm lists are parked ideas or
  unowned items, not actions.
- **Relative dates drift.** "Next Friday" said on a Thursday is ambiguous. Keep the phrase, add the
  most likely date, and flag the ambiguity.
- **Annotators disagree too.** Trained humans agree only weakly on what counts as an action item, so
  the grade and the quote matter more than the bin. Show the evidence and let the owner settle it.
- **The record is a draft.** Do not push items to a task manager or calendar unless the user asks.
  The owners have not confirmed them.
