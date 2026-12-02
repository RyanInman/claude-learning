# review.json schema

`scripts/build_review.py` reads this file. Write one per review round.

```json
{
  "subject": "Checkout page",
  "screenshot": "checkout.png",
  "context": {
    "form_factor": "desktop web",
    "viewport": "about 1440 x 900, judged from the screenshot",
    "real_world_use": "Online food ordering for a single restaurant, pickup only",
    "analog": "Restaurant menu joined to an online storefront"
  },
  "components": [
    {"name": "Customize button", "region": "one per item card", "does": "Opens the item's options dialog (size, extras); the dialog ends in adding the item to the order", "triggers": "item options dialog", "state": "none shown; no count or added marker", "confidence": "inferred", "evidence": "Label 'Customize' with a '+' icon on every card; the cart says 'Add items to get started'"},
    {"name": "Category tabs", "region": "sticky strip under the info bar", "does": "Scrolls the menu to the chosen section", "triggers": "section scroll", "state": "active tab underlined in orange", "confidence": "inferred", "evidence": "Tab text matches the section heading below"}
  ],
  "live_preview_html": "<style>.lv-help{color:#9aa0a6}[data-i1='A'] .lv-help,[data-i1='B'] .lv-help{color:#5f6368}.lv-req{display:none}[data-i1='B'] .lv-req{display:inline}</style><div style='font:14px sans-serif;padding:24px'>...whole screen...</div>",
  "strengths": [
    {"category": "Typography", "score": 4, "evidence": "One scale (14/16/20/28), measure about 60 characters. T1, T3."},
    {"category": "Responsiveness and adaptivity", "score": null, "evidence": "Single static screenshot; cannot judge."}
  ],
  "items": [
    {
      "id": 1,
      "category": "Color and contrast",
      "score": 2,
      "evidence": "Helper text #9aa0a6 on #ffffff measures 2.6:1, below the 4.5:1 floor (W1). The required marker is a red asterisk only (W6).",
      "current_preview_html": "<div style='font:14px sans-serif;padding:16px'>...</div>",
      "options": [
        {
          "key": "A",
          "title": "Darken helper text to #5f6368",
          "change": "Change helper and placeholder color to #5f6368 (7.0:1 on white).",
          "reasoning": "Meets W1 with no layout change; cheapest fix.",
          "principles": ["W1"],
          "projected": 4,
          "recommended": false,
          "preview_html": "<div style='font:14px sans-serif;padding:16px'>...</div>"
        },
        {
          "key": "B",
          "title": "Darken helper text and add a 'Required' label",
          "change": "Same color fix, plus the word 'Required' next to the label in place of the asterisk.",
          "reasoning": "Fixes both findings: contrast (W1) and color-only meaning (W6). Text labels also survive grayscale and screen readers (W4).",
          "principles": ["W1", "W6", "W4"],
          "projected": 5,
          "affects": ["Required marker"],
          "recommended": true,
          "why_recommended": "Resolves every cited violation for one extra word per field.",
          "preview_html": "<div style='font:14px sans-serif;padding:16px'>...</div>"
        }
      ]
    }
  ]
}
```

Field rules:

- `components`: required, non-empty. One entry per component on the screen. `name` (unique, used by `affects`), `does` (what it accomplishes for the user, one sentence), and `confidence` (`stated`, `inferred`, or `unknown`) are mandatory; `region`, `triggers`, `state`, and `evidence` are shown when present. The script renders the inventory under the scorecard, because the user corrects a wrong guess there before choosing options built on it.
- `options[].affects`: optional list of component names from `components`. The script refuses an unknown name and renders the names on the option card. When present, the option's `change` says what happens to each component's job.
- `items[].id`: integer, 1-based, unique. The terminal reply uses it (`1B`).
- `items[].score`: integer 0-5. Items are the categories scored 0-3.
- `items[].options`: 2 or 3 entries. Exactly one has `recommended: true` with a `why_recommended`.
- `options[].key`: `"A"`, `"B"`, `"C"`.
- `options[].principles`: IDs from `references/principles.md`. At least one.
- `options[].projected`: integer 0-5, the score after this change.
- `preview_html` and `current_preview_html`: self-contained HTML with inline styles only, because the script renders it in a sandboxed iframe with no page CSS. Keep each under about 40 lines and 220 px tall. Show the affected region, not the whole page.
- `live_preview_html`: required. One snippet of the whole reviewed screen, drawn once at the form factor in `context`, with every item's variants inside it. The page sets one attribute per item on the snippet's `<body>`: `data-i<id>="<key>"`, where `<key>` is the picked option or `-` for Change nothing. Hide every variant of a changed element and show one per pick with rules such as `[data-i1="B"] .lv-req{display:inline}`; make the unchanged look the default or give it a `[data-i1="-"]` rule. Write a rule for every option of each item the screen shows, so no pick leaves the preview unchanged. Prefix classes with `lv-`. No scripts: they never run. The script refuses a rule that names an unknown item or option, and renders the snippet in the options page dock, repainted on each pick. Save renders it with the picks as the After screen of `final-design.html`, so draw the whole screen at real detail.
- `screenshot`: optional path, relative to the JSON file. The script inlines it as base64.
- `context`: required. `form_factor` (desktop web, mobile web, native iOS, native Android, tablet, kiosk) and `real_world_use` are mandatory; `viewport` and `analog` are shown when present. The script renders it above the scorecard, because the reader judges every option against it.
- `current_preview_html`: optional. The script renders it as the last card of each item, titled "Change nothing", with its own radio button, so the user sees the do-nothing choice beside the real options.
- `strengths`: every category not raised: scored 4, 5, or `null`. Use `"score": null` with evidence that says why the input cannot show it, because the scorecard must list all twelve categories.
