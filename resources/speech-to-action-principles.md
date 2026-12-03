# Turning Transcribed Speech into Actionable Steps: A Ranked, Evidence-Graded Set of Principles

The most important rule is fidelity. Every step you pull from a transcript should trace back to something that was actually said. Mark it as stated or inferred, and never fill in an owner, date or task that the speaker did not supply. The second most important rule is to hunt for what was missed with the same care, because research on meeting summaries and AI medical scribes finds omissions as often as fabrications, and usually more often. Everything else in this report makes extraction more useful. Those two rules make it safe to act on.

## TL;DR

- **Ground first, then structure.** Treat each action item as a four-part object: task, owner, timeframe, agreement. This is the scheme Purver et al. used to annotate the ICSI meetings. Write it as a GTD-style "next physical, visible" action with a done-criterion. Link every item to a quote or timestamp, label it *stated* or *inferred*, and send missing owners and dates to a "needs confirmation" list rather than guessing.
- **Resolve the speech before you extract from it.** Spoken language has false starts, self-repairs and reversals that a speaker makes mid-stream. The speaker's final position wins, and abandoned versions should be dropped. Detecting commitments is hard even for humans: annotators of ICSI action items reached only κ≈0.36. So grade each commitment as firm, tentative or unowned instead of treating it as yes or no.
- **Close the loop with a person.** Clinical handoffs, after-action reviews and Apple's DRI practice all end the same way: one named owner per item and a read-back or confirmation step. The I-PASS handoff program reported 23% fewer medical errors. Keep the output short and ranked, with the "why" attached. Send it to the task manager, calendar or follow-up message where the work will actually happen.

## Key Findings: The Ranked Principles

Confidence ratings reflect how strongly the evidence supports each principle *as applied to transcript-to-action work*. Many of the sources come from neighbouring fields such as email, clinical documentation and handoffs, so the step from their findings to this task is often an inference. Each entry notes where that is the case.

### 1. Every item must be traceable to the transcript, and inferred content must be labeled as inferred
**Confidence: high (~90%).**

*Statement:* Attach a supporting quote or timestamp to every action, decision and owner, and tag each as *stated* (said explicitly) or *inferred* (your interpretation).

*Rationale and evidence (observed):* Errors pile up at both stages of the pipeline. At the speech-recognition stage, Koenecke et al.'s FAccT 2024 study "Careless Whisper" found that OpenAI's Whisper invented entire phrases or sentences in about 1% of transcriptions.\[1\] Of the 312 hallucinated transcriptions they examined, 38% contained explicit harms such as invented violence, false associations or false authority.\[2\] These were more likely when speech had long pauses or disfluencies.\[3\] At the summarization stage, a Microsoft/University of Michigan study of an LLM meeting-recap system notes that "even for large models like GPT-4, summarizing long-form meeting style dialogues leads to hallucinations," citing the TofuEval benchmark. It also cites Ramprasad et al. (ACL 2024), who found that LLMs produce "circumstantial inference": conclusions the meeting never stated, drawn from the dialogue.\[4\] That can help, but it is unreliable. Kirstein et al.'s error taxonomy for meeting summaries (EMNLP Findings 2024) lists "wrong references" as a distinct error class, in which the model "misattributes statements, opinions, or actions to incorrect meeting participants."\[5\] Anthropic's own prompting documentation recommends that for long documents the model "extract word-for-word quotes first before performing its task," and says this reduces hallucinations.\[6\]

*Inferred:* The stated/inferred label matters because inference is sometimes valuable, as Ramprasad et al. note. Banning it outright would throw away useful synthesis. Labeling it lets the reader decide how far to trust it.

*Before:* `[00:14:32] Speaker 2: yeah the the deck, uh, we should probably get that over to them`
*After:* **Send the revised deck to the client.** Owner: *unassigned (needs confirmation)*. Due: *not stated*. Source: 00:14:32, Speaker 2: "we should probably get that over to them." Status: *stated task, inferred recipient ("them" = client, based on the topic at 00:12)*.

### 2. Search for what was missed as deliberately as for what was invented
**Confidence: high (~85%).**

*Statement:* After extracting, run a separate recall pass that asks what commitments, decisions or deadlines in the transcript are missing from the output.

