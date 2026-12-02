#!/usr/bin/env python3
"""Validate a UX ledger and render it as one self-contained HTML page.

  build_ledger.py LEDGER.json -o PAGE.html [--root DIR] [--open]

--root DIR   directory that `file` paths in the ledger are relative to (default: cwd)
--open       open the page in the default browser

Checks every decision: the law id exists in references/laws.md, an applied
decision cites a file and line that exist under --root, a deviated decision
gives a reason. The page prints the cited source line next to each decision.

Exit 0: page written, summary on stdout. Exit 1: validation errors on stderr.
Exit 2: usage error or unreadable input. Stdlib only.
"""
import argparse
import html
import json
import re
import sys
import webbrowser
from pathlib import Path

LAWS_MD = Path(__file__).resolve().parent.parent / "references" / "laws.md"
HEADING = re.compile(r"^### ([a-z-]+): (.+)$")


def load_laws():
    laws, current = {}, None
    for line in LAWS_MD.read_text(encoding="utf-8").splitlines():
        m = HEADING.match(line)
        if m:
            current = m.group(1)
            laws[current] = {"name": m.group(2), "definition": ""}
        elif current and line.startswith("> ") and not laws[current]["definition"]:
            laws[current]["definition"] = line[2:]
    return laws


def text(value):
    return isinstance(value, str) and value.strip() != ""


def validate(ledger, laws, root):
    errors = []
    if not text(ledger.get("title")):
        errors.append("title: expected a non-empty string")
    context = ledger.get("context")
    if not isinstance(context, dict):
        context = {}
    for key in ("primary_task", "form_factor"):
        if not text(context.get(key)):
            errors.append(f"context.{key}: expected a non-empty string")
    decisions = ledger.get("decisions")
    if not isinstance(decisions, list) or not decisions:
        errors.append("decisions: expected a non-empty list")
        return errors
    for i, d in enumerate(decisions, 1):
        where = f"decisions[{i}]"
        if not isinstance(d, dict):
            errors.append(f"{where}: expected an object")
            continue
        if d.get("law") not in laws:
            errors.append(f"{where}.law: '{d.get('law')}' is not a law id. Valid ids: {', '.join(sorted(laws))}")
        if not text(d.get("decision")):
            errors.append(f"{where}.decision: expected a non-empty string")
        status = d.get("status")
        if status == "applied":
            path, line = d.get("file"), d.get("line")
            if not text(path) or not isinstance(line, int):
                errors.append(f"{where}: an applied decision needs 'file' (string) and 'line' (integer)")
                continue
            target = root / path
            if not target.is_file():
                errors.append(f"{where}.file: {target} not found. Paths are relative to --root ({root})")
                continue
            lines = target.read_text(encoding="utf-8", errors="replace").splitlines()
            if not 1 <= line <= len(lines):
                errors.append(f"{where}.line: {line} is outside {path} (1-{len(lines)})")
            elif not lines[line - 1].strip():
                errors.append(f"{where}.line: {path}:{line} is a blank line. Cite the line that carries the value")
            else:
                d["_source"] = lines[line - 1].strip()[:200]
        elif status == "deviated":
            if not text(d.get("reason")):
                errors.append(f"{where}.reason: a deviated decision needs a reason")
        else:
            errors.append(f"{where}.status: expected 'applied' or 'deviated', got '{status}'")
    return errors


