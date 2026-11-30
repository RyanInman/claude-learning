#!/usr/bin/env python3
"""Validate a tasks.json task graph and build the flowchart app from it.

Usage:
    python3 build_map.py <tasks.json> [-o <out.html>] [--check]

Writes <out.html> (default: index.html beside tasks.json). Prints a one-screen
summary to stdout. On invalid input, prints every error to stderr and exits 1
without writing anything. --check validates and summarizes without writing.
Standard library only.
"""
import argparse
import json
import re
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "template.html"
BEGIN, END = "// BEGIN TASK_DATA", "// END TASK_DATA"
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
KINDS = ("task", "question")
OODA = ("observe", "orient", "decide", "act")
STRING_FIELDS = ("description", "doneWhen", "evidence")


def validate(data):
    """Return (errors, warnings) for the parsed tasks.json object."""
    errors, warnings = [], []
    if not isinstance(data, dict):
        return ["Top level must be an object with id, title, source, phases, tasks."], warnings
    if not isinstance(data.get("id"), str) or not ID_RE.match(data["id"]):
        errors.append('Top-level "id" must be a kebab-case slug, e.g. "q3-roadmap".')
    if not isinstance(data.get("title"), str) or not data["title"].strip():
        errors.append('Top-level "title" must be a non-empty string.')
    phase_order = {}
    phases = data.get("phases")
    if not isinstance(phases, list) or not phases:
        errors.append('Top-level "phases" must be a non-empty array of {"id", "title"} objects, in order.')
    else:
        for i, ph in enumerate(phases):
            pid = ph.get("id") if isinstance(ph, dict) else None
            if not isinstance(pid, str) or not ID_RE.match(pid):
                errors.append(f'phases[{i}]: "id" must be a kebab-case slug, got {pid!r}.')
            elif pid in phase_order:
                errors.append(f'phases[{i}]: duplicate phase id "{pid}".')
            else:
                phase_order[pid] = i
            if not isinstance(ph, dict) or not isinstance(ph.get("title"), str) or not ph["title"].strip():
                errors.append(f'phases[{i}]: "title" must be a non-empty string.')
    tasks = data.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        errors.append('Top-level "tasks" must be a non-empty array.')
        return errors, warnings

    ids = {}
    for i, t in enumerate(tasks):
        where = f"tasks[{i}]"
        if not isinstance(t, dict):
            errors.append(f"{where}: must be an object.")
            continue
        tid = t.get("id")
        if not isinstance(tid, str) or not ID_RE.match(tid):
            errors.append(f'{where}: "id" must be a kebab-case slug, got {tid!r}.')
            continue
        where = f'task "{tid}"'
        if tid in ids:
            errors.append(f"{where}: duplicate id (also tasks[{ids[tid]}]).")
        ids.setdefault(tid, i)
        if not isinstance(t.get("title"), str) or not t["title"].strip():
            errors.append(f'{where}: "title" must be a non-empty string.')
        if t.get("kind") not in KINDS:
            errors.append(f'{where}: "kind" must be one of {KINDS}, got {t.get("kind")!r}.')
        if t.get("ooda") not in OODA:
            errors.append(f'{where}: "ooda" must be one of {OODA}, got {t.get("ooda")!r}.')
        if phase_order and t.get("phase") not in phase_order:
            errors.append(f'{where}: "phase" must be a phase id ({", ".join(phase_order)}), got {t.get("phase")!r}.')
        if t.get("owner") is not None and not isinstance(t.get("owner"), str):
            errors.append(f'{where}: "owner" must be a string or null.')
        for f in STRING_FIELDS:
            if not isinstance(t.get(f, ""), str):
                errors.append(f'{where}: "{f}" must be a string.')
        req = t.get("requires")
        if not isinstance(req, list) or not all(isinstance(r, str) for r in req):
            errors.append(f'{where}: "requires" must be an array of task ids (use [] for none).')

    graph = {}
    for t in tasks:
        if not isinstance(t, dict) or t.get("id") not in ids or not isinstance(t.get("requires"), list):
            continue
        tid = t["id"]
        graph[tid] = []
        for r in t["requires"]:
            if r == tid:
                errors.append(f'task "{tid}": requires itself.')
            elif r not in ids:
                errors.append(f'task "{tid}": requires unknown id "{r}". Known ids: {", ".join(sorted(ids))}')
            else:
                graph[tid].append(r)
                # Phases run left to right, so a prerequisite in a later phase would point backward.
                a, b = phase_order.get(t.get("phase")), phase_order.get(tasks[ids[r]].get("phase"))
                if a is not None and b is not None and b > a:
                    errors.append(
                        f'task "{tid}" (phase "{t["phase"]}") requires "{r}" in the later phase '
                        f'"{tasks[ids[r]]["phase"]}". Move "{r}" to "{t["phase"]}" or earlier, or move "{tid}" later.')

    # Cycle detection: a cycle means no task in it can ever start.
    state = {}

    def visit(node, path):
        state[node] = 1
        for r in graph.get(node, []):
            if state.get(r) == 1:
                loop = path[path.index(r):] + [r] if r in path else [node, r]
                errors.append("Dependency cycle: " + " -> ".join(loop) + ". Remove one of these links.")
            elif r not in state:
                visit(r, path + [r])
        state[node] = 2

    for tid in graph:
        if tid not in state:
            visit(tid, [tid])

    if not errors:
        for pid in phase_order:
            if not any(t["phase"] == pid for t in tasks):
                warnings.append(f'phase "{pid}" has no items. Drop it or assign items to it.')
        needed = {r for reqs in graph.values() for r in reqs}
        for t in tasks:
            if t["kind"] == "question" and t["id"] not in needed:
                warnings.append(f'question "{t["id"]}" blocks nothing. Add it to the "requires" of each task it gates, or drop it.')
            if not t.get("evidence"):
                warnings.append(f'task "{t["id"]}" has no evidence quote.')
    return errors, warnings


