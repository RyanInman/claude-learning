#!/usr/bin/env python3
"""Validate a UX options file and render the page the user picks options from.

  build_options.py OPTIONS.json -o options.html         write the options page
  build_options.py OPTIONS.json --selections "1B,2A"    print the chosen decision per item

The page shows one section per item (one law, one design choice) with 2-3
option cards. Each card renders its preview_html in a sandboxed iframe. The
recommended option starts selected. A dock on the right side of the window renders
live_preview_html with one data-i<N>="<key>" attribute per item on its <body>,
and repaints on every pick. The dock scrolls separately from the items. "Save
selections" POSTs a string like "1B, 2A" to serve.py, which writes
selections.txt next to the page.

Exit 0: success. Exit 1: validation errors on stderr. Exit 2: usage error or
unreadable input. Stdlib only.
"""
import argparse
import html
import json
import re
import sys
from pathlib import Path

from build_ledger import load_laws, text

KEYS = "ABC"
SEL_FILE = "selections.txt"
LIVE_REF = re.compile(r"data-i(\d+)\s*=\s*[\"']?([A-C])\b")


def live_refs(live):
    """Return the sorted (item number, key) pairs the live preview's rules read."""
    return sorted({(int(n), k) for n, k in LIVE_REF.findall(live)})


def validate(data, laws):
    errors = []
    if not text(data.get("title")):
        errors.append("title: expected a non-empty string")
    context = data.get("context")
    if not isinstance(context, dict):
        context = {}
    for key in ("primary_task", "form_factor"):
        if not text(context.get(key)):
            errors.append(f"context.{key}: expected a non-empty string")
    assumptions = context.get("assumptions", [])
    if not isinstance(assumptions, list) or not all(text(a) for a in assumptions):
        errors.append("context.assumptions: expected a list of non-empty strings")
    items = data.get("items")
    if not isinstance(items, list) or not items:
        errors.append("items: expected a non-empty list")
        return errors
    for i, item in enumerate(items, 1):
        where = f"items[{i}]"
        if not isinstance(item, dict):
            errors.append(f"{where}: expected an object")
            continue
        if item.get("law") not in laws:
            errors.append(f"{where}.law: '{item.get('law')}' is not a law id. Valid ids: {', '.join(sorted(laws))}")
        if not text(item.get("choice")):
            errors.append(f"{where}.choice: expected a non-empty string")
        options = item.get("options")
        if not isinstance(options, list) or not 2 <= len(options) <= 3 or not all(isinstance(o, dict) for o in options):
            errors.append(f"{where}.options: expected 2 or 3 option objects")
            continue
        for j, opt in enumerate(options):
            ow = f"{where}.options[{KEYS[j]}]"
            if opt.get("key") != KEYS[j]:
                errors.append(f"{ow}.key: expected '{KEYS[j]}', got '{opt.get('key')}'")
            for field in ("title", "decision", "why", "preview_html"):
                if not text(opt.get(field)):
                    errors.append(f"{ow}.{field}: expected a non-empty string")
        recommended = sum(o.get("recommended") is True for o in options)
        if recommended != 1:
            errors.append(f"{where}.options: expected exactly one option with recommended: true, got {recommended}")
    live = data.get("live_preview_html")
    if not text(live):
        errors.append("live_preview_html: expected a non-empty string")
        return errors
    refs = live_refs(live)
    if not refs:
        errors.append('live_preview_html: no rule reads a pick. Write rules such as [data-i1="A"] .lv-x{display:block}')
    for n, key in refs:
        if not 1 <= n <= len(items):
            errors.append(f"live_preview_html: data-i{n} names item {n}, which does not exist (1-{len(items)})")
            continue
        options = items[n - 1].get("options") if isinstance(items[n - 1], dict) else None
        if isinstance(options, list) and KEYS.index(key) >= len(options):
            errors.append(f"live_preview_html: data-i{n}=\"{key}\" names an option item {n} does not have")
    return errors


