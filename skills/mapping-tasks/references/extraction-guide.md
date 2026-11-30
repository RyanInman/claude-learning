# Extraction guide

Defines the `tasks.json` format and the rules for filling it. Read this before extracting items from a document.

## Contents

- [File format](#file-format)
- [Item fields](#item-fields)
- [Choosing the OODA step](#choosing-the-ooda-step)
- [Phases](#phases)
- [Questions](#questions)
- [Granularity](#granularity)
- [Links](#links)

## File format

```json
{
  "id": "customer-portal-pilot",
  "title": "Customer portal pilot launch",
  "source": "portal-kickoff-transcript.txt",
  "phases": [
    { "id": "resolve-unknowns", "title": "Unknowns resolved" },
    { "id": "build-portal", "title": "Portal built" }
  ],
  "tasks": [ { "...": "one object per item, fields below" } ]
}
```

- `id`: kebab-case slug. It names the output folder.
- `title`: the goal the map serves, in the document's own words where possible.
- `source`: the file name, or a short label such as "pasted meeting notes, 3 Feb".
- `phases`: the project phases in order, each with a kebab-case `id` and a short `title`. See [Phases](#phases).
- `tasks`: every item, tasks and questions together. Order them roughly as the document does.

## Item fields

| Field | Type | Rule |
|---|---|---|
| `id` | kebab-case string | Unique. Name it after the work (`build-login`). Prefix questions with `q-`. |
| `title` | string | Under about 60 characters, because the card shows two lines. Tasks start with a verb. Questions end with "?". |
| `kind` | `"task"` or `"question"` | See [Questions](#questions). |
| `ooda` | `"observe"`, `"orient"`, `"decide"`, `"act"` | See [Choosing the OODA step](#choosing-the-ooda-step). |
| `phase` | a phase id | The project phase the item belongs to. See [Phases](#phases). |
| `owner` | string or `null` | The person or role the document assigns. `null` when it assigns nobody. |
| `description` | string | What the work is, plus any constraint or estimate the document gives. Two or three sentences. |
| `doneWhen` | string | One observable condition that shows the item is complete. |
| `evidence` | string | A verbatim quote from the document that supports the item. Copy it exactly, typos included, so the reader can find it in the source. Use `""` only for an item inferred from several places, and name that inference in the final report. |
| `requires` | array of ids | Direct prerequisites. `[]` means the item can start now. |

## Choosing the OODA step

Assign the step by what the item produces, not by where it sits in the document:

- `observe` produces a fact. Pulling data, asking a customer, checking a contract, measuring.
- `orient` produces an interpretation. Analysis, ranking, modelling, comparing options, a recommendation.
- `decide` produces a choice. Picking between options, approvals, sign-offs, go/no-go.
- `act` produces a change in the world. Building, sending, installing, publishing, hiring.

A question takes the step of its answer. "What is the floor load rating?" is `observe`, because the answer is a fact someone looks up. "Parallel run or hard cutover?" is `decide`, because someone must choose.

When one sentence holds several steps, split it. "Finance models the double-rent cost, then Elena makes the call" becomes an `orient` task for finance and a `decide` item for Elena, linked in that order.

## Phases

A phase is a stage of the project. The chart draws one labeled band per phase, left to right, and places every item inside its phase's band.

- Define 3 to 6 phases. A map of fewer than about 8 items may use 2.
- Use the document's own milestones, stages, or section headings when it has them, and keep their names. Otherwise group the items that work toward the same intermediate outcome, and name the phase after that outcome ("Unknowns resolved", "Portal built", "Go live").
- Order the phases as the work flows. The first phase holds the work and questions that everything else waits on.
- Assign every item to exactly one phase. Put a question in the phase of the earliest task it gates, or in an earlier phase.
- Keep each prerequisite in the same phase as the item that requires it, or in an earlier one. The build fails on a prerequisite in a later phase, because its arrow would run backward across the bands.

Phases and OODA steps are independent. A late phase can hold an `observe` item, such as a cycle count after a warehouse move.

## Questions

A question is an unknown that stops at least one task from starting. Create one when:

- The document asks it outright, or says a thing is undecided, unconfirmed, or unknown.
- A task waits on an answer from someone ("waiting on the landlord's answer").
- The document says nobody owns work that must happen.
- A task cannot start without a specific fact that the document shows nobody has.

Write the question as the reader would ask it aloud. Set `owner` to whoever the document says will answer it or chase the answer, not to whoever is blocked by it. Add the question's id to the `requires` of every task it gates. A question that blocks nothing fails the build warning check: either link it or drop it.

A "risk" that names a concrete unknown is a question ("we do not know if the floor can take the weight"). A risk that names no action or unknown is context, so leave it out.

## Granularity

One item is one piece of work that one owner can finish.

- Split an item when two owners share it, or when part of it can start before the rest.
- Merge items when the document restates one piece of work in different words.
- Keep the document's level of detail. Do not break "install racking" into steps the document never mentions.

## Links

`requires` holds direct prerequisites only. Add a link when:

- The document states the order ("once", "after", "depends on", "needs", "can't until").
- The output of one item is an input of another (screenshots need built screens).
- A question gates the task.

Do not add a link because two items share an owner, a milestone, or a section. Milestone order alone is not a dependency: an M2 item with no stated dependency on M1 work can start now.

Name every link the document does not state outright in the "Judgment calls" section of the final report, so the user can correct it.
