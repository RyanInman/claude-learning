---
name: mapping-tasks
description: Turns any document (roadmap, meeting transcript, project plan, spec, brain dump, or notes) into an interactive task flowchart, a single offline HTML app. Extracts tasks and owners with the OODA loop, groups them into project phases, links prerequisites, and turns each open question that blocks work into a prerequisite node. The app is a read-only viewer laid out by phase, with a legend of phases, tasks, and owners. Hovering a task highlights everything before it and the tasks directly after it; clicking opens a detail view linking to previous tasks. Use whenever the user says "task map", "task flowchart", "task dependency graph", "break this down into tasks", "who needs to do what", "what's blocking what", "what can we start now", "turn this transcript/roadmap into a plan", or hands over a document and wants its work visualized, even without the word "flowchart". Do NOT use to publish tickets to an issue tracker (use to-issues), for code architecture diagrams, or for a dated schedule or Gantt chart.
---

# Mapping tasks

Read a document, extract its tasks and open questions into `tasks.json`, group them into phases, then run `scripts/build_map.py` to validate the graph and build the flowchart app. Claude does the extraction, because it takes judgment. The script does validation and rendering, so every map looks and behaves the same.

## Workflow

### Step 0: Before starting

Confirm three facts, because each one changes the whole graph:

1. **The source document.** A file path or pasted text. Read the whole document before extracting anything.
2. **Fresh map or update.** Look for an existing `<map-id>/tasks.json` in the working directory that came from the same source. If one exists, update it instead of starting over.
3. **Scope.** If the document covers several unrelated projects, ask which one to map. One map per goal stays readable.

Extract answers from the conversation first. Ask the user only for what is missing. If all three are known, proceed without asking.

### Step 1: Extract with OODA

Read `references/extraction-guide.md` first. It defines every field in `tasks.json` and the rules for OODA steps, phases, questions, owners, and links.

Find each goal or workstream in the document. Walk each one through the OODA loop in order, and write down only what the document supports:

| OODA step | Ask of the document | Typical item |
|---|---|---|
| `observe` | What fact is missing or must be gathered? | "Pull 12 months of pick data", "Do pilot accounts need SSO?" |
| `orient` | What must someone analyze or interpret? | "Rank SKUs by velocity", "Model the double-rent cost" |
| `decide` | What choice must someone make? | "Parallel run or hard cutover?", "Run the go/no-go meeting" |
| `act` | What must someone carry out? | "Install racking", "Publish the pricing page" |

Record the step in each item's `ooda` field. Within one workstream, earlier steps are usually prerequisites of later ones: an action waits on its decision, and a decision waits on its facts. Do not invent an item for a step the document gives no basis for. Most documents skew toward `act`, and that is correct.

Then make three more passes:

- **Question pass.** Find every unknown that stops a task from starting: an explicit open question, an undecided choice, a missing owner the document itself flags, or a fact a task plainly depends on that the document says nobody has. Make each one an item with `kind: "question"`. Add its id to the `requires` of every task it gates.
- **Link pass.** For each item, ask "what must be finished before someone can start this?" Record only direct prerequisites. Signals include "once", "after", "depends on", "blocked on", "waiting on", "can't until", and "needs the".
- **Phase pass.** Group the items into 3 to 6 ordered project phases, and set each item's `phase`. Use the document's own milestones or stages when it has them. Otherwise name each phase after the outcome its items reach together, for example "Unknowns resolved", "Portal built", "Go live". The chart draws one band per phase, left to right, so a prerequisite must never sit in a later phase than the item that requires it.

### Step 2: Write tasks.json

Choose a kebab-case map id from the document's goal, for example `customer-portal-pilot`. Write `<cwd>/<map-id>/tasks.json` in the format from `references/extraction-guide.md`.

### Step 3: Build

Run exactly:

```
python3 ${CLAUDE_SKILL_DIR}/scripts/build_map.py <cwd>/<map-id>/tasks.json
```