def summarize(data):
    tasks = data["tasks"]
    owners = sorted({t["owner"] for t in tasks if t.get("owner")})
    lines = [
        f'{len(tasks)} items: {sum(t["kind"] == "task" for t in tasks)} tasks, '
        f'{sum(t["kind"] == "question" for t in tasks)} questions',
        f'{sum(not t["requires"] for t in tasks)} startable now, '
        f'{sum(bool(t["requires"]) for t in tasks)} blocked by prerequisites',
        "phases: " + ", ".join(f'{p["title"]}={sum(t["phase"] == p["id"] for t in tasks)}' for p in data["phases"]),
        "ooda: " + ", ".join(f'{p}={sum(t["ooda"] == p for t in tasks)}' for p in OODA),
        f'owners ({len(owners)}): {", ".join(owners) or "none named"}; '
        f'{sum(not t.get("owner") for t in tasks)} unassigned',
    ]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("tasks_json", type=Path)
    ap.add_argument("-o", "--output", type=Path, help="output HTML path (default: index.html beside tasks.json)")
    ap.add_argument("--check", action="store_true", help="validate and summarize only; write nothing")
    args = ap.parse_args()

    try:
        data = json.loads(args.tasks_json.read_text(encoding="utf-8"))
    except OSError as e:
        sys.exit(f"Cannot read {args.tasks_json}: {e}")
    except json.JSONDecodeError as e:
        sys.exit(f"{args.tasks_json} is not valid JSON: {e}")

    errors, warnings = validate(data)
    if errors:
        print(f"INVALID: {len(errors)} error(s). Fix tasks.json and rerun.", file=sys.stderr)
        for e in errors:
            print("  - " + e, file=sys.stderr)
        sys.exit(1)

    print(summarize(data))
    for w in warnings:
        print("WARNING: " + w)
    if args.check:
        return

    template = TEMPLATE.read_text(encoding="utf-8")
    start, end = template.index(BEGIN) + len(BEGIN), template.index(END)
    # "</" must not appear raw inside a <script> block, or "</script>" in a task ends the script.
    payload = json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")
    out = args.output or args.tasks_json.with_name("index.html")
    out.write_text(template[:start] + "\n" + payload + "\n" + template[end:], encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
