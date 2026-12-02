---
name: uxit
description: Applies the Laws of UX (the 30 laws on lawsofux.com - Fitts, Hick, Jakob, Miller, Gestalt, and the rest) while Claude designs or builds a UI. Takes a brainstormit doc (brainstorm.md) as input when one exists. Shows 2-3 in-context design options per law, animated for flows, in an HTML page the user picks from, with a live preview docked on the right that shows the picked options applied together, builds the picked options, then writes an HTML ledger that maps each decision to its law and its file and line. Use whenever the user asks to build, design, add, lay out, or restyle a screen, page, form, component, nav, modal, dashboard, or settings view and wants it usable - "uxit", "apply the laws of UX", "build this with good UX", "make this form easy to use", "design this the way a UX designer would", "which UX laws apply here" - even if they never name a law. Also use for a session board UX step (reply saved as ux.html). Do NOT use to grade or critique a UI that already exists (use grading-ui-ux), to build a page that must match a design image (use matching-designs), or for non-UI code.
---

# Uxit

Apply the Laws of UX while building a UI, then prove each law with a ledger. The loop is: select laws → write 2-3 options per law → write the live preview → show the options page → read the user's picks → build → cite each decision at `file:line` → render the ledger page.

On a session board UX step the loop stops after the options page: read the Saved-output mode section before Step 2.

Show options instead of asking questions, because a user judges a rendered preview faster and more reliably than a described one. Write the options before the code, because a law named after the build is a rationalization, and a decision made first changes what gets built.

## Workflow

### Step 0: Before starting

Settle these before selecting laws, because each one changes which laws apply:

1. What is the screen, and what is the user's primary task on it? State the task in one sentence ("pay for the cart"). Every decision ranks against this task.
2. What is the form factor: desktop web, mobile web, native mobile, or tablet? It sets target sizes and placement.
3. What fixed constraints exist: a design system, a component library, brand tokens? Decisions use the existing components, because a law does not justify a new button variant.
4. Where does the code go: which files and which framework? Read the neighboring UI files first and match their patterns.

Read the definition doc first when one exists: a `## Requirements` section in the prompt, a `brainstorm.md` the user names, or a brainstormit doc earlier in the conversation. It is the input, and the task description is only its summary:

- Take the primary task from its Goal.
- Take the screens and files from its Components section, and from the Research section when an older doc has one.
- Treat each line under Decisions as settled. Write no item that reopens one, because the user already picked.
- Write no item for an Out of scope entry.
- Write items for the UI choices its Definition items leave open, and for each `OPEN` line about the UI.

With no definition doc, work from the request alone.

Check whether the prompt says the final message is saved as a file such as `ux.html`. If it does, the run is in saved-output mode.

Extract the remaining answers from the conversation and the codebase. Do not ask the user for a missing answer. Infer it, then record the inference with its evidence in `context.assumptions`, because the options page lists the assumptions, and the user corrects a wrong one in the terminal before any code exists. When the form factor is the missing answer, render every preview at the assumed viewport width so the user sees the assumption.

### Step 1: Select laws

Read the selection table at the top of `references/laws.md`. Find every row that matches a feature this screen has. Read the entries for those laws only.

Select a law only when its "Applies when" line is true for this screen. Most screens match 5 to 10 laws. Leave out the rest without comment, because a ledger that lists all 30 hides the decisions that shaped the build.

### Step 2: Write options per law

Write one item for each selected law. An item names one design choice and gives 2 or 3 options. Each option needs:

- **Decision.** The element and the value. Weak: "Make the button easy to hit." Strong: "Pay button: 48 px tall, full width, pinned to the bottom of the viewport."
- **Why.** One sentence that ties the decision to the law and the primary task.
- **Preview.** A self-contained HTML snippet that shows the changed element inside the screen it lives on, with this option applied. Keep it under 300 px tall, because the page does not scroll a preview.

When a definition doc exists, end each item's `choice` with the `R` IDs it shapes, such as "Where the run button sits (R5)", because planit traces each pick back to its Definition item.

**Draw the design in context.** Draw the screen around the element in every preview: go up three or four container levels from the changed element, such as button → section header → section → detail panel, and draw each level with its nearest neighbors. An element shown alone hides what the option does to the layout around it: whether it crowds a neighbor, breaks an alignment, or competes with another control.