The script writes `<cwd>/<map-id>/index.html` and prints a summary. On exit code 1 it lists every error (unknown id, cycle, a prerequisite in a later phase, bad field) and writes nothing. Fix `tasks.json` and rerun until it passes. Treat each `WARNING` as a prompt to recheck: a question that blocks nothing means the link pass missed a link or the question does not belong.

Do not edit `assets/template.html` or hand-write the HTML. The script fills the template so that every map behaves the same.

### Step 4: Check against the document

Reread the document once with `tasks.json` beside it:

- Every commitment, action item, and open question in the document appears as an item.
- Every owner is a name or role the document assigns. Everything else is `null`.
- Every item with `requires: []` can truly start today. An item that is startable only because a link is missing misleads the reader more than any other error, because the map marks it "Can start".

Fix and rebuild if anything fails.

### Step 5: Report

Open the map (`open <path>` on macOS). Then reply with this template, because the reader needs the same four facts every run:

```
Task map: <absolute path to index.html>

<N> tasks, <N> questions in <N> phases: <phase titles in order>.

<N> can start now:
- <title> (<owner or "unassigned">)

Open questions blocking work:
- <question> (<who can answer, or "no owner">) blocks <N> tasks

Judgment calls:
- <each inferred link, merged item, or ambiguity, one line each>
```

## Example

Input:

```
Marcus: the thing that's blocking me is auth. I still don't know if we're doing SSO for the pilot or just email plus password.
Priya: ok that's on me, I'll email the three pilot accounts this week and ask if they need SSO on day one.
Marcus: once I know the auth answer I can finish the login flow
```

Output:

```json
{
 "phases": [{"id": "resolve-unknowns", "title": "Unknowns resolved"}, {"id": "build-portal", "title": "Portal built"}],
 "tasks": [
  {"id": "q-sso", "title": "Do the pilot accounts need SSO on day one?", "kind": "question", "ooda": "observe", "phase": "resolve-unknowns", "owner": "Priya",
   "description": "Email all three pilot accounts and ask whether they need SSO at launch.",
   "doneWhen": "All three pilot accounts have replied.",
   "evidence": "I'll email the three pilot accounts this week and ask if they need SSO on day one.", "requires": []},
  {"id": "decide-auth", "title": "Decide the pilot auth method: SSO or email login", "kind": "task", "ooda": "decide", "phase": "resolve-unknowns", "owner": "Marcus",
   "description": "Pick one auth method from the pilot accounts' replies.",
   "doneWhen": "The auth method is written down and the team knows it.",
   "evidence": "I still don't know if we're doing SSO for the pilot or just email plus password.", "requires": ["q-sso"]},
  {"id": "build-login", "title": "Finish the login flow", "kind": "task", "ooda": "act", "phase": "build-portal", "owner": "Marcus",
   "description": "Build the login flow for the chosen auth method.",
   "doneWhen": "A pilot user can log in on a dev build.",
   "evidence": "once I know the auth answer I can finish the login flow", "requires": ["decide-auth"]}
 ]
}
```

## Gotchas

- **Link direct prerequisites only.** If C requires B and B requires A, do not also list A under C. The app already highlights the whole chain, and the extra line clutters the chart.
- **A document milestone can contradict a dependency.** A roadmap may list a prerequisite under a later milestone than the work that needs it. The build rejects that. Move the prerequisite to the earlier phase and name the move under "Judgment calls".
- **Never guess an owner.** A plausible wrong name sends the task to the wrong person. Use `null`, and add a question item when the document itself says the owner is missing.
- **Do not flood the map with questions.** Add a question only when a competent owner could not start the task without the answer. "What colour should the button be?" is part of doing the task, not a prerequisite.
- **A meeting line is not always a task.** Skip status updates and finished work ("the invoices endpoint is done"). Map only work that remains.
- **Merge restatements.** Transcripts raise the same task several times. Create one item and quote the clearest line as evidence.