def parse_selections(raw, items):
    """Return ({item number: key}, errors). Every item needs exactly one pick."""
    picks, errors = {}, []
    for token in filter(None, (t.strip() for t in raw.split(","))):
        m = re.fullmatch(r"(\d+)([A-C])", token)
        if not m:
            errors.append(f"selections: '{token}' is not in the form <item number><A|B|C>")
            continue
        n, key = int(m.group(1)), m.group(2)
        if not 1 <= n <= len(items):
            errors.append(f"selections: item {n} does not exist (1-{len(items)})")
        elif KEYS.index(key) >= len(items[n - 1]["options"]):
            errors.append(f"selections: item {n} has no option {key}")
        elif n in picks:
            errors.append(f"selections: item {n} is picked twice")
        else:
            picks[n] = key
    for n in range(1, len(items) + 1):
        if n not in picks and not any(f"item {n} " in e for e in errors):
            errors.append(f"selections: item {n} has no pick")
    return picks, errors


CSS = """
:root{--bg:#fafaf9;--card:#fff;--ink:#1c1917;--dim:#57534e;--line:#d6d3d1;--accent:#1d4ed8;--accentbg:#dbeafe;--ok:#166534;--okbg:#dcfce7;--err:#b91c1c}
@media (prefers-color-scheme:dark){:root{--bg:#1c1917;--card:#292524;--ink:#fafaf9;--dim:#a8a29e;--line:#44403c;--accent:#93c5fd;--accentbg:#1e3a8a;--ok:#86efac;--okbg:#14532d;--err:#fca5a5}}
*{box-sizing:border-box}
body{margin:0;padding-right:448px;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
main{max-width:1200px;margin:0 auto;padding:32px 16px}
h1{font-size:28px;line-height:1.2;margin:0 0 8px}
.intro{color:var(--dim);margin:0 0 16px;max-width:70ch}
dl{display:grid;grid-template-columns:max-content 1fr;gap:4px 16px;margin:16px 0;color:var(--dim)}
dt{font-weight:600}dd{margin:0}
.assume{border:1px solid var(--line);border-radius:8px;padding:12px 16px;margin:0 0 32px;background:var(--card)}
.assume h2{font-size:15px;margin:0 0 4px}.assume ul{margin:0;padding-left:20px;color:var(--dim)}
section{margin:0 0 40px}
section h2{font-size:20px;margin:0}
.law{color:var(--dim);font-size:14px;margin:2px 0 12px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px}
.card{display:block;background:var(--card);border:2px solid var(--line);border-radius:8px;padding:12px;cursor:pointer}
.card:has(input:checked){border-color:var(--accent);box-shadow:0 0 0 2px var(--accentbg)}
.card:has(input:focus-visible){outline:3px solid var(--accent);outline-offset:2px}
.head{display:flex;gap:8px;align-items:center;margin:0 0 8px;font-weight:600}
.head input{width:20px;height:20px;margin:0;accent-color:var(--accent)}
.badge{margin-left:auto;font-size:13px;padding:2px 8px;border-radius:999px;color:var(--ok);background:var(--okbg)}
iframe{width:100%;height:300px;border:1px solid var(--line);border-radius:4px;background:#fff;display:block;pointer-events:none}
.card p{margin:8px 0 0;font-size:14px}.why{color:var(--dim)}
.dock{position:fixed;top:0;right:0;bottom:0;width:448px;overflow-y:auto;background:var(--card);border-left:1px solid var(--line)}
.dock details{padding:8px 16px 0}
.dock summary{font-size:14px;font-weight:600;cursor:pointer}
.dock summary span{font-weight:400;color:var(--dim)}
#live{margin-top:8px}
.bar{padding:12px 16px;display:flex;gap:16px;align-items:center;flex-wrap:wrap}
button{font:600 16px system-ui,sans-serif;min-height:44px;padding:0 20px;border:0;border-radius:8px;background:var(--accent);color:var(--bg);cursor:pointer}
#status{font-size:14px;color:var(--dim)}#status.ok{color:var(--ok)}#status.err{color:var(--err)}
"""

JS = """
const st=document.getElementById('status');
document.getElementById('save').addEventListener('click',async()=>{
  const s=[...document.querySelectorAll('input[type=radio]:checked')].map(r=>r.name.slice(1)+r.value).join(', ');
  st.className='';st.textContent='Saving\\u2026';
  try{
    const r=await fetch('/selections?name=%s',{method:'POST',body:s});
    if(!r.ok)throw new Error(r.status);
    st.className='ok';st.textContent='Saved '+s+'. Return to the terminal and say "saved".';
  }catch(e){
    st.className='err';st.textContent='Could not save: open this page from the URL the terminal printed, then try again.';
  }
});
const live=document.getElementById('live');
function paint(){
  const a=[...document.querySelectorAll('input[type=radio]:checked')].map(r=>'data-'+r.name+'="'+r.value+'"').join(' ');
  live.srcdoc='<body '+a+'>'+LIVE;
}
document.addEventListener('change',paint);paint();
""" % SEL_FILE