*Rationale and evidence (observed):* Ambient clinical scribes are the most heavily audited speech-to-structured-output systems, and they consistently show omissions as the dominant error. A pragmatic pilot published in JMIR Medical Informatics reviewed 356 AI-scribe notes. It found accidental omissions in 18% of notes, hallucinations in 11.5% and accidental inclusions in 9.3%.\[7\] A narrative review in Cardiovascular Diagnosis and Therapy summarizes a simulated study by Biro et al. (JMIR 2025) of two commercial scribes, 44 notes in total. It found 127 errors, and omissions made up 83% of one product's errors and 54% of the other's. Asgari et al. (npj Digital Medicine, 2025) reviewed 12,999 sentences across 450 clinical notes and found hallucinations in 1.47% of sentences, 44% of them major, while 3.45% of transcript sentences (1,712 of 49,590) were omitted. Omissions are also harder to catch automatically. A 2026 arXiv preprint, "LLM Judges Verify Presence, Not Absence," found that LLM judges told flawed notes from clean ones at 0.79–0.94 for added or altered content but only 0.50–0.63 for omissions, close to a coin flip.\[8\] Kirstein et al. likewise found that standard automatic metrics capture missing information poorly.\[9\]

*Inferred:* A reviewer who reads only the generated list will tend to approve it, because nothing visibly wrong is on the page. The recall pass therefore has to start from the transcript and check against the list.

*Before:* The AI list has three items. Buried at 00:41:10 is: "oh and I'll ping legal about the NDA before Thursday."
*After:* The recall pass adds: **Ask Legal to review the NDA.** Owner: Priya (stated, self-committed). Due: before Thursday (stated). Source: 00:41:10.

### 3. Resolve self-repairs and reversals so the speaker's final intent wins
**Confidence: high for the principle (~85%); medium for automated execution (~60%).**

*Statement:* Before extracting anything, collapse false starts, restarts and corrections. If a speaker or the group changes position later, the last settled position replaces the earlier one. Keep a note of the reversal when the change itself matters.

*Rationale and evidence (observed):* Spoken-language research divides a self-repair into three parts, following Shriberg (1994): a *reparandum* (the part being replaced), an optional *interregnum* ("uh, I mean") and a *repair*. The standard example is "I want a flight *to Boston* uh I mean *to Denver*," where the fluent meaning comes from deleting the reparandum and interregnum.\[10\] Work on incremental repair detection describes the right treatment as "downgrading the commitment of reparandum phases," meaning the abandoned wording should carry no weight.\[11\] Disfluency papers report that *corrections*, where the replaced and replacing words differ, "are much harder to detect" than simple repetitions. They also note that a long gap between the original and the correction makes detection harder still.\[12\]

*Inferred:* Reversals that stretch across a whole conversation ("let's do Tuesday… actually, after hearing that, let's hold off entirely") are the same phenomenon at a larger scale. The literature cited here is about local, sentence-level repairs, so applying it to reversals across a meeting is an inference. It is still the right default, because the later statement reflects more information.