- Copy the surroundings from the real screen: the same labels, order, and proportions. For a new screen, copy them from the planned layout.
- Keep the surroundings identical across the options of one item, so the choice is the only difference the user sees.
- Draw the changed element at full contrast and the surroundings muted and simplified, so the eye lands on the change.
- When the surroundings do not fit in 300 px, scale the preview down with `transform: scale()` or crop the outermost level. Do not drop the inner levels.

**Animate a choice that happens over time.** A still frame cannot show a flow. Animate the preview when the options differ in what happens after the user acts: a transition, a state change, a multi-step flow, a loading state, a drag, or content that appears or moves. Keep a choice of size, color, wording, or placement static, because motion there distracts from the one difference.

- Use CSS `@keyframes` in a `<style>` block inside the snippet. The preview runs no scripts.
- Show the cause before the effect: draw a cursor dot that moves to the control and pulses on the click, then play the result. An effect with no visible trigger reads as the screen changing by itself.
- Play the proposed motion at its real duration inside the loop. A 200 ms slide plays for 200 ms, because the timing is part of what the user picks.
- Loop every 4 to 8 seconds, and hold the end state for at least 1.5 seconds before the restart, so the user can read the result.
- Caption each phase with a short step label that appears with it, such as "1 Click Archive" and "2 Card leaves the lane".
- Use the same trigger, the same loop length, and the same captions across the options of one item, so the flow is the only difference.
- Draw an animated preview on a fixed-width stage, such as 400 px, centered in the preview. A cursor path in pixels misses its target when the layout under it stretches with the option card.
- Prefix every keyframe name with the item number and option key, such as `i2b-slide`, because keyframe names collide when previews share a page.

Read `references/saved-page.md` for a worked animated preview.

Make the options differ in what the user sees: placement, grouping, count, or component. Two options that differ only in wording give the user nothing to choose. For a law that governs behavior (`postel`, `doherty`), animate the behavior: the raw input becoming the normalized one, or the button entering its pending state.

Mark exactly one option per item `recommended`. Recommend the option that serves the primary task with the least added complexity.

Put a conflict between two laws in one item. When `hick` wants fewer options and `tesler` says the complexity must live somewhere, write one option per side under the law that the recommended option follows, so the user decides the conflict one time.

Laws shape how Claude builds the requested features. They do not add features. When a law calls for something outside the request (`zeigarnik` wants saved drafts on a form the user asked to keep stateless), write no item for it. Record it in the ledger as `deviated` with the reason "outside the request", and name it in the final report.

**Write the live preview.** Write one `live_preview_html` snippet for the whole page: the primary task's screen, drawn one time, with every pick applied together. The options page docks it on the right side of the window, where it scrolls separately from the items. The page repaints it on each pick, because separate option previews cannot show whether two picks fit together.

- Draw the screen at the detail of an option preview, under 300 px tall, with no scripts.
- Read the picks from attributes. The page sets one attribute per item on the snippet's root: `data-i1="B"` when the user picks option B of item 1.
- Draw every variant of a changed element in the snippet and hide them all. Show one variant per pick with a rule such as `[data-i1="B"] .lv-pay-inline{display:block}`.
- Write a rule for every option of each item the screen shows, so no pick leaves the live preview unchanged.
- Leave out an item that changes another screen, or whose options differ only in motion, because the live preview shows one resting screen. The page lists the items the rules read.
- Prefix every class name with `lv-`, because in saved-output mode the snippet shares the page's CSS.

Read the Live preview section of `references/saved-page.md` for a worked snippet.

Write `options.json` to the session scratchpad directory:

```json
{
  "title": "Checkout page",
  "context": {
    "primary_task": "Pay for the cart",
    "form_factor": "mobile web, 390 px",
    "constraints": "Tailwind, existing Button component",
    "assumptions": ["Form factor: mobile web, because src/pages uses a 390 px max-width wrapper."]
  },
  "live_preview_html": "<style>.lv-pay-pinned,.lv-pay-inline{display:none}[data-i1='A'] .lv-pay-pinned{display:block}[data-i1='B'] .lv-pay-inline{display:block}</style><div style='font:14px system-ui;height:280px;position:relative'>...</div>",
  "items": [
    {"law": "fitts", "choice": "Where the Pay button sits",
     "options": [
       {"key": "A", "title": "Pinned to the viewport bottom", "recommended": true,
        "decision": "Pay button: 48 px tall, full width, pinned to the bottom of the viewport.",
        "why": "The thumb rests at the bottom edge of a phone, so the travel distance is near zero.",
        "preview_html": "<div style='font:14px system-ui;height:280px;position:relative'>...</div>"},
       {"key": "B", "title": "Last element of the form",
        "decision": "Pay button: 48 px tall, full width, 24 px below the order total.",
        "why": "The button follows the reading order, at the cost of a scroll on a long cart.",
        "preview_html": "..."}
     ]}
  ]
}
```

