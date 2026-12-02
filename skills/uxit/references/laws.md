# Laws of UX: build rules

The 30 laws listed on lawsofux.com, each with a build rule. The law names and the quoted definitions come from that site. The "Applies when", "Build", and "Check" lines are this skill's own rules. `scripts/build_ledger.py` parses the `### id: Name` headings and the `>` definition lines, so keep that shape when editing.

## Contents

- [Select laws by screen feature](#select-laws-by-screen-feature)
- [Targets and response](#targets-and-response): `fitts`, `doherty`
- [Choices](#choices): `hick`, `choice-overload`, `serial-position`, `von-restorff`
- [Memory and load](#memory-and-load): `miller`, `chunking`, `working-memory`, `cognitive-load`, `selective-attention`
- [Grouping](#grouping): `proximity`, `common-region`, `similarity`, `uniform-connectedness`, `pragnanz`
- [Expectations](#expectations): `jakob`, `mental-model`, `paradox-active-user`, `aesthetic-usability`
- [Flows](#flows): `goal-gradient`, `zeigarnik`, `peak-end`, `parkinson`, `flow`
- [Input and complexity](#input-and-complexity): `postel`, `tesler`, `occam`, `pareto`, `cognitive-bias`

## Select laws by screen feature

Find every row that matches the screen. Then read only those laws' entries.

| The screen has | Laws to read |
|---|---|
| Any clickable or tappable control | `fitts` |
| An action that waits on the network or on computation | `doherty` |
| A set of options: nav, menu, pricing tiers, settings, filters | `hick`, `choice-overload`, `serial-position`, `von-restorff` |
| A form or any text input | `postel`, `chunking`, `working-memory`, `tesler` |
| More than one step: onboarding, checkout, wizard, upload | `goal-gradient`, `zeigarnik`, `peak-end`, `parkinson`, `flow` |
| Dense content: dashboard, table, long page, card grid | `proximity`, `common-region`, `similarity`, `uniform-connectedness`, `pragnanz`, `selective-attention`, `cognitive-load`, `miller` |
| A pattern users know from other products: cart, login, search, feed | `jakob`, `mental-model` |
| A first-run state or a new feature | `paradox-active-user` |
| A scope question: which features, which defaults, which to hide | `pareto`, `occam`, `tesler` |
| A default value, a price, a confirmation, or a destructive action | `cognitive-bias` |
| New visual styling | `aesthetic-usability` |

## Targets and response

### fitts: Fitts's Law
> "The time to acquire a target is a function of the distance to and size of the target."
- **Applies when:** the screen has any control the user clicks or taps.
- **Build:** Size touch targets at least 44x44 px and mouse targets at least 24x24 px. Leave at least 8 px between adjacent targets. Place the primary action where the pointer or thumb already is: at the end of the form, or pinned to the bottom of a phone viewport.
- **Check:** the primary action's height and padding in the code meet the size for the form factor.

### doherty: Doherty Threshold
> Productivity rises when a computer and its users interact at a pace under 400 ms, so neither waits on the other. (paraphrase)
- **Applies when:** an action waits on a request, a computation, or a page load.
- **Build:** Show feedback within 400 ms of every action: a pressed state at once, then a spinner, skeleton, or optimistic update while the work runs. Show a progress bar for a wait over about 2 seconds.
- **Check:** every async handler sets a pending state that the markup renders.

## Choices

### hick: Hick's Law
> "The time it takes to make a decision increases with the number and complexity of choices."
- **Applies when:** the user picks from a set of options.
- **Build:** Cut the options shown at one time to the ones the primary task needs. Group the rest under labelled sections or a "More" control. Mark one option as recommended. Do not shorten labels to icons alone to save space, because an unlabelled icon costs more decision time than the option it hides.
- **Check:** count the options visible at one level, and confirm one is marked as the default or recommended choice.

### choice-overload: Choice Overload
> The tendency for people to get overwhelmed when they are presented with a large number of options. (paraphrase)
- **Applies when:** the user compares items: plans, products, templates.
- **Build:** Show at most about 4 items side by side. Add filters or search above a longer list. Give each item the same attribute rows so the user compares like with like.
- **Check:** a comparison view has a featured item and a way to narrow the list.

### serial-position: Serial Position Effect
> "Users have a propensity to best remember the first and last items in a series."
- **Applies when:** the screen has an ordered list of actions or nav items.
- **Build:** Put the two most-used items first and last. Put low-use items in the middle.
- **Check:** the first and last items of each nav or action list are the ones the primary task uses most.

### von-restorff: Von Restorff Effect
> When several similar objects are present, the one that differs from the rest is most likely to be remembered. (paraphrase)
- **Applies when:** one element in a group matters more than its siblings.
- **Build:** Give exactly one element per view the standout treatment: filled against outlined, or the accent color. Do not rely on color alone to carry the difference, because a user with a color vision deficiency loses the signal.
- **Check:** one primary-styled control per view, and it differs in more than hue.

## Memory and load

### miller: Miller's Law
> "The average person can only keep 7 (plus or minus 2) items in their working memory."
- **Applies when:** the user must hold items in mind across the screen.
- **Build:** Organize content into groups of about 5 to 9 items with a heading per group. Do not use the number to cap a nav or a menu, because the law limits what the user must remember, not what the screen can show.
- **Check:** no ungrouped run of more than 9 sibling items the user must compare from memory.

### chunking: Chunking
> "A process by which individual pieces of an information set are broken down and then grouped together in a meaningful whole."
- **Applies when:** the screen shows long strings or long forms.
- **Build:** Format long values in chunks: phone numbers, card numbers, codes. Split a form of more than about 7 fields into titled sections.
- **Check:** long numeric inputs have a mask or spaced display, and long forms have `fieldset` sections or headings.

### working-memory: Working Memory
> "A cognitive system that temporarily holds and manipulates information needed to complete tasks."
- **Applies when:** a later step needs information from an earlier step or screen.
- **Build:** Carry the needed information forward and show it where the user acts on it: an order summary beside the pay button, the chosen plan on the confirm step. Mark visited links and completed steps.
- **Check:** no step asks the user to recall a value that an earlier step showed.

### cognitive-load: Cognitive Load
> "The amount of mental resources needed to understand and interact with an interface."
- **Applies when:** the screen carries more than one task or more than one content type.
- **Build:** Remove every element that does not serve the primary task named in Step 0. Replace a block of instructions with a label and a default value.
- **Check:** each element on the screen maps to the primary task or to navigation away from it.

### selective-attention: Selective Attention
> The process of focusing attention only on a subset of stimuli in an environment, usually those related to our goals. (paraphrase)
- **Applies when:** the screen has banners, promotions, alerts, or animation.
- **Build:** Keep critical content out of the regions users treat as ads: the top banner strip and the right rail. Do not style real content like a promotion. Animate one thing at a time.
- **Check:** errors and required notices render next to the control they concern, not in a page banner alone.

## Grouping

### proximity: Law of Proximity
> "Objects that are near, or proximate to each other, tend to be grouped together."
- **Applies when:** the screen places related and unrelated elements near each other.
- **Build:** Set the gap inside a group to at most half the gap between groups: 8 px label to field, 24 px field to next field.
- **Check:** each label sits closer to its own control than to any other.

### common-region: Law of Common Region
> "Elements tend to be perceived into groups if they are sharing an area with a clearly defined boundary."
- **Applies when:** groups need a stronger boundary than spacing gives.
- **Build:** Wrap each group in one card, border, or background. Put only related controls inside one boundary.
- **Check:** no card encloses controls that act on different objects.

### similarity: Law of Similarity
> The human eye tends to perceive similar elements in a design as a complete picture, shape, or group, even if those elements are separated. (paraphrase)
- **Applies when:** the screen repeats an element type.
- **Build:** Give every element with the same function the same style. Give links and buttons a style that no static text shares.
- **Check:** one component or class per function, with no one-off inline variants.

### uniform-connectedness: Law of Uniform Connectedness
> "Elements that are visually connected are perceived as more related than elements with no connection."
- **Applies when:** steps, statuses, or related items need a visible relation.
- **Build:** Connect related elements with a line, a shared color, or a frame: a stepper line between steps, a rule between a tab and its panel.
- **Check:** a stepper or timeline draws its connector, and the active tab joins its panel.

### pragnanz: Law of Prägnanz
> People perceive and interpret ambiguous or complex images as the simplest form possible, because that interpretation takes the least cognitive effort. (paraphrase)
- **Applies when:** the screen uses icons, illustrations, or complex layout shapes.
- **Build:** Use simple, regular shapes and one alignment grid. Choose the icon with the fewest strokes that still reads.
- **Check:** elements align to shared column edges, and icons come from one set.

## Expectations

### jakob: Jakob's Law
> "Users spend most of their time on other sites." Users prefer your site to work the same way as the sites they already know. (second sentence paraphrased)
- **Applies when:** the screen implements a pattern users know from other products.
- **Build:** Follow the platform convention for the pattern: logo links home, search at the top, cart at the top right, primary action on the right of a dialog on the web. Name the product you copied the pattern from in the ledger decision.
- **Check:** the decision names a convention, and the code matches it.

### mental-model: Mental Model
> "A compressed model based on what we think we know about a system and how it works."
- **Applies when:** the screen models a real-world or established object: a cart, a calendar, a folder.
- **Build:** Use the object's own words and structure. A cart has line items, quantities, and a total. A calendar has days in a week grid.
- **Check:** labels use the user's nouns, with no internal entity names.

### paradox-active-user: Paradox of the Active User
> "Users never read manuals but start using the software immediately."
- **Applies when:** the screen is a first-run state or introduces a feature.
- **Build:** Put guidance inside the task: placeholder examples, an empty state with one action, inline hints. Do not gate the task behind a tutorial.
- **Check:** the empty state renders an action, and no modal tour blocks first use.

### aesthetic-usability: Aesthetic-Usability Effect
> "Users often perceive aesthetically pleasing design as design that's more usable."
- **Applies when:** the build adds new visual styling.
- **Build:** Take every spacing, radius, color, and type value from the project's tokens or one scale. Do not let polish stand in for a usability test, because a pleasing screen hides its faults from the people reviewing it.
- **Check:** no raw off-scale values in the new styles.

## Flows

### goal-gradient: Goal-Gradient Effect
> "The tendency to approach a goal increases with proximity to the goal."
- **Applies when:** the task has more than one step.
- **Build:** Show progress toward the end: "Step 2 of 3", a progress bar, or a checklist. Start the indicator above zero when the user has already done part of the work.
- **Check:** the flow renders a progress indicator that takes the current step as input.

### zeigarnik: Zeigarnik Effect
> "People remember uncompleted or interrupted tasks better than completed tasks."
- **Applies when:** a task can stop before it finishes: a profile, a draft, a setup.
- **Build:** Show the unfinished state and one control that resumes it: "Finish setup: 2 of 5 done". Save the draft so the resume works.
- **Check:** an incomplete record renders a resume control, and the draft persists.

### peak-end: Peak-End Rule
> People judge an experience largely by how they felt at its peak and at its end, not by the average of every moment. (paraphrase)
- **Applies when:** the flow has a final state: a confirmation, a success, a failure.
- **Build:** Design the last screen. Say what happened, what happens next, and give one next action. Design the worst moment too: the payment failure or the empty search result.
- **Check:** the success state and the main failure state each render a message and a next action.

### parkinson: Parkinson's Law
> "Any task will inflate until all of the available time is spent."
- **Applies when:** the user fills in data the system can already supply.
- **Build:** Cut the task's duration below what the user expects: set `autocomplete` attributes, fill known values, choose defaults.
- **Check:** inputs for name, email, address, and card carry `autocomplete` values.

### flow: Flow
> The mental state in which a person performing an activity is fully immersed in energized focus, full involvement, and enjoyment. (paraphrase)
- **Applies when:** the user works in the screen for minutes at a time: an editor, a queue, a data-entry task.
- **Build:** Remove interruptions from the working path. Use inline validation in place of blocking dialogs. Keep keyboard focus in the working area after each action.
- **Check:** no `alert` or blocking modal fires on the working path, and focus returns after save.

## Input and complexity

### postel: Postel's Law
> "Be liberal in what you accept, and conservative in what you send."
- **Applies when:** the screen takes typed input.
- **Build:** Accept the formats users type: spaces in card numbers, any case in emails, several date forms. Normalize the value in code. Return one consistent format.
- **Check:** input handlers trim and normalize before validation, and no error rejects a format the code can parse.

### tesler: Tesler's Law
> Also called the Law of Conservation of Complexity: for any system there is a certain amount of complexity which cannot be reduced.
- **Applies when:** a task has complexity that either the user or the system must carry.
- **Build:** Move the complexity into the system: detect card type from the number, derive city from postal code, infer the time zone. Keep a control only when the system cannot decide for the user.
- **Check:** no input asks for a value the code can derive from another input.

### occam: Occam's Razor
> Among competing hypotheses that predict equally well, the one with the fewest assumptions should be selected. (paraphrase)
- **Applies when:** two designs meet the same requirement.
- **Build:** Build the design with fewer elements and fewer states. Remove elements until removing one more breaks the primary task.
- **Check:** the ledger decision names the element removed or the simpler alternative chosen.

### pareto: Pareto Principle
> "The Pareto principle states that, for many events, roughly 80% of the effects come from 20% of the causes."
- **Applies when:** the screen offers many features of unequal use.
- **Build:** Identify the few actions most users take and give them the most prominent positions. Put the rest one level down.
- **Check:** the top-level controls are the ones the primary task uses.

### cognitive-bias: Cognitive Bias
> A systematic error of thinking or rationality in judgment that influences our perception of the world and our decision-making ability. (paraphrase)
- **Applies when:** the screen sets a default, shows a price, or asks for confirmation.
- **Build:** Set each default to the option that serves the user, because most users keep the default. Word confirmations neutrally. Do not use a default, an anchor price, or a guilt-worded decline button to steer the user against their interest.
- **Check:** every preselected option is one the user would pick with full information, and the decline label is neutral.