def render(data, laws):
    e = html.escape
    ctx = data["context"]
    rows = "".join(
        f"<dt>{e(label)}</dt><dd>{e(ctx[key])}</dd>"
        for key, label in (("primary_task", "Primary task"), ("form_factor", "Form factor"), ("constraints", "Constraints"))
        if text(ctx.get(key))
    )
    assume = ""
    if ctx.get("assumptions"):
        lis = "".join(f"<li>{e(a)}</li>" for a in ctx["assumptions"])
        assume = f"<div class='assume'><h2>Claude assumed these. Correct a wrong one in the terminal.</h2><ul>{lis}</ul></div>"
    sections = []
    for i, item in enumerate(data["items"], 1):
        law = laws[item["law"]]
        cards = []
        for opt in item["options"]:
            rec = opt.get("recommended") is True
            cards.append(
                f"<label class='card'><span class='head'><input type='radio' name='i{i}' value='{opt['key']}'{' checked' if rec else ''}>"
                f"{opt['key']}. {e(opt['title'])}{'<span class=badge>Recommended</span>' if rec else ''}</span>"
                f"<iframe sandbox='' loading='lazy' title='Item {i} option {opt['key']}: {e(opt['title'])}' srcdoc='{e(opt['preview_html'])}'></iframe>"
                f"<p>{e(opt['decision'])}</p><p class='why'>{e(opt['why'])}</p></label>"
            )
        sections.append(
            f"<section><h2>{i}. {e(item['choice'])}</h2>"
            f"<p class='law'><strong>{e(law['name'])}.</strong> {e(law['definition'])}</p>"
            f"<div class='cards'>{''.join(cards)}</div></section>"
        )
    shown = ", ".join(str(n) for n in sorted({n for n, _ in live_refs(data["live_preview_html"])}))
    live_js = "const LIVE=" + json.dumps(data["live_preview_html"]).replace("</", "<\\/") + ";"
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        f"<title>UX options: {e(data['title'])}</title><style>{CSS}</style></head><body><main>"
        f"<h1>UX options: {e(data['title'])}</h1>"
        "<p class='intro'>Each section is one design choice. The recommended option starts selected. "
        "Pick one option per section, then click Save selections. "
        "The live preview on the right side of the window shows your picks applied together.</p>"
        f"<dl>{rows}</dl>{assume}{''.join(sections)}</main>"
        f"<div class='dock'><details open><summary>Live preview <span>shows your picks for items {shown}</span></summary>"
        "<iframe id='live' sandbox='' title='Live preview of the selected options'></iframe></details>"
        "<div class='bar'><button id='save' type='button'>Save selections</button><span id='status' role='status'></span></div></div>"
        f"<script>{live_js}{JS}</script></body></html>"
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("options")
    ap.add_argument("-o", "--output")
    ap.add_argument("--selections", help='chosen options, e.g. "1B,2A"')
    args = ap.parse_args()
    if (args.output is None) == (args.selections is None):
        print("error: pass exactly one of -o PAGE.html or --selections", file=sys.stderr)
        return 2
    try:
        data = json.loads(Path(args.options).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as err:
        print(f"error: cannot read {args.options}: {err}", file=sys.stderr)
        return 2
    if not isinstance(data, dict):
        print("error: the options file must be a JSON object", file=sys.stderr)
        return 2
    laws = load_laws()
    errors = validate(data, laws)
    picks = {}
    if not errors and args.selections is not None:
        picks, errors = parse_selections(args.selections, data["items"])
    if errors:
        for err in errors:
            print(f"error: {err}", file=sys.stderr)
        print(f"{len(errors)} error(s). Fix them and rerun.", file=sys.stderr)
        return 1
    if args.selections is not None:
        for n, item in enumerate(data["items"], 1):
            opt = item["options"][KEYS.index(picks[n])]
            print(f"{n}{picks[n]} {item['law']}: {opt['decision']}")
        return 0
    out = Path(args.output).resolve()
    out.write_text(render(data, laws), encoding="utf-8")
    print(f"wrote {out} ({len(data['items'])} items). The Save button writes {SEL_FILE} next to it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