*Before:* `I'll send it Monday — no wait, Monday's the offsite — let's say Wednesday. Actually you know what, Sam's closer to it, Sam can you take it?`
*After:* **Send the draft to the vendor.** Owner: Sam (proposed by Speaker 1; *Sam's acceptance not heard, needs confirmation*). Due: Wednesday (stated). Note: owner changed mid-utterance from Speaker 1 to Sam.

### 4. Define an action item as task + owner + timeframe + agreement, phrased as a concrete next action with a done-criterion
**Confidence: high (~85%).**

*Statement:* An item is complete when it has a verb-first task, one owner, a deadline or trigger, evidence that the owner agreed, and a visible result that shows it is done.

*Rationale and evidence (observed):* Purver et al.'s action-item annotation scheme for the ICSI corpus (SIGdial 2007) breaks each action item into four dialogue-act classes: *task description*, *timeframe*, *owner* and *agreement*. The authors note that "no single utterance contains a complete description of the task," because the parts are spread across several turns.\[13\] In their earlier annotation work, owner and timeframe utterances were annotated more reliably (κ≈.77 and .86) than descriptions and agreements (κ≈.73).\[14\] David Allen's GTD defines the next action as "the next physical, visible activity that would be required to move the situation toward closure."\[15\] In GTD, "Fix the car" is a project. "Call the garage re: service" is a next action.\[16\]

*Inferred:* The done-criterion is not in Purver's scheme. It comes from GTD's "physical and visible" test and from SMART-style specificity.\[17\] In practice it prevents items like "look into pricing" that can never be clearly closed.

*Before:* `we need to figure out the pricing thing`
*After:* **Draft three pricing tiers with cost-to-serve estimates and share them in #pricing.** Owner: *unassigned*. Due: *not stated*. Done when: the doc is posted in #pricing. Type: *inferred action from an expressed need (no one committed)*. Route to "needs owner."

### 5. Separate actions from decisions, open questions, ideas and reference information
**Confidence: medium-high (~75%).**

*Statement:* Sort every extracted item into one of five bins: Action, Decision, Open question, Parked idea (someday/maybe), and Reference/context. Only Actions go to a task list.

*Rationale and evidence (observed):* Robert's Rules of Order says minutes "are a record of what was done at a meeting," and adds that summarizing the discussion in them is improper.\[18\] That establishes decisions and dispositions as a category of record separate from talk. GTD's "clarify" step does similar sorting: each captured item becomes a next action, a project, reference, someday/maybe, or trash.\[19\] Meeting-summarization research treats decisions and action items as distinct summary items with their own datasets.\[20\] In the Microsoft recap study, users wanted a concise outcomes view of "key points and action items" for coordination, and also a separate hierarchical view to understand *how* decisions were reached.\[4\]

*Inferred:* Merging these categories inflates the task list and buries real commitments. It is a likely contributor to the over-extraction failure described below.

*Before:* `So we're going with Postgres. Someone should look at whether Aurora's cheaper at some point. Also does anyone know if the contract renews in March?`
*After:* **Decision:** Use Postgres (stated). **Parked idea:** Compare Aurora costs (no owner, no timeframe; "at some point"). **Open question:** Does the contract renew in March? (unanswered).

### 6. Grade commitments as firm, tentative or unowned, and treat "someone should" and "we need to" as unassigned
**Confidence: medium-high (~75%).**

*Statement:* Classify each commitment by strength and by who holds it. Firm self-commitments ("I'll send it Friday") go straight to the list. Tentative ones ("I can probably look into it") are flagged. Group or impersonal ones ("we need to…", "someone should…") go to an "unowned" queue that needs a named owner.

*Rationale and evidence (observed):* Even trained humans disagree about what counts as an action item. Purver and colleagues report κ=0.36 for the original ICSI action-item annotations, and the AliMeeting-Action paper describes action-item annotation as highly subjective.\[21\] In email, Lampert, Dale and Paris showed that surface form misleads: "Let me see what I can do" looks like a request but actually "conveys a commitment to future action by the author."\[22\] Cohen, Carvalho and Mitchell's email speech-act work found that function-word bigrams such as "I will" versus "will you" are key signals for telling commitments from requests.\[23\] Microsoft's EPA dataset for assigning email tasks to recipients (W-NUT 2018) found only a 71.07% perfect agreement rate across 15,649 email–task–recipient tuples (Krippendorff's α = 0.6123) and called the task "surprisingly subjective and noisy." Microsoft later turned commitment detection into a product: Cortana generated reminders from commitments users made in sent email.\[24\]\[25\]

*Inferred:* Because the ground truth is fuzzy, a graded label is more honest than a yes/no extraction. Giving a reviewer three bins makes their decision faster.

*Before:* `Maybe I could take a stab at the onboarding doc if nobody else wants it?`
*After:* **Draft the onboarding doc.** Owner: Jordan (*tentative self-offer, confirm*). Due: *not stated*.

### 7. Confirm with the humans involved: read back, then commit
**Confidence: high that confirmation reduces error (~80%); medium that clinical effect sizes carry over to meetings (~50%).**

*Statement:* Before items enter anyone's task system, send the owners a short read-back: "Here's what I heard you commit to. Correct?" Treat anything unconfirmed as a draft.

*Rationale and evidence (observed):* The I-PASS handoff bundle ends with "Synthesis by receiver": the receiver summarizes what they heard, asks questions and restates the action items.\[26\]\[27\] In a multi-site study of nine pediatric hospitals (Starmer et al.), I-PASS was associated with a 23% reduction in medical errors and a 30% reduction in preventable adverse events.\[28\] The US Army's After-Action Review guide (TC 25-20) structures the debrief around what was supposed to happen, what happened, and why, and ends with "Record key points" and follow-up tasks.\[29\] Microsoft's recap study found that users wanted to add, edit and assign tasks in the AI recap. It also found that additions and edits were consistent signals of relevance, while deletions happened for many different reasons.\[4\] Microsoft labels Teams' AI notes "Generated by AI. Make sure to check for accuracy."\[30\]

*Inferred:* The 23% and 30% figures come from structured verbal handoffs among clinicians, where the stakes are high and training is formal. Effects in meetings could be smaller. The mechanism, catching misunderstanding at the moment responsibility transfers, carries over directly.

*Before:* The AI list says "Alex: finalize budget by EOD."
*After:* The follow-up message reads: "Alex — at 00:22 you said you'd 'try to get the budget close by end of day.' I've logged: *Finalize Q3 budget draft, due today 5pm.* Confirm or adjust?"

### 8. Give each action exactly one accountable owner
**Confidence: medium-high (~75%).**

*Statement:* Many people can contribute, but each item gets one named person who answers for it. "The team" and "we" are not owners.

*Rationale and evidence (observed):* Fortune's 2011 account of Apple's internal practice quotes a former employee: "Any effective meeting at Apple will have an action list… Next to each action item will be the DRI" (directly responsible individual).\[31\] PMI's guidance on RACI states, "every task has exactly one Accountable person… Having two names in the Accountable column sets up your next argument; having none sets up your next dropped ball."\[32\] Purver et al. define the owner as the person who commits to seeing the task done, who may not be the one who does the work.\[33\]

*Inferred:* Unowned items are the most common way a meeting's intent gets lost between the meeting and execution. Routing them to a visible "needs owner" queue is the practical fix.

*Before:* `we'll circle back with finance on that`
*After:* **Schedule a sync with Finance on the variance.** Owner: *none stated. Suggested: meeting organizer (inferred). Needs confirmation.*

### 9. Keep the output short and ranked, and attach the "why" to each item
**Confidence: medium (~70%).**

*Statement:* Lead with the few items that matter, grouped by owner. Add one line of rationale to each. Put the full topic-by-topic record underneath for anyone who needs depth.

*Rationale and evidence (observed):* In the Microsoft recap study, participants preferred a concise highlights view for quick takeaways and coordination, and a hierarchical topic view for understanding discussions. The authors conclude both are needed, and the study cites prior work showing that including too much "can overwhelm participants." Whittaker et al. found that people who skimmed transcripts missed the high-level picture and were overconfident in their recall.\[4\] A Granola blog post warns that an AI tool "might suggest fifteen proposed action items when the meeting only produced four genuine commitments, and miss two that were stated obliquely."\[34\] Treat that as an illustrative vendor claim rather than a measurement.

*Inferred:* The rationale line matters most for people who were not in the meeting and for the owner a week later. Without it, an item like "update the forecast" loses the constraint that made it urgent.

*Before:* A 22-bullet "action items" list mixing chit-chat, decisions and tasks.
*After:* "**Maya (2):** 1. Send the signed SOW to Acme by Fri, *because procurement closes the PO Monday (00:31)*. 2. … **Unowned (1):** …"

### 10. Work in passes and chunk by topic: clean → segment → extract with quotes → structure → verify
**Confidence: medium (~65%).** *The opposing claim, that "a single pass over the full transcript with a modern long-context model is enough," gets low-medium (~35%).*

*Statement:* Split the work into stages, and split long transcripts into topic segments. Extract quotes before you write action items.

*Rationale and evidence (observed):* Liu et al.'s "Lost in the Middle" (TACL 2023) found that model performance "significantly degrades when models must access relevant information in the middle of long contexts" and drops as context grows.\[35\] Golia and Kalita (NLPIR 2023) used topic segmentation plus per-segment action-item extraction and recursive summarization, and reported about a 4.98% BERTScore gain over the prior state of the art.\[36\] However, their action-item-driven summaries scored *lower* on ROUGE, which shows how unreliable the metrics are.\[37\] The Microsoft recap system divided the task across separate models for key points, action items and segment summaries.\[38\] Its authors cite segmentation into topic-focused areas as a way to reduce dialogue complexity.\[4\] Kirstein et al.'s FRAME pipeline (2025) extracts and scores facts before writing and reports lower hallucination and omission than single-LLM baselines.\[39\]\[40\]

*Contested:* The Counting-Stars benchmark (2024) could not "strongly corroborate" lost-in-the-middle for newer models such as Claude 3 Opus. This suggests the effect depends on the model and the task.\[41\] Single-pass extraction is therefore plausible with frontier models on hour-long meetings. Multi-pass remains the safer default because it also gives you checkpoints you can audit.

*Before:* One prompt: "Summarize this 90-minute transcript and list action items."
*After:* Pass 1: list topics with timestamps. Pass 2: for each topic, quote every commitment, decision and question verbatim. Pass 3: turn the quotes into structured items. Pass 4: check every item against its quote, then rescan the transcript for anything missed.

### 11. Feed in context: participants, glossary, agenda, prior decisions and your own rough notes
**Confidence: medium (~65%).**

*Statement:* Give the extractor a roster (names and roles), a glossary of product names, acronyms and customer names, the agenda, and any rough notes taken live. Ask it to normalize names against the roster and flag anything it can't match.

*Rationale and evidence (observed):* Speech recognition fails most on accents, background noise and technical terms, and speaker attribution breaks when several people share a microphone.\[42\] The Microsoft recap study's design implications include adding organizational artifacts and personal context to recaps.\[4\] Kirstein et al. tie wrong-reference errors to spoken-language and turn-taking challenges.\[5\] Granola's published approach uses the user's live jotted notes as anchors to "pull exact quotes and context from the full transcript."\[43\] It also shows the user's own text in black and AI additions in gray, which is a visible stated/inferred distinction.\[34\] This is a vendor description, not an independent evaluation.

*Inferred:* A roster turns "Shawn" and "Sean" from a guess into a lookup. A glossary catches homophones such as "Aurora" mis-transcribed as "a roar a."

*Before:* `[Speaker 3] I'll get the cube are numbers to Bree on`
*After:* **Send the Q4 (cube-R?) numbers to Brianne.** Owner: Speaker 3 (*diarization unverified*). *ASR uncertainty: "cube are" may be "Q4" or "QR"; "Bree on" matched to roster "Brianne." Confirm.*

### 12. Route each item to where the work actually happens
**Confidence: medium (~60%), mostly inferred from practice.**

*Statement:* Actions go to the owner's task manager, dated commitments go to the calendar, and items involving other people go into a follow-up message. Decisions go to a durable log.

*Rationale and evidence:* *Observed:* Microsoft's research-to-product path for Cortana turned detected commitments into reminders. Microsoft Research's Task Completion Detection work (SIGIR 2019), trained on millions of logged Cortana commitment tasks from consenting users, reached prediction accuracy exceeding 80 percent. Meeting tools such as Fireflies and Granola advertise pushing action items to Asana, Jira, Slack or CRMs.\[44\]\[45\] *Inferred:* A task captured outside the owner's working system is unlikely to get done. No controlled study found here measures completion rates by destination.

## Details: How Spoken Input Differs, and Why It Matters

Spoken language differs from writing in ways that each require a specific defense. Disfluencies (fillers, repetitions, restarts) are the easy case: removing them is mechanical, and tools like AudioPen offer adjustable "rewrite levels" from light cleanup to full restructuring.\[46\] Self-corrections are the hard case, because the content changes. If you strip fillers but keep the reparandum, the abandoned plan stays in the record (Principle 3). Implicit references ("send them that thing") need context to resolve and are where "wrong reference" errors appear. Speech also delivers action items in pieces. Purver et al. found that the task, owner, timeframe and agreement typically arrive in different turns, sometimes several lines apart.\[47\] So an extractor reading one utterance at a time will produce incomplete items. Finally, ASR adds its own errors: Whisper's hallucinations cluster around pauses and non-speech audio, names and numbers are fragile, and diarization mistakes turn directly into wrong owners.\[1\]

## Recommendations: Reusable Workflow and Template

### Workflow checklist

1. **Prepare context.** Gather the participant roster with roles, a glossary of names, products and acronyms, the agenda, prior open items, and any live notes.
2. **Clean lightly, without paraphrasing.** Remove fillers and pure repetitions. Mark self-repairs so the final version stands and the abandoned version is struck through, not silently deleted. Flag low-confidence ASR spans such as numbers, names and long pauses.
3. **Segment by topic** with timestamps. For long recordings, process each segment separately.
4. **Extract quotes first.** For each segment, pull verbatim every utterance that proposes, assigns, accepts, schedules, decides or asks.
5. **Assemble items.** Combine the quotes into Action (task / owner / timeframe / agreement / done-when), Decision, Open question, Parked idea and Reference. Grade each commitment as firm, tentative or unowned, and label each field as stated or inferred.
6. **Resolve reversals.** Where a later quote overrides an earlier one, keep the later one and note the change.
7. **Verify.** For every item, check that the quote supports it (hallucination check). Then rescan the transcript for commitments not in the list (omission check). Do these as separate passes.
8. **Rank and trim.** Group by owner, order by deadline and dependency, add one line of "why" to each, and cut anything with no consequence.
9. **Confirm.** Send owners a read-back. Unconfirmed items stay in draft.
10. **Route.** Send tasks to the task manager, dates to the calendar, cross-person asks to a follow-up message, and decisions to the decision log.

### Output template

```
MEETING / MEMO: <title> — <date> — Source: <recording link>

ACTIONS (confirmed or firm)
- [Owner] <Verb-first task> — Due: <date/trigger> — Done when: <visible result>
  Why: <one line> | Depends on: <item #> | Source: <timestamp> "<quote>" | Basis: stated / inferred

DECISIONS
- <Decision> — Made by: <person/group> — Source: <timestamp> "<quote>" — Supersedes: <earlier position, if reversed>

OPEN QUESTIONS
- <Question> — Raised by: <person> — Who can answer: <if stated>

NEEDS CONFIRMATION
- <Item> — Missing: owner / date / agreement / ASR-uncertain term — Source: <timestamp>

PARKED IDEAS (someday/maybe)
- <Idea> — Source: <timestamp>

REFERENCE / CONTEXT
- <Fact, number or constraint worth keeping> — Source: <timestamp>
```

### Prompt skeleton for an LLM

"You are extracting commitments from a transcript. Use ONLY the transcript. Participants: <roster>. Glossary: <terms>. Step 1: List topics with timestamps. Step 2: For each topic, quote verbatim every utterance that proposes, assigns, accepts, schedules or decides something; if none, write 'none'. Step 3: Build items from the quotes using the template. If a speaker corrects or reverses themselves, use their final position and note the change. Never invent an owner, date or recipient; write 'not stated' and add the item to NEEDS CONFIRMATION. Label each field stated or inferred. Treat 'we/someone should' as unowned. Step 4: Re-read the transcript and list any commitment not already captured. Step 5: Check each item against its quote and remove anything unsupported."

## Failure Modes and Which Principle Guards Against Each

| Failure mode | What the evidence shows | Primary guard |
|---|---|---|
| Hallucinated task, owner or date | Whisper invented content in ~1% of transcripts (Koenecke et al.); LLM meeting summaries hallucinate (TofuEval) | P1 traceability and stated/inferred labels; P10 quote-first |
| Missed commitments (omission) | Omissions are the most frequent error in AI-scribe audits (18% of notes vs 11.5% hallucinations); LLM judges near chance at spotting them | P2 separate recall pass; P7 human read-back |
| Wrong attribution | "Wrong references" is a named error class (Kirstein et al.); diarization breaks with shared mics | P11 roster and diarization flags; P7 confirmation |
| Acting on an abandoned plan | Corrections are the hardest disfluency type to detect | P3 final intent wins |
| Over-extraction of trivia | Vendor-reported "fifteen proposed vs four genuine" (illustrative) | P5 typed bins; P6 commitment grading; P9 trimming |
| Unowned "we should" items vanish | Owner assignment is subjective (71.07% perfect agreement, EPA dataset) | P6, P8 single owner, "needs owner" queue |
| Lost rationale | Users needed the hierarchical view to understand *how* decisions were made | P9 attached "why," two-layer output |
| Middle-of-meeting content dropped | Lost-in-the-middle effect (contested for newest models) | P10 chunking by topic |

## Solo Voice Memos versus Multi-Person Meetings

In a **solo memo or brain dump**, ownership is almost always the speaker, so the hard problems move elsewhere. Self-reversal is much more common, because people think out loud and revise. Principle 3 matters most here. Ideas, worries and real commitments are mixed together, so Principle 5's sorting does most of the work. Timeframes are usually missing, so expect a larger "needs a date" bin and a bigger someday/maybe list. Confirmation is a quick self-review. Light-touch rewriting is safer than full restructuring when the goal is tasks, because heavy rewriting can blur what you actually committed to. AudioPen's adjustable rewrite levels and Superwhisper's custom "modes" are designed around this choice.\[48\]\[49\]

In **multi-person meetings**, attribution and agreement become central. A request is not a commitment until the owner accepts it (Purver's "agreement" class).\[14\] Diarization errors turn into wrong owners. Group phrasing creates unowned work. Confirmation has to reach other people. **Interviews and 1:1s** sit between the two. For research interviews, qualitative-methods practice from Braun and Clarke's thematic analysis (2006) applies. Collect verbatim "data extracts" for each code, and "keep a little of the surrounding data," because "a common criticism of coding is that the context is lost."\[50\] For coaching and 1:1s, separate the coachee's own commitments from the coach's suggestions, since a suggestion is not an agreement.

## Caveats

- **Much of the evidence is borrowed.** The strongest quantitative error data comes from clinical AI scribes and email commitment detection, not workplace meetings. The direction of the findings (omissions are common, attribution is fragile, confirmation helps) is consistent across fields, but the effect sizes may not carry over.
- **Vendor accuracy claims conflict and should not be trusted.** Third-party comparisons of Otter and Fireflies report action-item capture rates ranging from 61% to 95% for the same products.\[51\]\[52\] None of them uses a disclosed or reproducible method, and several are published by competitors. No figure in this report relies on them.
- **"AI vs. human notes" is contested.** A Research Square preprint (not peer-reviewed) comparing 49 encounters found major documentation errors in 38.8% of handwritten notes versus 2.0% of AI-generated notes, with 131 omissions in handwritten notes against 15 in AI notes. The JMIR pilot found 94.7% of AI notes free of significant errors.\[53\] A simulated study by Biro et al. (JMIR 2025), however, found 127 errors in 31 of 44 (70%) AI draft notes across two commercial products. Rating: the claim "AI extraction is already more reliable than careful human note-taking" gets low-medium confidence (~35%). The claim "AI drafts plus human review beat either alone" gets medium (~60%), though that is largely inferred.
- **Benchmarks are old and small.** AMI has 101 annotated meetings with 381 action items, and ICSI has action-item annotations for 18 meetings.\[54\] Low human agreement (κ≈0.36) means that even "ground truth" is soft, so treat any single accuracy number cautiously.
- **Some framework citations are secondary.** The Apple DRI description comes from journalism (Fortune), not Apple documentation. The TC 25-20 text was checked on a military-hosted mirror.

## Sources

1. [Careless Whisper: Speech-to-Text Hallucination Harms](https://www.researchgate.net/publication/381199740_Careless_Whisper_Speech-to-Text_Hallucination_Harms)
2. [Careless Whisper: Speech-to-Text Hallucination Harms](https://dl.acm.org/doi/fullHtml/10.1145/3630106.3658996)
3. [Careless Whisper: Speech-to-text Hallucination Harms](https://montrealethics.ai/careless-whisper-speech-to-text-hallucination-harms/)
4. [Summaries, Highlights, and Action items: Design, implementation and evaluation of an LLM-powered meeting recap system](https://arxiv.org/html/2307.15793v2)
5. [What’s under the hood: Investigating Automatic Metrics on Meeting Summarization](https://arxiv.org/pdf/2404.11124)
6. [Reduce hallucinations - Claude Platform Docs](https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/reduce-hallucinations)
7. [Quality of Clinical Notes Created by Ambient Listening Generative AI: Pragmatic Prospective Pilot Study - PubMed](https://pubmed.ncbi.nlm.nih.gov/41996389/)
8. [LLM Judges Verify Presence, Not Absence: Omission Blindness in AI Clinical Notes and What Recovers It](https://arxiv.org/pdf/2608.31016)
9. [(PDF) What’s under the hood: Investigating Automatic Metrics on Meeting Summarization](https://www.researchgate.net/publication/386193965_What's_under_the_hood_Investigating_Automatic_Metrics_on_Meeting_Summarization)
10. [End-to-End Speech Recognition and Disfluency Removal](https://arxiv.org/html/2009.10298)
11. [Strongly Incremental Repair Detection](https://arxiv.org/pdf/1408.6788)
12. [Disfluency Detection using Auto-Correlational Neural Networks](https://arxiv.org/html/1808.09092)
13. [Proceedings of the 8th SIGdial Workshop on Discourse and Dialogue](https://aclanthology.org/2007.sigdial-1.pdf)
14. [(PDF) Detecting Action Items in Multi-party Meetings: Annotation and Initial Experiments](https://www.researchgate.net/publication/221040314_Detecting_Action_Items_in_Multi-party_Meetings_Annotation_and_Initial_Experiments)
15. [Getting Things Done by David Allen](https://rufuspollock.com/post/getting-things-done/)
16. [What’s the next action? — The one question that will improve productivity](https://medium.com/@bcfinbraten/whats-the-next-action-the-one-question-that-will-improve-productivity-6ad91d9ebbc0)
17. [What is the Next Action?](https://facilethings.com/blog/en/what-is-the-next-action)
18. [FAQs - Official Robert's Rules of Order Website](https://robertsrules.com/frequently-asked-questions/)
19. [Getting Things Done](https://en.wikipedia.org/wiki/Getting_Things_Done)
20. [Are We Summarizing the Right Way? A Survey of Dialogue ...](https://aclanthology.org/2021.newsum-1.12.pdf)
21. [Meeting Action Item Detection with Regularized Context Modeling](https://sigport.org/sites/default/files/docs/ICASSP2023-Paper4115-ActionItemDetection.v4.pdf)
22. [The Nature of Requests and Commitments in Email Messages](https://cdn.aaai.org/Workshops/2008/WS-08-04/WS08-04-008.pdf)
23. [Learning to Classify Email into "Speech Acts" — Lacuna](https://lacuna.tiptreesystems.com/work/learning-to-classify-email-into-speech-acts/wrk_a23a05ca2d90a8ceef96c0613b0e8d8f)
24. [Microsoft's Cortana Will Make You Keep Your Emailed Promises](https://www.tomshardware.com/news/microsoft-cortana-remind-email-tasks,33628.html)
25. [Eric Horvitz on X: "Promises, promises! Cortana now recognizes commitments in sent email. Fun @MSFTResearch & Cortana collaboration https://t.co/4GTRivfOvC #AI" / X](https://x.com/erichorvitz/status/841941370512257024)
26. [I-PASS handoff: what it stands for, an example, and a free Snippet template](https://textexpander.com/blog/i-pass-handoff)
27. [I-PASS Handoff: Five Elements, Example, Evidence — CASRAI](https://casrai.org/guides/ipass-handoff)
28. [CME: Patient handoffs: How to increase patient safety during care transitions](https://www.tmlt.org/resource/patient-handoffs-how-to-increase-patient-safety-during-care-transitions)
29. <http://www.au.af.mil/au/awc/awcgate/army/tc_25-20/chap1.htm>
30. [Issue with Delayed or Invisible AI Notes in Microsoft Teams Recap - Microsoft Q&A](https://learn.microsoft.com/en-us/answers/questions/4444332/issue-with-delayed-or-invisible-ai-notes-in-micros)
31. [How Apple works: Inside the world's biggest startup](https://fortune.com/article/how-apple-works-inside-the-worlds-biggest-startup/)
32. [Stakeholder Management and RACI for AI Teams](https://www.pmi.org/blog/stakeholder-management-raci)
33. [Defining an action item by classifying multiple utterances with dialog...](https://www.researchgate.net/figure/Defining-an-action-item-by-classifying-multiple-utterances-with-dialog-subclasses_fig1_221250966)
34. [Automated meeting summaries: How AI generates them and when your judgment matters](https://www.granola.ai/blog/automated-meeting-summaries)
35. [\[2307.03172v2\] Lost in the Middle: How Language Models Use Long Contexts](https://arxiv.org/abs/2307.03172v2)
36. [Action-Item-Driven Summarization of Long Meeting Transcripts](https://arxiv.org/html/2312.17581v2)
37. [Action-Item-Driven Summarization of Long Meeting Transcripts](https://dl.acm.org/doi/fullHtml/10.1145/3639233.3639253)
38. [Summaries, Highlights, and Action Items: Design, Implementation and Evaluation of an LLM-powered Meeting Recap System](https://backend.production.deepblue-documents.lib.umich.edu/server/api/core/bitstreams/e18d8e4a-cf90-40bf-87e6-863bc5e75a64/content)
39. [Frederic Kirstein - ACL Anthology](https://aclanthology.org/people/frederic-kirstein/)
40. [Re-FRAME the Meeting Summarization SCOPE:](https://arxiv.org/pdf/2509.15901)
41. [Counting-Stars: A Multi-evidence, Position-aware, and Scalable Benchmark for Evaluating Long-Context Large Language Models](https://arxiv.org/pdf/2403.11802)
42. [Otter vs Fireflies: How the AI notetakers compare in 2026](https://wisprflow.ai/notetaker/otter-vs-fireflies-how-the-ai-notetakers-compare)
43. [How to record minutes and also contribute to the meeting (the curator's playbook)](https://www.granola.ai/blog/how-to-record-minutes-and-also-contribute-to-the-meeting-the-curators-playbook)
44. [Otter.ai vs Fireflies.ai 2026](https://altto.ai/compare/otter-vs-fireflies/)
45. [How to Automate Meeting Action Items with AI (2026)](https://www.asianefficiency.com/task-management/automate-meeting-action-items/)
46. [AudioPen: The Voice to Text App That Writes for You](https://www.audiopen.ai/voice-to-text-app)
47. [Action items: owner, task and deadline, done right](https://anveai.com/glossary/action-items)
48. [Wispr Flow vs SuperWhisper vs AudioPen: Which to Use?](https://www.audiopen.ai/wispr-flow-vs-superwhisper-vs-audiopen)
49. [The Superwhisper Feature I Slept On - Nelson Lee](https://nelsonxlee.substack.com/p/the-superwhisper-feature-i-slept)
50. [Using thematic analysis in psychology Virginia Braun1 and Victoria Clarke2](https://www2.uwe.ac.uk/services/Marketing/students/Newstudents/HAS/Using%20thematic%20analysis%20in%20psychology.pdf)
51. [Otter AI vs Fireflies vs Notta: 60-Day Test - Mursa](https://www.mursa.me/blog/otter-vs-fireflies-vs-notta)
52. [Otter vs Fireflies vs Grain: AI Meeting Assistants Tested Head-to-Head](https://downloadchaos.com/blog/ai-meeting-assistants-comparison-2024)
53. [JMIR Preprints #86474: Quality of clinical notes created by ambient-listening generative AI: A pragmatic, prospective pilot assessment](https://preprints.jmir.org/preprint/86474)
54. [(PDF) Detecting and Summarizing Action Items in Multi-Party Dialogue](https://www.researchgate.net/publication/392500580_Detecting_and_Summarizing_Action_Items_in_Multi-Party_Dialogue)
