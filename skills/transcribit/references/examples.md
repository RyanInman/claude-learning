# Before-and-after examples

Read this file when a transcript contains a case the SKILL.md example does not cover. Each pair
shows the raw utterance and the item the skill must produce from it.

## Contents

- [Unowned "we should"](#unowned-we-should)
- [Implicit recipient](#implicit-recipient)
- [Owner change mid-utterance](#owner-change-mid-utterance)
- [Tentative self-offer](#tentative-self-offer)
- [ASR-mangled name and number](#asr-mangled-name-and-number)
- [Decision, parked idea and open question in one turn](#decision-parked-idea-and-open-question-in-one-turn)
- [Solo memo with a self-reversal](#solo-memo-with-a-self-reversal)
- [Read-back message](#read-back-message)

## Unowned "we should"

Before: `we need to figure out the pricing thing`

After: **Draft three pricing tiers with cost-to-serve estimates and share them in #pricing.**
Owner: unassigned. Due: not stated. Done when: the doc is posted in #pricing. Basis: task inferred
from an expressed need, and nobody committed. Section: Needs confirmation (missing owner).

## Implicit recipient

Before: `[00:14:32] Speaker 2: yeah the the deck, uh, we should probably get that over to them`

After: **Send the revised deck to the client.** Owner: unassigned. Due: not stated. Source:
00:14:32 "we should probably get that over to them." Basis: task stated, recipient inferred ("them"
means the client, based on the topic at 00:12). Section: Needs confirmation.

## Owner change mid-utterance

Before: `I'll send it Monday, no wait, Monday's the offsite, let's say Wednesday. Actually you know what, Sam's closer to it, Sam can you take it?`

After: **Send the draft to the vendor.** Owner: Sam (proposed by Speaker 1). Acceptance: not heard.
Due: Wednesday (stated). Note: the owner changed mid-utterance from Speaker 1 to Sam, and the due
date changed from ~~Monday~~ to Wednesday. Section: Needs confirmation (missing acceptance).

## Tentative self-offer

Before: `Maybe I could take a stab at the onboarding doc if nobody else wants it?`

After: **Draft the onboarding doc.** Owner: Jordan. Strength: tentative self-offer. Due: not
stated. Section: Needs confirmation (confirm Jordan takes it).

## ASR-mangled name and number

Before: `[Speaker 3] I'll get the cube are numbers to Bree on`

After: **Send the Q4 numbers to Brianne.** Owner: Speaker 3 (diarization unverified). ASR
uncertainty: "cube are" can be "Q4" or "QR", and "Bree on" matches roster name "Brianne". Section:
Needs confirmation (uncertain terms).

## Decision, parked idea and open question in one turn

Before: `So we're going with Postgres. Someone should look at whether Aurora's cheaper at some point. Also does anyone know if the contract renews in March?`

After:
- Decision: use Postgres (stated).
- Parked idea: compare Aurora costs (no owner, no timeframe, "at some point").
- Open question: does the contract renew in March? (unanswered).

## Solo memo with a self-reversal

Before:

```
[00:00:05] Okay, things for this week. I'm gonna call the garage Tuesday about the brakes.
[00:01:40] Should I redo the bathroom tiles? Maybe in spring.
[00:02:30] The insurance renewal is 840 a year now, up from 790.
[00:03:15] Actually scratch the garage, Mike said he'd look at the brakes Saturday, so I'll just text Mike to confirm.
```

After:

```markdown
## Actions
- **Text Mike to confirm he will check the brakes Saturday** | Due: before Saturday | Done when: Mike replies | Why: replaces the garage call
  Basis: task stated, due inferred from the Saturday check | Source: 00:03:15 "I'll just text Mike to confirm."

## Needs a date or confirmation
None.

## Decisions
- **Have Mike check the brakes instead of the garage** | Supersedes: ~~call the garage Tuesday~~ (00:00:05) | Source: 00:03:15 "Actually scratch the garage"

## Parked ideas
- Redo the bathroom tiles, "maybe in spring" | Source: 00:01:40

## Reference
- Insurance renewal is 840 a year, up from 790 | Source: 00:02:30
```

The abandoned garage call appears only as a superseded position. It never appears as an action.

## Read-back message

Before: the record logs "Alex: finalize the Q3 budget draft, due today."

After:

```
Alex, here is what I logged for you from Tuesday's planning sync:
1. Finalize the Q3 budget draft, due today 5pm. You said: "I'll try to get the budget close by end of day" (00:22:10)
"Try to get it close" sounds tentative, so I put it under Needs confirmation. Please confirm or correct.
```