- `law` is an id from `references/laws.md` (`fitts`, `hick`, `common-region`).
- `key` is `A`, `B`, `C` in order.
- `live_preview_html` is required. Its rules read `data-i<item number>="<key>"`, with items numbered from 1 in file order.
- `constraints` and `assumptions` are optional.

### Saved-output mode: the session board UX step

Use this path in place of Steps 3 to 7 when the prompt says the final message is saved as a file such as `ux.html`. The phase is read-only: no script runs, no file is written, and nothing is built. The page is the whole deliverable.

1. Do Steps 0 to 2 as written. Hold the items in the reply's draft and write no `options.json`.
2. Read `references/saved-page.md` and write the page from its skeleton, because a fixed skeleton makes every card's UX page look and save the same way.
3. Put the live preview snippet in the skeleton's `#live` box.
4. Write each option's full decision sentence in its first `<p>`, because the board hands that sentence to planit as the UX decision, and a label such as "Option A" tells planit nothing to build. Write no page styles, no script, and no radio `name` or `value`, because the board adds them where the page carries the `<!--board:ux-skeleton-->` comment.
5. Reply with the HTML and nothing else. Start the reply with `<!doctype html>`. Add no code fence, no preamble, and no closing note, because the board saves the reply verbatim and renders it in an iframe.

### Step 3: Show the options page

Run exactly:

```
python3 ${CLAUDE_SKILL_DIR}/scripts/build_options.py <scratchpad>/options.json -o <scratchpad>/options.html
python3 ${CLAUDE_SKILL_DIR}/scripts/serve.py <scratchpad> options.html
```

`build_options.py` validates the file and prints one error per fault with the item and field. Fix the file and rerun until it prints `wrote`. `serve.py` starts a local server, opens the page in the default browser, and prints the URL.

In the terminal, list each item with its recommended option in one short block, and give the URL. Ask the user to pick on the page, click Save selections, and say "saved". Then stop, because the picks decide what Claude builds.

When the user has already said to use the recommended options, build the page as the record, skip the wait, and use `--selections` with every recommended key in Step 4.

### Step 4: Read the selections

Read `<scratchpad>/selections.txt`. It holds one line such as `1B, 2A, 3A`: the item number and the picked key. If the file is missing, ask the user to click Save selections. Then run exactly:

```
python3 ${CLAUDE_SKILL_DIR}/scripts/build_options.py <scratchpad>/options.json --selections "1B,2A,3A"
```

The script prints the picked decision per item. These decisions are the build list.

### Step 5: Build

Build the UI and apply every picked decision. When a decision does not survive the build (the component library fixes the button height), record it in the ledger as `deviated` with the reason.

### Step 6: Write the ledger

After the last code edit, write `ledger.json` to the session scratchpad directory, with one entry per picked decision and one per `deviated` law. Write it last, because an edit after this point shifts the line numbers it cites.

```json
{
  "title": "Checkout page",
  "context": {
    "primary_task": "Pay for the cart",
    "form_factor": "mobile web, 390 px",
    "constraints": "Tailwind, existing Button component"
  },
  "decisions": [
    {"law": "fitts", "status": "applied",
     "decision": "Pay button: 48 px tall, full width, pinned to the bottom of the viewport.",
     "file": "src/pages/Checkout.tsx", "line": 88},
    {"law": "zeigarnik", "status": "deviated",
     "decision": "Save the half-filled form as a draft and show a resume control.",
     "reason": "Outside the request: the user asked for a stateless form."}
  ]
}
```

- `law` is an id from `references/laws.md` (`fitts`, `hick`, `common-region`).
- An `applied` decision cites `file` (relative to the project root) and `line`: the one line that carries the value, such as the class list with `h-12` or the `autocomplete` attribute.
- A `deviated` decision gives `reason` and no citation.
- `constraints` is optional.

### Step 7: Render and report

Run exactly, from the project root:

```
python3 ${CLAUDE_SKILL_DIR}/scripts/build_ledger.py <scratchpad>/ledger.json -o <scratchpad>/ux-ledger.html --open
```

The script validates the ledger and prints one error per fault with the decision index and field. Fix the ledger and rerun until it prints `wrote`. It reads each cited line from the source file and prints that line on the page, so the user sees the code behind every claim.

