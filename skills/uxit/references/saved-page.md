# Saved page skeleton

Read this in saved-output mode, before you write the page, and for the worked animated preview. Copy the skeleton exactly and fill the bracketed slots, because the board's script reads this markup to number the items and save the picks.

## Contents

- [Skeleton](#skeleton)
- [What the board adds](#what-the-board-adds)
- [Slots](#slots)
- [Live preview](#live-preview)
- [Worked animated preview](#worked-animated-preview)

---

## Skeleton

```html
<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>UX options: [title]</title>
<!--board:ux-skeleton-->
</head><body><main>
<h1>UX options: [title]</h1>
<dl><dt>Primary task</dt><dd>[primary task]</dd><dt>Form factor</dt><dd>[form factor]</dd><dt>Constraints</dt><dd>[constraints]</dd></dl>
<div class="assume"><h2>Claude assumed these. Correct a wrong one with a follow-up.</h2><ul><li>[assumption]</li></ul></div>

<section>
<h2>[choice]</h2>
<p class="law"><strong>[Law name].</strong> [law definition]</p>
<div class="cards">
<label class="card"><span class="head"><input type="radio" checked>[title A]</span>
<div class="pv">[preview A]</div>
<p>[decision A]</p><p class="why">[why A]</p></label>
<label class="card"><span class="head"><input type="radio">[title B]</span>
<div class="pv">[preview B]</div>
<p>[decision B]</p><p class="why">[why B]</p></label>
</div></section>

</main>
<div class="live" id="live">[live preview]</div>
</body></html>
```

## What the board adds

The board replaces the `<!--board:ux-skeleton-->` comment with the page styles and one script when it renders the page. Write none of these yourself, because a second copy collides with the board's:

- The page styles, the intro paragraph, and the dock on the right side that holds the live preview.
- The Save selections button, its `postMessage` call, and the status line.
- The Pause animations button, shown when a preview holds `@keyframes`.
- The item number in front of each `<h2>`, and the `A.`, `B.`, `C.` in front of each option title.
- Each radio's `name`, `data-key`, and `value`, and each section's `data-choice`.
- The Recommended badge, on the option that carries `checked`.
- The "shows your picks for items" line, read from the live preview's rules.

The script saves each pick as the `<h2>` text paired with the picked option's decision sentence, and the board hands that pair to planit as the UX decision.

## Slots

- Keep the `<!--board:ux-skeleton-->` comment in the `<head>`, spelled exactly, because the board renders a page without it as written, with no styles and no Save button.
- Repeat the `<section>` once per item, in item order. The script numbers the items in page order, and the live preview's `data-i<N>` rules follow that order.
- Write the `[choice]` text in the `<h2>` with no number, and keep the `R` IDs in it, because that text becomes the question the plan sees.
- Write the full decision sentence in the first `<p>` of each option, because that sentence is the answer the plan sees. Keep the `why` in the second `<p class="why">`.
- Put `checked` on exactly one radio per section: the recommended option.
- Write each option title with no letter. The script adds the key in page order.
- Copy the law name and definition from `references/laws.md`.
- Drop the Constraints pair or the `.assume` block when it has nothing to hold.
- A preview sits in the page, not in an iframe. Style it with inline styles and its own `<style>` block. Use none of the skeleton's class names (`card`, `head`, `cards`, `law`, `why`, `badge`, `assume`, `dock`, `bar`, `intro`, `pv`, `live`) inside a preview, and prefix each keyframe name with the item number and option key.
- Draw every preview on the light `.pv` background at fixed colors, or copy the real screen's colors when the app is dark. Do not use the page's CSS variables inside a preview, because the preview shows the user's app and not this page.

## Live preview

The `#live` box holds the live preview snippet from Step 2, and the script moves the box into the dock. The script sets `data-i1`, `data-i2`, and so on the box to the checked option keys, on load and on every pick. The snippet's rules read those attributes.

Two items of a checkout: item 1 places the Pay button, item 2 sets the weight of the order total.

```html
<div class="live" id="live">
<style>
.lv-pay{background:#1d4ed8;color:#fff;border-radius:8px;height:48px;line-height:48px;text-align:center;font-weight:600}
.lv-pay-pinned,.lv-pay-inline{display:none}
[data-i1="A"] .lv-pay-pinned{display:block;position:absolute;left:12px;right:12px;bottom:12px}
[data-i1="B"] .lv-pay-inline{display:block;margin-top:24px}
[data-i2="A"] .lv-total{font-weight:700;font-size:18px}
[data-i2="B"] .lv-total{color:#57534e}
</style>
<div style="width:390px;height:100%;margin:0 auto;position:relative;padding:12px;background:#f5f5f4">
  <div style="height:40px;border:1px solid #d6d3d1;border-radius:6px;background:#fff;margin-bottom:8px"></div>
  <div style="height:40px;border:1px solid #d6d3d1;border-radius:6px;background:#fff;margin-bottom:12px"></div>
  <div class="lv-total" style="display:flex;justify-content:space-between"><span>Total</span><span>$42.00</span></div>
  <div class="lv-pay lv-pay-inline">Pay $42.00</div>
  <div class="lv-pay lv-pay-pinned">Pay $42.00</div>
</div>
</div>
```

- Follow the preview rules in Slots: fixed light colors, no skeleton class names, no page CSS variables.

## Worked animated preview

Item 2 of an archive flow: what happens to a card after the user clicks Archive. Option B, "Card collapses, then an Undo toast appears". The preview draws four levels: the board, the Done lane, the card, and the Archive button. A cursor dot shows the click. The loop runs 6 seconds and holds the end state from 55% to 100%.

```html
<div class="pv">
<style>
@keyframes i2b-cursor{0%{transform:translate(40px,150px)}18%,100%{transform:translate(336px,74px)}}
@keyframes i2b-click{0%,18%{box-shadow:0 0 0 0 #1d4ed8}24%{box-shadow:0 0 0 10px #1d4ed800}100%{box-shadow:0 0 0 0 #1d4ed800}}
@keyframes i2b-collapse{0%,24%{max-height:74px;opacity:1;margin-bottom:8px;padding:8px}27.3%,100%{max-height:0;opacity:0;margin-bottom:0;padding:0 8px;border-width:0}}
@keyframes i2b-toast{0%,30%{opacity:0;transform:translateY(8px)}33.3%,100%{opacity:1;transform:none}}
@keyframes i2b-step1{0%,22%{opacity:1}26%,100%{opacity:0}}
@keyframes i2b-step2{0%,24%{opacity:0}28%,100%{opacity:1}}
</style>
<div style="width:400px;height:100%;margin:0 auto;position:relative;background:#f5f5f4">
<div style="display:flex;gap:8px;padding:10px;height:100%">
  <div style="flex:1;opacity:.45"><div style="font-weight:600;font-size:12px;margin-bottom:6px">Review</div>
    <div style="height:48px;border:1px solid #d6d3d1;border-radius:6px;background:#fff"></div></div>
  <div style="flex:1.4"><div style="font-weight:600;font-size:12px;margin-bottom:6px">Done</div>
    <div style="overflow:hidden;border:1px solid #a8a29e;border-radius:6px;background:#fff;animation:i2b-collapse 6s infinite">
      <div style="font-weight:600">Add export button</div>
      <div style="display:flex;justify-content:space-between;align-items:center;margin-top:6px">
        <span style="font-size:12px;color:#57534e">Done</span>
        <span style="border:2px solid #1d4ed8;color:#1d4ed8;border-radius:6px;padding:2px 10px;font-weight:600">Archive</span></div></div>
    <div style="height:48px;border:1px solid #d6d3d1;border-radius:6px;background:#fff;opacity:.45"></div></div>
</div>
<div style="position:absolute;left:50%;bottom:34px;margin-left:-110px;width:220px;background:#1c1917;color:#fff;border-radius:6px;padding:8px 12px;display:flex;justify-content:space-between;animation:i2b-toast 6s infinite">Card archived <b style="color:#93c5fd">Undo</b></div>
<div style="position:absolute;left:0;top:0;width:14px;height:14px;border-radius:50%;background:#1d4ed8;opacity:.85;animation:i2b-cursor 6s infinite,i2b-click 6s infinite"></div>
<div style="position:absolute;left:10px;bottom:8px;font-size:12px;font-weight:600;color:#1d4ed8;animation:i2b-step1 6s infinite">1 Click Archive</div>
<div style="position:absolute;left:10px;bottom:8px;font-size:12px;font-weight:600;color:#1d4ed8;animation:i2b-step2 6s infinite">2 Card collapses in 200 ms, Undo stays 5 s</div>
</div>
</div>
```

What the example does, so the other options can match it:

- **Fixed stage.** Everything sits in one 400 px wide stage, so the cursor's pixel target stays on the Archive button when the option card resizes.
- **Trigger.** The cursor reaches the Archive button at 18% of the loop and the click ring fires from 18% to 24%.
- **Real duration.** The collapse runs from 24% to 27.3% of a 6 second loop, which is 200 ms.
- **Hold.** Every animation reaches its end state by 33.3% and holds it to 100%, so the result stays on screen for 4 seconds.
- **Captions.** Two step labels share one position and swap at the click.
- **Same frame for option A.** Option A, "Card disappears at once, no toast", reuses the board, the cursor, the loop length, and the captions. Only the collapse and the toast differ.
