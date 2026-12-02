#!/usr/bin/env python3
"""Render a UI/UX review JSON into an HTML page.

  build_review.py review.json -o options.html

One page per round. It shows the context and scorecard, the component
inventory (what each control on the screen does, with a confidence level),
then one section per raised item: score, evidence, and 2-3 option cards side
by side (live HTML previews in sandboxed iframes) followed by a "Change
nothing" card. A dock on the right renders live_preview_html (the whole
screen) with one data-i<id>="<key>" attribute per item on its <body>
("-" = Change nothing), repainted on each pick, plus the reviewed screenshot
and a list of picks. Every preview has an Expand button that animates it into a
near full screen modal with a zoom control; X, Esc, or a backdrop click closes it.

"Save" builds final-design.html in the browser (options-2.html ->
final-design-2.html) and POSTs it to serve.py, which writes it next to the
page. The final design shows live_preview_html with the picks applied, the
reviewed screenshot, and a "What changed" table; <meta name="selections">
holds the short form ("1B, 2A, 3-"). Reopening the options page restores the
picks from that tag.

Input schema: see references/review-schema.md in the skill folder.
Stdlib only. Exit 0 on success, 1 on bad input, 2 on a missing file.
"""
import argparse
import base64
import html
import json
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
PRINCIPLES_FILE = SKILL_DIR / "references" / "principles.md"
CONFIDENCE = {"stated", "inferred", "unknown"}
LIVE_REF = re.compile(r"data-i(\d+)\s*=\s*[\"']?([A-Z]|-)")
IMAGE_MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
              ".webp": "image/webp", ".gif": "image/gif"}


def load_principles():
    """Map principle ID -> name by parsing the bullets in principles.md."""
    names = {}
    if not PRINCIPLES_FILE.exists():
        return names
    for line in PRINCIPLES_FILE.read_text(encoding="utf-8").splitlines():
        m = re.match(r"- \*\*([A-Z]+\d+) ([^.]+)\.\*\*", line)
        if m:
            names[m.group(1)] = m.group(2)
    return names