Then report in the terminal with this exact template, because the user reads the terminal before the page:

```
Built: <title> (<form factor>)
Primary task: <primary task>
Laws: <N> applied · <M> deviated

Applied
- <law id>: <decision> (<file>:<line>)

Deviated
- <law id>: <decision>. Reason: <reason>

Ledger: <absolute path to ux-ledger.html>
```

## Example

Input: "uxit a signup form for our mobile web app, email + password + plan picker, it's in src/pages/Signup.tsx"

Output after Step 3:

```
Options: Signup form (mobile web, 390 px)
Primary task: Create an account and pick a plan
Assumed: none

1. fitts, where the Create account button sits: A pinned to the viewport bottom / **B last element of the form**
2. hick, how the plan picker shows 3 plans: **A stacked cards, Team preselected** / B segmented control / C dropdown
...
Options page: http://127.0.0.1:52113/options.html
Pick on the page, click Save selections, then say "saved".
```

Output after Step 7, when the user saved `1B, 2A, ...`:

```
Built: Signup form (mobile web, 390 px)
Primary task: Create an account and pick a plan
Laws: 6 applied · 1 deviated

Applied
- fitts: Create account button 48 px tall, full width, last element of the form (src/pages/Signup.tsx:71)
- hick: Plan picker shows 3 plans, "Team" preselected and labelled Recommended (src/pages/Signup.tsx:44)
- von-restorff: Create account is the only filled button; "Sign in instead" is a text link (src/pages/Signup.tsx:71)
- postel: Email input trims spaces and lowercases before validation (src/pages/Signup.tsx:18)
- parkinson: autocomplete="email" and autocomplete="new-password" set (src/pages/Signup.tsx:33)
- proximity: 8 px label to input, 24 px between fields (src/pages/Signup.tsx:30)

Deviated
- doherty: Show a spinner in the button while the request runs. Reason: the Button component has no loading prop; adding one is outside the request.

Ledger: /private/tmp/claude-501/proj/scratchpad/ux-ledger.html
```

## Gotchas

- `preview_html` renders in a sandboxed iframe with no page CSS and no scripts. Classes from the user's app do nothing there, so inline every style or define it in a `<style>` block inside the snippet. Drive every animation with CSS, because a `<script>` in a preview never runs.
- A code fence around a saved `ux.html` reply is saved into the file and renders as stray text above the page. Start the reply with `<!doctype html>`.
- A saved page with no `<!--board:ux-skeleton-->` comment renders unstyled and has no Save button, because the board adds the styles and the script only where it finds that comment.
- A live preview rule that names the wrong item number shows the wrong pick. Items count from 1 in file order, and `build_options.py` rejects a rule that reads an item or key that does not exist.
- An animation that restarts the instant it ends hides the result. Hold the end state before the loop restarts.
- A preview that shows only the changed element gives the user nothing to judge its fit against. Redraw the neighbors by hand with inline styles, because the iframe cannot load the real screen.
- Open the options page from the URL that `serve.py` prints, not with `file://`, because the Save button posts to that server.
- Read `selections.txt` after the user says "saved", each round. The Save button overwrites it, so an earlier read holds stale picks.
- Do not publish the options page with the Artifact tool, because a published page cannot write `selections.txt`.
- Do not edit code before the user's picks arrive. A build that starts on the recommended options makes the page a formality.
- The script prints the cited line on the page. A citation that points at an import or a closing tag shows the user an unbacked claim, so cite the line that carries the value.
- Rerun the script after any edit to a cited file, because line numbers drift and the page then shows the wrong line.
- Run the script from the project root, or pass `--root <project root>`, because `file` paths resolve against the current directory.
- `miller` does not cap a nav or a menu at 7 items. The source site's own takeaway reads: "Don't use the 'magical number seven' to justify unnecessary design limitations." Apply it to what the user must remember, not to what the screen shows.
- Cite a law only for a decision Claude made. A default the design system already set (the stock button height) is not a decision, and listing it pads the ledger.
- `fitts` sizes depend on the form factor: 44 px for touch, 24 px for a mouse. A 32 px button is a pass on desktop and a fault on a phone.
- Reading code cannot measure latency. For `doherty`, the decision is the feedback state and the citation is the line that renders the pending state.
- The script rejects a law id that is not in `references/laws.md` and lists the valid ids. Copy the id from the heading; do not shorten or number it.