CSS = """
:root{--bg:#fafaf9;--card:#fff;--ink:#1c1917;--dim:#57534e;--line:#d6d3d1;--ok:#166534;--okbg:#dcfce7;--dev:#92400e;--devbg:#fef3c7;--code:#f5f5f4}
@media (prefers-color-scheme:dark){:root{--bg:#1c1917;--card:#292524;--ink:#fafaf9;--dim:#a8a29e;--line:#44403c;--ok:#86efac;--okbg:#14532d;--dev:#fcd34d;--devbg:#78350f;--code:#1c1917}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
main{max-width:860px;margin:0 auto;padding:32px 16px 64px}
h1{font-size:28px;line-height:1.2;margin:0 0 8px}
dl{display:grid;grid-template-columns:max-content 1fr;gap:4px 16px;margin:16px 0 24px;color:var(--dim)}
dt{font-weight:600}dd{margin:0}
.summary{margin:0 0 24px;font-weight:600}
article{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:16px;margin:0 0 16px}
header{display:flex;gap:8px;align-items:center;justify-content:space-between;flex-wrap:wrap}
h2{font-size:18px;margin:0}
.badge{font-size:13px;font-weight:600;padding:2px 8px;border-radius:999px}
.applied{color:var(--ok);background:var(--okbg)}.deviated{color:var(--dev);background:var(--devbg)}
blockquote{margin:8px 0 12px;color:var(--dim);font-size:14px}
p{margin:0 0 8px}
.cite{font:13px/1.5 ui-monospace,monospace;color:var(--dim);margin:0}
pre{background:var(--code);border:1px solid var(--line);border-radius:4px;padding:8px;margin:4px 0 0;font:13px/1.5 ui-monospace,monospace;white-space:pre-wrap;word-break:break-word}
footer{color:var(--dim);font-size:13px;margin-top:32px}
"""


def render(ledger, laws):
    e = html.escape
    ctx = ledger["context"]
    rows = "".join(
        f"<dt>{e(label)}</dt><dd>{e(ctx[key])}</dd>"
        for key, label in (("primary_task", "Primary task"), ("form_factor", "Form factor"), ("constraints", "Constraints"))
        if text(ctx.get(key))
    )
    cards = []
    for d in ledger["decisions"]:
        law = laws[d["law"]]
        if d["status"] == "applied":
            detail = f"<p class='cite'>{e(d['file'])}:{d['line']}</p><pre>{e(d['_source'])}</pre>"
        else:
            detail = f"<p><strong>Not applied:</strong> {e(d['reason'])}</p>"
        cards.append(
            f"<article><header><h2>{e(law['name'])}</h2><span class='badge {d['status']}'>{d['status']}</span></header>"
            f"<blockquote>{e(law['definition'])}</blockquote><p>{e(d['decision'])}</p>{detail}</article>"
        )
    applied = sum(d["status"] == "applied" for d in ledger["decisions"])
    deviated = len(ledger["decisions"]) - applied
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        f"<title>UX ledger: {e(ledger['title'])}</title><style>{CSS}</style></head><body><main>"
        f"<h1>UX ledger: {e(ledger['title'])}</h1><dl>{rows}</dl>"
        f"<p class='summary'>{applied} applied · {deviated} deviated</p>{''.join(cards)}"
        "<footer>Law names and definitions: lawsofux.com. Cited lines are read from the source files at build time.</footer>"
        "</main></body></html>"
    ), applied, deviated


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ledger")
    ap.add_argument("-o", "--output", required=True)
    ap.add_argument("--root", default=".")
    ap.add_argument("--open", action="store_true")
    args = ap.parse_args()
    try:
        ledger = json.loads(Path(args.ledger).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as err:
        print(f"error: cannot read {args.ledger}: {err}", file=sys.stderr)
        return 2
    if not isinstance(ledger, dict):
        print("error: the ledger must be a JSON object", file=sys.stderr)
        return 2
    laws = load_laws()
    errors = validate(ledger, laws, Path(args.root).resolve())
    if errors:
        for err in errors:
            print(f"error: {err}", file=sys.stderr)
        print(f"{len(errors)} error(s). Fix the ledger and rerun.", file=sys.stderr)
        return 1
    page, applied, deviated = render(ledger, laws)
    out = Path(args.output).resolve()
    out.write_text(page, encoding="utf-8")
    print(f"wrote {out} ({applied} applied, {deviated} deviated)")
    if args.open:
        webbrowser.open(out.as_uri())
    return 0


if __name__ == "__main__":
    sys.exit(main())