def esc(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def inline_image(path, base):
    p = Path(path)
    if not p.is_absolute():
        p = base / p
    if not p.exists():
        print(f"warning: screenshot not found: {p}", file=sys.stderr)
        return ""
    mime = IMAGE_MIME.get(p.suffix.lower())
    if not mime:
        print(f"warning: unsupported image type: {p.suffix}", file=sys.stderr)
        return ""
    data = base64.b64encode(p.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{data}"


def validate(review):
    errors = []
    ctx = review.get("context")
    if not isinstance(ctx, dict) or not ctx.get("form_factor") or not ctx.get("real_world_use"):
        errors.append("'context' must be an object with 'form_factor' and 'real_world_use' (see references/review-schema.md)")
    comps = review.get("components")
    names = set()
    if not isinstance(comps, list) or not comps:
        errors.append("'components' must be a non-empty list: one entry per component with name, does, confidence (see references/review-schema.md)")
    else:
        for c in comps:
            for key in ("name", "does", "confidence"):
                if not c.get(key):
                    errors.append(f"component {c.get('name')!r}: missing '{key}'")
            if c.get("confidence") not in CONFIDENCE:
                errors.append(f"component {c.get('name')!r}: 'confidence' must be one of {sorted(CONFIDENCE)}")
            if c.get("name") in names:
                errors.append(f"component {c.get('name')!r}: duplicate name")
            names.add(c.get("name"))
    if not isinstance(review.get("items"), list) or not review["items"]:
        errors.append("'items' must be a non-empty list")
        return errors
    for it in review["items"]:
        iid = it.get("id")
        if not isinstance(iid, int):
            errors.append(f"item {it!r}: 'id' must be an int")
            continue
        for key in ("category", "evidence"):
            if not it.get(key):
                errors.append(f"item {iid}: missing '{key}'")
        if not isinstance(it.get("score"), int) or not 0 <= it["score"] <= 5:
            errors.append(f"item {iid}: 'score' must be an int 0-5")
        opts = it.get("options") or []
        if not 2 <= len(opts) <= 3:
            errors.append(f"item {iid}: needs 2-3 options, has {len(opts)}")
        rec = [o for o in opts if o.get("recommended")]
        if len(rec) != 1:
            errors.append(f"item {iid}: exactly one option must be recommended (has {len(rec)})")
        for o in opts:
            for key in ("key", "title", "change", "reasoning", "preview_html", "projected"):
                if o.get(key) in (None, ""):
                    errors.append(f"item {iid} option {o.get('key')}: missing '{key}'")
            if not o.get("principles"):
                errors.append(f"item {iid} option {o.get('key')}: cite at least one principle ID")
            if o.get("recommended") and not o.get("why_recommended"):
                errors.append(f"item {iid} option {o.get('key')}: recommended option needs 'why_recommended'")
            for a in o.get("affects") or []:
                if a not in names:
                    errors.append(f"item {iid} option {o.get('key')}: 'affects' names unknown component {a!r}; inventory has {sorted(names)}")
    live = review.get("live_preview_html")
    if not isinstance(live, str) or not live.strip():
        errors.append("'live_preview_html' must be a non-empty string: the whole screen with every pick applied (see references/review-schema.md)")
        return errors
    refs = live_refs(live)
    if not refs:
        errors.append("live_preview_html: no rule reads a pick. Write rules such as [data-i1=\"B\"] .lv-help{color:#5f6368}")
    keys_by_id = {it["id"]: {o.get("key") for o in it.get("options") or []} | {"-"}
                  for it in review["items"] if isinstance(it.get("id"), int)}
    for n, key in refs:
        if n not in keys_by_id:
            errors.append(f"live_preview_html: data-i{n} names item {n}, which does not exist; items are {sorted(keys_by_id)}")
        elif key not in keys_by_id[n]:
            errors.append(f"live_preview_html: data-i{n}=\"{key}\" names an option item {n} does not have; it has {sorted(keys_by_id[n])}")
    return errors


def live_refs(live):
    """Sorted (item id, key) pairs the live preview's rules read; key '-' is Change nothing."""
    return sorted({(int(n), k) for n, k in LIVE_REF.findall(live)})


CSS = """
:root{--bg:#fafaf9;--card:#fff;--ink:#1c1917;--dim:#57534e;--line:#d6d3d1;--accent:#1d4ed8;--accentbg:#dbeafe;
--good:#166534;--goodbg:#dcfce7;--warn:#92400e;--warnbg:#fef3c7;--bad:#b91c1c;--badbg:#fee2e2;--chip:#f5f5f4}
@media (prefers-color-scheme:dark){:root{--bg:#1c1917;--card:#292524;--ink:#fafaf9;--dim:#a8a29e;--line:#44403c;--accent:#93c5fd;--accentbg:#1e3a8a;
--good:#86efac;--goodbg:#14532d;--warn:#fcd34d;--warnbg:#78350f;--bad:#fca5a5;--badbg:#7f1d1d;--chip:#3a3532}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
body.has-dock{padding-right:448px}
main{max-width:1200px;margin:0 auto;padding:32px 16px 48px}
h1{font-size:28px;line-height:1.2;margin:0 0 8px}
h2{font-size:20px;line-height:1.3;margin:0}
h3{font-size:16px;margin:0}
p{margin:0}
.intro{color:var(--dim);margin:0 0 24px;max-width:70ch}
.top{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:16px;margin:0 0 24px;align-items:start}
.panel{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:16px}
.panel h2{font-size:15px;margin:0 0 8px}
details.panel>summary{cursor:pointer;list-style:none}
details.panel>summary::-webkit-details-marker{display:none}
details.panel>summary h2{display:inline;margin:0}
.hint{font-size:13px;color:var(--dim);margin-left:8px}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--dim);font-weight:600}
.comp{margin-top:12px}.comp td:first-child{font-weight:600}
.region{font-weight:400;color:var(--dim);font-size:13px}
.badge{display:inline-block;min-width:34px;text-align:center;padding:1px 8px;border-radius:999px;font-weight:700;font-size:13px}
.s0,.s1{color:var(--bad);background:var(--badbg)}.s2,.s3{color:var(--warn);background:var(--warnbg)}.s4,.s5{color:var(--good);background:var(--goodbg)}.sna{color:var(--dim);background:var(--chip)}
.conf{display:inline-block;font-size:12px;font-weight:700;border-radius:999px;padding:1px 8px}
.conf.stated{color:var(--good);background:var(--goodbg)}.conf.inferred{color:var(--warn);background:var(--warnbg)}.conf.unknown{color:var(--bad);background:var(--badbg)}
section.item{margin:0 0 40px;scroll-margin-top:16px}
.item-h{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.evidence{color:var(--dim);font-size:14px;margin:4px 0 12px;max-width:90ch}
.options{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:12px}
.opt{position:relative;display:flex;flex-direction:column;gap:8px;background:var(--card);border:2px solid var(--line);border-radius:8px;padding:12px;font-size:14px}
label.opt{cursor:pointer}
.opt:has(input:checked){border-color:var(--accent);box-shadow:0 0 0 2px var(--accentbg)}
.opt:has(input:focus-visible){outline:3px solid var(--accent);outline-offset:2px}
.opt.keep{border-style:dashed}
.head{display:flex;gap:8px;align-items:center;font-weight:600;font-size:15px}
.head input{width:18px;height:18px;margin:0;flex:none;accent-color:var(--accent)}
.rec{position:absolute;top:-11px;right:10px;font-size:12px;font-weight:600;padding:1px 8px;border-radius:999px;color:var(--good);background:var(--goodbg);white-space:nowrap}
.dim{color:var(--dim)}
.why b{color:var(--accent)}
.meta{font-size:13px;color:var(--dim);margin-top:auto}
.chips{display:flex;gap:4px;flex-wrap:wrap}
.chip{background:var(--chip);border-radius:6px;padding:1px 6px;font-size:12px}
iframe{width:100%;height:220px;border:1px solid var(--line);border-radius:4px;background:#fff;display:block}
.opt iframe{pointer-events:none}
.pv{position:relative}
.expand{position:absolute;top:6px;right:6px;min-height:0;padding:3px 8px;font-size:12px;font-weight:600;border-radius:6px;background:var(--card);color:var(--ink);border:1px solid var(--line);opacity:.85}
.expand:hover{opacity:1}
.shot{max-width:100%;max-height:70vh;object-fit:contain;display:block;margin:0 auto;border:1px solid var(--line);border-radius:4px}
.dock{position:fixed;top:0;right:0;bottom:0;width:448px;display:flex;flex-direction:column;background:var(--card);border-left:1px solid var(--line)}
.dock-scroll{flex:1;overflow-y:auto;padding:16px}
.dock h2{font-size:15px;margin:0 0 8px}
.dock details{margin:0 0 16px}
.dock summary{cursor:pointer;font-weight:600;font-size:15px;margin:0 0 8px}
.pick{border-radius:6px;padding:4px 6px;margin:0 -6px}
.pick.flash{background:var(--accentbg)}
.pick-h{display:flex;gap:8px;align-items:baseline;font-size:14px;margin:0 0 6px}
.pick-h a{color:var(--ink);text-decoration:none;font-weight:600}.pick-h a:hover{text-decoration:underline}
.pick-h .proj{margin-left:auto;color:var(--dim);font-size:13px;white-space:nowrap}
#live{height:480px}
.pick-h{margin:0 0 4px}
.bar{padding:12px 16px;border-top:1px solid var(--line);display:flex;gap:8px 12px;align-items:center;flex-wrap:wrap}
#status{font-size:13px;color:var(--dim);flex-basis:100%}
#status.ok{color:var(--good)}#status.err{color:var(--bad)}
button{font:600 15px system-ui,sans-serif;min-height:40px;padding:0 16px;border:0;border-radius:8px;background:var(--accent);color:var(--bg);cursor:pointer}
button:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
dialog{width:94vw;height:94vh;max-width:none;max-height:none;margin:auto;padding:0;border:1px solid var(--line);border-radius:12px;overflow:hidden;
background:var(--bg);color:var(--ink);box-shadow:0 24px 64px rgba(0,0,0,.35);transform-origin:0 0}
dialog::backdrop{background:rgba(0,0,0,.55)}
dialog[open]{display:flex;flex-direction:column}
.zbar{display:flex;gap:16px;align-items:center;padding:8px 8px 8px 16px;border-bottom:1px solid var(--line);background:var(--card)}
.zx{width:36px;height:36px;min-height:0;padding:0;display:grid;place-items:center;border-radius:999px;background:transparent;color:var(--ink)}
.zx:hover{background:var(--chip)}
.zbar h3{flex:1}
.zbar select{font:inherit;padding:4px 6px;border-radius:6px;border:1px solid var(--line);background:var(--card);color:var(--ink)}
.ghost{background:var(--chip);color:var(--ink)}
#zframe{flex:1;height:auto;border:0;border-radius:0}
@media (max-width:1100px){body.has-dock{padding-right:0}.dock{position:static;width:auto;border-left:0;border-top:1px solid var(--line)}.dock-scroll{overflow:visible}.bar{position:sticky;bottom:0;background:var(--card)}}
@media (max-width:760px){.options{grid-auto-flow:row;grid-auto-columns:auto}h1{font-size:24px}}
"""

EXPAND_JS = """
const dlg=document.getElementById('zoom'),zf=document.getElementById('zframe'),zs=document.getElementById('zsel'),zt=document.getElementById('ztitle');
const calm=matchMedia('(prefers-reduced-motion: reduce)');
let cur='',src=null,closing=false;
function showZoom(){zf.setAttribute('srcdoc','<body style="margin:0"><div style="zoom:'+(zs.value/100)+';width:'+(10000/zs.value)+'%">'+cur+'</div></body>');}
function frames(){
  const r=src&&src.isConnected?src.getBoundingClientRect():null,d=dlg.getBoundingClientRect();
  const from=r&&r.width?{transform:'translate('+(r.left-d.left)+'px,'+(r.top-d.top)+'px) scale('+(r.width/d.width)+','+(r.height/d.height)+')',opacity:.3}:{transform:'scale(.96)',opacity:0};
  return [from,{transform:'none',opacity:1}];
}
function fadeBackdrop(show,ms){try{dlg.animate({opacity:show?[0,1]:[1,0]},{duration:ms,pseudoElement:'::backdrop',fill:'forwards'});}catch(e){}}
function openZoom(){dlg.showModal();if(calm.matches)return;dlg.animate(frames(),{duration:280,easing:'cubic-bezier(.2,.8,.2,1)'});fadeBackdrop(true,280);}
function closeZoom(){
  if(!dlg.open||closing)return;
  if(calm.matches){dlg.close();return;}
  closing=true;const a=dlg.animate(frames().reverse(),{duration:200,easing:'cubic-bezier(.4,0,1,1)',fill:'forwards'});fadeBackdrop(false,200);
  a.onfinish=()=>{dlg.close();dlg.getAnimations({subtree:true}).forEach(x=>x.cancel());closing=false;};
}
document.addEventListener('click',e=>{const b=e.target.closest('.expand');if(!b)return;e.preventDefault();e.stopPropagation();
  const f=b.parentElement.querySelector('iframe,img');src=f;
  if(f.tagName==='IMG'){cur='<img src="'+f.getAttribute('src')+'" style="max-width:100%;display:block">';zt.textContent=f.alt;}else{cur=f.getAttribute('srcdoc');zt.textContent=f.title;}
  showZoom();openZoom();});
dlg.addEventListener('cancel',e=>{e.preventDefault();closeZoom();});
dlg.addEventListener('click',e=>{if(e.target===dlg)closeZoom();});
zf.addEventListener('load',()=>{try{zf.contentDocument.addEventListener('keydown',e=>{if(e.key==='Escape')closeZoom();});}catch(e){}});
document.getElementById('zclose').addEventListener('click',closeZoom);
zs.addEventListener('change',showZoom);
dlg.addEventListener('close',()=>{zf.removeAttribute('srcdoc');if(src&&src.isConnected)src.closest('.pv').querySelector('.expand').focus({preventScroll:true});});
const live=document.getElementById('live');
function fitLive(){try{live.style.height=Math.min(Math.max(live.contentDocument.body.offsetHeight+2,200),900)+'px';}catch(e){}}
if(live){live.addEventListener('load',fitLive);if(live.contentDocument&&live.contentDocument.readyState==='complete')fitLive();}
"""

FINAL_CSS = """
:root{--bg:#fafaf9;--card:#fff;--ink:#1c1917;--dim:#57534e;--line:#d6d3d1}
@media (prefers-color-scheme:dark){:root{--bg:#1c1917;--card:#292524;--ink:#fafaf9;--dim:#a8a29e;--line:#44403c}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
main{max-width:1200px;margin:0 auto;padding:32px 16px}h1{font-size:28px;margin:0 0 4px}h2{font-size:18px;margin:0 0 8px}
section,details{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:16px;margin:16px 0}
summary{cursor:pointer;font-weight:600}.dim{color:var(--dim);font-size:14px}
iframe{width:100%;min-height:200px;border:1px solid var(--line);border-radius:4px;background:#fff;display:block}
img{max-width:100%;display:block;margin-top:8px;border:1px solid var(--line);border-radius:4px}
table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;padding:8px;border-bottom:1px solid var(--line);vertical-align:top}th{color:var(--dim)}
"""

DIALOG = """<dialog id="zoom"><div class="zbar"><h3 id="ztitle"></h3><label>Zoom <select id="zsel"><option value="100">100%</option><option value="150" selected>150%</option><option value="200">200%</option><option value="300">300%</option></select></label><button id="zclose" type="button" class="zx" aria-label="Close" title="Close (Esc)"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.25" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div><iframe sandbox="allow-same-origin" id="zframe" title="Expanded preview"></iframe></dialog>"""

JS = """
const items=[...document.querySelectorAll('section[data-item]')];
function sel(){return items.map(it=>{const c=it.querySelector('input:checked');return it.dataset.item+(c?c.value:'-');}).join(', ');}
function paint(it){
  const id=it.dataset.item,c=it.querySelector('input:checked'),node=document.getElementById('pick'+id);
  node.textContent='';
  const h=document.createElement('div');h.className='pick-h';
  const a=document.createElement('a');a.href='#item'+id;a.textContent=id+(c?c.value:'-')+' '+it.dataset.cat;
  const t=document.createElement('span');t.className='dim';t.textContent=c?c.dataset.title:'';
  const p=document.createElement('span');p.className='proj';p.textContent=it.dataset.score+'/5 \\u2192 '+(c?c.dataset.proj:it.dataset.score)+'/5';
  h.append(a,t,p);node.append(h);
}
function paintLive(){
  const attrs=items.map(it=>{const c=it.querySelector('input:checked');return 'data-i'+it.dataset.item+'="'+(c?c.value:'-')+'"';}).join(' ');
  live.setAttribute('srcdoc','<body style="margin:0" '+attrs+'>'+LIVE);
}
items.forEach(paint);paintLive();
document.addEventListener('change',e=>{const it=e.target.closest('section[data-item]');if(!it)return;paint(it);paintLive();
  const n=document.getElementById('pick'+it.dataset.item);n.classList.add('flash');setTimeout(()=>n.classList.remove('flash'),700);});
const st=document.getElementById('status'),file=document.querySelector('.bar').dataset.file;
const ea=x=>String(x??'').replace(/&/g,'&amp;').replace(/"/g,'&quot;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
function finalDesign(){
  const attrs=[],rows=[],s=sel(),shot=document.querySelector('img.shot');
  DATA.items.forEach(it=>{const c=document.querySelector('input[name="item'+it.id+'"]:checked'),k=c?c.value:'-',o=it.options[k];
    attrs.push('data-i'+it.id+'="'+k+'"');
    rows.push('<tr><td>'+it.id+k+'</td><td>'+ea(it.category)+'</td><td><b>'+ea(o?o.title:'Change nothing')+'</b><div class="dim">'+ea(o?o.change:'Kept as is.')+'</div>'
      +(o&&o.affects&&o.affects.length?'<div class="dim">Affects: '+ea(o.affects.join(', '))+'</div>':'')+'</td><td>'+ea(o?o.principles.join(', '):'')+'</td><td>'+it.score+' \\u2192 '+(o?o.projected:it.score)+'</td></tr>');});
  const after='<body style="margin:0" '+attrs.join(' ')+'>'+LIVE;
  return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
   +'<meta name="selections" content="'+s+'"><meta name="source" content="'+ea(location.pathname.split('/').pop())+'"><meta name="review" content="'+ea(DATA.review)+'">'
   +'<title>Final design: '+ea(DATA.subject)+'</title><style>'+FINAL_CSS+'</style></head><body><main>'
   +'<h1>Final design: '+ea(DATA.subject)+'</h1><p class="dim">Selections '+s+', saved '+new Date().toLocaleString()+' from '+ea(location.pathname.split('/').pop())+'. Form factor: '+ea(DATA.form_factor)+'.</p>'
   +'<section><h2>After</h2><iframe id="after" sandbox="allow-same-origin" title="Final design" srcdoc="'+ea(after)+'"></iframe></section>'
   +(shot?'<details><summary>Before: the reviewed screen</summary><img src="'+shot.getAttribute('src')+'" alt="Reviewed screen"></details>':'')
   +'<section><h2>What changed</h2><table><tr><th>Pick</th><th>Category</th><th>Change</th><th>Principles</th><th>Score</th></tr>'+rows.join('')+'</table></section>'
   +'</main><script>const f=document.getElementById("after");function fit(){try{f.style.height=Math.max(f.contentDocument.body.offsetHeight+2,200)+"px";}catch(e){}}f.addEventListener("load",fit);fit();<\\/script></body></html>';
}
document.getElementById('save').addEventListener('click',async()=>{const s=sel();st.className='';st.textContent='Saving\\u2026';
  try{const r=await fetch('/save?name='+encodeURIComponent(file),{method:'POST',body:finalDesign()});if(!r.ok)throw new Error(r.status);
    st.className='ok';st.innerHTML='Saved '+s+' as <a href="'+ea(file)+'" target="_blank">'+ea(file)+'</a>. Return to the terminal and say "saved".';}
  catch(e){st.className='err';st.textContent='Could not save: the page must be served by serve.py. Reopen it from the URL the terminal printed and try again.';}});
fetch(file,{cache:'no-store'}).then(r=>r.ok?r.text():null).then(t=>{if(!t)return;
  const m=new DOMParser().parseFromString(t,'text/html').querySelector('meta[name=selections]');if(!m)return;
  m.content.split(',').map(x=>x.trim()).forEach(tok=>{const g=/^(\\d+)([A-Z]|-)$/.exec(tok);if(!g)return;const i=document.querySelector('input[name="item'+g[1]+'"][value="'+g[2]+'"]');if(i)i.checked=true;});
  items.forEach(paint);paintLive();st.textContent='Restored saved picks from '+file+'.';}).catch(()=>{});
"""


def score_badge(score):
    if score is None:
        return '<span class="badge sna">n/a</span>'
    return f'<span class="badge s{score}">{score}/5</span>'


def chips(ids, names):
    return '<div class="chips">' + "".join(
        f'<span class="chip" title="{esc(names.get(i, ""))}">{esc(i)}{(" " + esc(names[i])) if i in names else ""}</span>'
        for i in ids) + "</div>"


def preview(srcdoc, title):
    return (f'<div class="pv"><iframe sandbox="" srcdoc="{esc(srcdoc)}" title="{esc(title)}" loading="lazy"></iframe>'
            f'<button type="button" class="expand">&#x2922; Expand</button></div>')


def option_card(item, opt, names):
    key = esc(opt["key"])
    rec = '<span class="rec">Recommended</span>' if opt.get("recommended") else ""
    radio = (f'<input type="radio" name="item{item["id"]}" value="{key}" data-title="{esc(opt["title"])}" '
             f'data-proj="{esc(opt["projected"])}"{" checked" if opt.get("recommended") else ""}>')
    why = f'<p class="why"><b>Why recommended:</b> {esc(opt.get("why_recommended"))}</p>' if opt.get("recommended") else ""
    aff = opt.get("affects") or []
    meta = f'Projected {esc(opt["projected"])}/5' + (" &middot; Affects: " + ", ".join(esc(a) for a in aff) if aff else "")
    return f"""<label class="opt">
<span class="head">{radio}{key}. {esc(opt["title"])}{rec}</span>
{preview(opt["preview_html"], f'Item {item["id"]} option {opt["key"]}: {opt["title"]}')}
<p>{esc(opt["change"])}</p>
<p class="dim">{esc(opt["reasoning"])}</p>
{why}
{chips(opt.get("principles", []), names)}
<p class="meta">{meta}</p>
</label>"""


def components_block(review):
    comps = review.get("components") or []
    if not comps:
        return ""
    rows = []
    for c in comps:
        conf = esc(c.get("confidence", "unknown"))
        detail = "".join(f'<div><span class="dim">{lbl}:</span> {esc(c[k])}</div>'
                         for k, lbl in (("triggers", "Triggers"), ("state", "State shown"), ("evidence", "Evidence")) if c.get(k))
        rows.append(f'<tr><td>{esc(c["name"])}<div class="region">{esc(c.get("region", ""))}</div></td>'
                    f'<td>{esc(c["does"])}{detail}</td><td><span class="conf {conf}">{conf}</span></td></tr>')
    return (f'<details class="panel" style="margin:0 0 32px"><summary><h2>Components and what they do</h2>'
            f'<span class="hint">{len(comps)} on screen. Options name the ones they change; correct a wrong guess before choosing.</span></summary>'
            f'<table class="comp"><tr><th>Component</th><th>Does</th><th>Confidence</th></tr>{"".join(rows)}</table></details>')


def keep_card(item):
    """The 'Change nothing' card, always rendered last so the real options lead."""
    radio = f'<input type="radio" name="item{item["id"]}" value="-" data-title="Change nothing" data-proj="{esc(item["score"])}">'
    cur = item.get("current_preview_html")
    body = preview(cur, f'Item {item["id"]}: current state') if cur else '<p class="dim">Current state as shown in the reviewed screen.</p>'
    return f"""<label class="opt keep">
<span class="head">{radio}&ndash; Change nothing<span class="rec" style="color:var(--dim);background:var(--chip)">Current</span></span>
{body}
<p class="dim">Keeps the current state and its score of {esc(item["score"])}/5.</p>
</label>"""


def item_block(item, names):
    cards = "".join(option_card(item, o, names) for o in item["options"]) + keep_card(item)
    return f"""<section class="item" id="item{item["id"]}" data-item="{item["id"]}" data-cat="{esc(item["category"])}" data-score="{esc(item["score"])}">
<div class="item-h"><h2>{item["id"]}. {esc(item["category"])}</h2>{score_badge(item["score"])}</div>
<p class="evidence">{esc(item["evidence"])}</p>
<div class="options">{cards}</div>
</section>"""


def summary_table(review):
    rows = []
    for it in review["items"]:
        rows.append(f'<tr><td>{it["id"]}</td><td><a href="#item{it["id"]}" style="color:inherit">{esc(it["category"])}</a></td><td>{score_badge(it["score"])}</td><td class="dim">Raised</td></tr>')
    for s in review.get("strengths", []):
        rows.append(f'<tr><td></td><td>{esc(s["category"])}</td><td>{score_badge(s.get("score"))}</td><td class="dim">{esc(s.get("evidence", ""))}</td></tr>')
    return f'<section class="panel"><h2>Scorecard</h2><table><tr><th>#</th><th>Category</th><th>Score</th><th>Status</th></tr>{"".join(rows)}</table></section>'


def context_block(review):
    ctx = review.get("context") or {}
    if not ctx:
        return ""
    labels = {"form_factor": "Form factor", "viewport": "Viewport", "real_world_use": "Real-world use", "analog": "Design analog"}
    cells = "".join(f'<tr><th>{lbl}</th><td>{esc(ctx[k])}</td></tr>' for k, lbl in labels.items() if ctx.get(k))
    return f'<section class="panel"><h2>Context</h2><table>{cells}</table></section>'


def page_data(review, review_name):
    """What the Save button needs per pick to write the final design: every option field except the preview HTML."""
    keep = ("title", "change", "reasoning", "principles", "projected", "affects")
    return {"subject": review.get("subject", "UI review"), "review": review_name,
            "form_factor": (review.get("context") or {}).get("form_factor", ""),
            "items": [{"id": it["id"], "category": it["category"], "score": it["score"],
                       "options": {o["key"]: {k: o.get(k) for k in keep} for o in it["options"]}}
                      for it in review["items"]]}


def script_json(obj):
    return json.dumps(obj).replace("</", "<\\/")


def render(review, base, review_name, design_file):
    names = load_principles()
    page_title = f'Design options: {review.get("subject", "UI review")}'
    shot = inline_image(review["screenshot"], base) if review.get("screenshot") else ""
    shot_img = (f'<div class="pv"><img class="shot" src="{shot}" alt="Reviewed screen">'
                f'<button type="button" class="expand">&#x2922; Expand</button></div>' if shot else "")
    intro = ("Each section is one weak category. The recommended option starts selected; the last card, Change nothing, keeps the current state. "
             "Pick one card per section. The live preview on the right shows the whole screen with every pick applied together, so you can see whether the picks fit. "
             "Expand opens any preview large; Esc closes it. Then click Save: it writes the final design with your picks and returns you to the terminal.")
    items = "".join(item_block(it, names) for it in review["items"])
    shown = ", ".join(str(n) for n in sorted({n for n, _ in live_refs(review["live_preview_html"])}))
    dock_shot = f'<details><summary>Reviewed screen <span class="hint">the original, for comparison</span></summary>{shot_img}</details>' if shot else ""
    picks = "".join(f'<div class="pick" id="pick{it["id"]}"></div>' for it in review["items"])
    dock = (f'<aside class="dock" aria-label="Preview"><div class="dock-scroll">'
            f'<details open><summary>Live preview <span class="hint">all picks applied; reads items {shown}</span></summary>'
            f'<div class="pv"><iframe id="live" sandbox="allow-same-origin" title="Live preview of the selected options"></iframe>'
            f'<button type="button" class="expand">&#x2922; Expand</button></div></details>'
            f'{dock_shot}<h2>Your picks</h2>{picks}</div>'
            f'<div class="bar" data-file="{esc(design_file)}">'
            f'<button id="save" type="button">Save</button>'
            f'<span id="status" role="status">Save writes {esc(design_file)}, the final design with these picks, next to this page.</span></div></aside>')
    data_js = f"const FINAL_CSS={script_json(FINAL_CSS)};const LIVE={script_json(review['live_preview_html'])};const DATA={script_json(page_data(review, review_name))};"
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(page_title)}</title><style>{CSS}</style></head>
<body class="has-dock"><main>
<h1>{esc(page_title)}</h1><p class="intro">{intro}</p>
<div class="top">{context_block(review)}{summary_table(review)}</div>
{components_block(review)}
{items}
</main>{dock}{DIALOG}<script>{data_js}{EXPAND_JS}{JS}</script></body></html>"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("review", help="path to review.json")
    ap.add_argument("-o", "--output", required=True, help="output .html path")
    ap.add_argument("--validate-only", action="store_true", help="check the JSON and exit")
    args = ap.parse_args()

    path = Path(args.review)
    if not path.exists():
        print(f"error: review file not found: {path}", file=sys.stderr)
        return 2
    try:
        review = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        print(f"error: invalid JSON in {path}: {e}", file=sys.stderr)
        return 1
    errors = validate(review)
    if errors:
        print("error: review.json failed validation:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    if args.validate_only:
        print(f"ok: {len(review['items'])} items, {sum(len(i['options']) for i in review['items'])} options")
        return 0

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    design_file = (re.sub(r"^options", "final-design", out.stem) if out.stem.startswith("options") else out.stem + "-final-design") + ".html"
    out.write_text(render(review, path.parent, path.name, design_file), encoding="utf-8")
    print(f"wrote options page: {out} ({out.stat().st_size // 1024} KB)")
    print(f"the page's Save button writes {out.parent / design_file}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
