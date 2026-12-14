#!/usr/bin/env python3
"""Builds the question-bank website.

Scans the repository for every PDF inside the term folders (L1-T1, L1-T2, L2-T1, ...),
copies them to _site/ and writes _site/index.html. Nothing else (.tex, images) is published.
A new term folder or a new PDF is picked up automatically; no change here is needed.

Optional settings: site/config.json (all keys are optional)
{
  "title": "CSE Term Final Question Bank",
  "subtitle": "BUET",
  "exclude": ["L2-T1/CT_Schedule.pdf"],             # PDFs that must not be published
  "names": {"L1-T1/OPamp.pdf": "Operational Amplifier"}   # nicer course names
}
"""
import json
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
TERM_RE = re.compile(r"^L(\d+)-T(\d+)$", re.I)

cfg = {}
cfg_path = ROOT / "site" / "config.json"
if cfg_path.exists():
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
TITLE = cfg.get("title", "CSE Term Final Question Bank")
SUBTITLE = cfg.get("subtitle", "BUET")
EXCLUDE = set(cfg.get("exclude", []))
NAMES = cfg.get("names", {})


def course_name(stem: str) -> str:
    base = re.sub(r"(_with_solve|_bookstyle|QBank|Sorted)",
                  "", stem, flags=re.I).strip("_ -")
    base = re.sub(r"(?<=[A-Za-z])(?=\d)", " ", base)
    if re.fullmatch(r"[A-Za-z]{2,5}( \d+)?", base):
        base = base.upper()
    return base or stem


def updated(path: Path) -> str:
    try:
        r = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(path.relative_to(ROOT))],
                           cwd=ROOT, capture_output=True, text=True, check=True)
        return r.stdout.strip()
    except Exception:
        return ""


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    terms = {}
    for d in sorted(ROOT.iterdir()):
        m = TERM_RE.match(d.name)
        if not (d.is_dir() and m):
            continue
        level, term = int(m.group(1)), int(m.group(2))
        courses = {}
        for pdf in sorted(d.glob("*.pdf")):
            rel = f"{d.name}/{pdf.name}"
            if rel in EXCLUDE:
                continue
            dest = OUT / d.name / pdf.name
            dest.parent.mkdir(exist_ok=True)
            shutil.copy2(pdf, dest)
            low = pdf.stem.lower()
            book = low.endswith("_bookstyle")             # the "Book style" edition of the same bank
            core = low[:-len("_bookstyle")] if book else low
            solved = core.endswith("_with_solve")
            base_rel = f"{d.name}/{re.sub(r'(_with_solve|_bookstyle)', '', pdf.stem, flags=re.I)}.pdf"
            name = NAMES.get(rel) or NAMES.get(base_rel) or course_name(pdf.stem)
            c = courses.setdefault(name, {"name": name, "files": []})
            if book:
                label = "With solutions" if solved else "Questions"
            elif solved:
                label = "With solutions"
            else:
                label = "Questions" if core.endswith("qbank") else pdf.stem
            if any(f["label"] == label and f["book"] == book for f in c["files"]):
                # two files with the same role: show the file name
                label = pdf.stem
            c["files"].append({"label": label, "solved": solved, "book": book, "path": f"{d.name}/{pdf.name}",
                               "mb": round(pdf.stat().st_size / 1e6, 1), "updated": updated(pdf)})
        if courses:
            for c in courses.values():
                c["files"].sort(key=lambda f: (f["book"], f["solved"], f["label"]))
            terms[d.name] = {"id": d.name, "title": f"Level {level} · Term {term}", "order": level * 10 + term,
                             "courses": sorted(courses.values(), key=lambda c: c["name"])}
    data = {"title": TITLE, "subtitle": SUBTITLE, "terms": sorted(
        terms.values(), key=lambda t: t["order"])}
    (OUT / "manifest.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    (OUT / "index.html").write_text(PAGE.replace("__DATA__", json.dumps(data)).replace("__TITLE__", TITLE),
                                    encoding="utf-8")
    (OUT / ".nojekyll").write_text("")
    n = sum(len(c["files"]) for t in terms.values() for c in t["courses"])
    print(f"Site built: {len(terms)} terms, {n} PDFs -> {OUT}")


PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Spectral:wght@500;600&family=Public+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{--paper:#f7f9fb;--sheet:#ffffff;--ink:#14213d;--mute:#5b6577;--rule:#d9dfe8;--grid:rgba(42,77,143,.06);--blue:#2a4d8f;--red:#b3261e;--wash:#eef2f8;
 --serif:"Spectral",Georgia,"Times New Roman",serif;--sans:"Public Sans",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color-scheme:light}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--paper:#0e1420;--sheet:#141c2b;--ink:#e6eaf2;--mute:#93a0b5;--rule:#243047;--grid:rgba(143,179,240,.05);--blue:#8fb3f0;--red:#ef7d6f;--wash:#1a2436;color-scheme:dark}}
:root[data-theme=dark]{--paper:#0e1420;--sheet:#141c2b;--ink:#e6eaf2;--mute:#93a0b5;--rule:#243047;--grid:rgba(143,179,240,.05);--blue:#8fb3f0;--red:#ef7d6f;--wash:#1a2436;color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;color:var(--ink);font:16px/1.55 var(--sans);background-color:var(--paper);
 background-image:linear-gradient(var(--grid) 1px,transparent 1px),linear-gradient(90deg,var(--grid) 1px,transparent 1px);background-size:24px 24px}
a{color:inherit}button{font:inherit;color:inherit;cursor:pointer;background:none;border:0}
:focus-visible{outline:2px solid var(--blue);outline-offset:2px;border-radius:4px}
.wrap{max-width:960px;margin:auto;padding:0 20px}
header{padding:56px 0 28px;display:flex;justify-content:space-between;align-items:flex-start;gap:16px}
h1{font:600 clamp(2rem,5vw,3.1rem)/1.08 var(--serif);margin:0;letter-spacing:-.01em;max-width:16ch}
.sub{margin-top:12px;color:var(--mute);font-size:1.02rem}
#theme{width:40px;height:40px;border:1px solid var(--rule);border-radius:50%;background:var(--sheet);display:grid;place-items:center;flex:none}
#theme svg{width:18px;height:18px}
.bar{position:sticky;top:0;z-index:3;background:var(--paper);border-bottom:1px solid var(--rule);padding:12px 0 0}
.search{position:relative}
.search svg{position:absolute;left:14px;top:50%;translate:0 -50%;width:18px;height:18px;color:var(--mute)}
#q{width:100%;padding:12px 14px 12px 42px;border:1px solid var(--rule);border-radius:10px;background:var(--sheet);color:var(--ink);font:inherit}
#q:focus{outline:none;border-color:var(--blue);box-shadow:0 0 0 3px var(--wash)}
.tabs{display:flex;gap:22px;overflow-x:auto;margin-top:6px;scrollbar-width:none}
.tab{padding:10px 0;color:var(--mute);border-bottom:2px solid transparent;white-space:nowrap;font-weight:500}
.tab:hover{color:var(--ink)}
.tab[aria-pressed=true]{color:var(--ink);border-bottom-color:var(--red)}
section{margin-top:40px}
.th{display:flex;align-items:baseline;justify-content:space-between;gap:12px;margin-bottom:6px}
h2{font:600 1.45rem/1.2 var(--serif);margin:0}
.count{color:var(--mute);font-size:.88rem}
.sheet{background:var(--sheet);border:1px solid var(--rule);border-radius:14px;padding:0 22px}
.course{display:grid;grid-template-columns:7.5rem minmax(0,1fr);gap:10px 24px;padding:18px 0;border-top:1px solid var(--rule);align-items:center}
.course:first-child{border-top:0}
h3{font:500 1.15rem/1.3 var(--serif);margin:0}
.files{display:flex;flex-wrap:wrap;gap:8px;justify-content:flex-start}
.file{display:flex;align-items:stretch;border:1px solid var(--rule);border-radius:9px;overflow:hidden}
.file a{text-decoration:none}
.open{padding:6px 12px;display:flex;flex-direction:column;line-height:1.25}
.open b{font-weight:600;font-size:.93rem}
.open small{color:var(--mute);font-size:.76rem;margin-top:2px}
.file.s .open b{color:var(--red)}
.open:hover{background:var(--wash)}
.dl{display:grid;place-items:center;width:38px;border-left:1px solid var(--rule);color:var(--mute)}
.dl:hover{color:var(--blue);background:var(--wash)}
.dl svg{width:16px;height:16px}
.ed{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:12px}
.ed button{border:1px solid var(--rule);background:var(--sheet);border-radius:12px;padding:12px 14px;text-align:left;line-height:1.3}
.ed button b{display:block;font:600 1.05rem var(--serif)}
.ed button small{color:var(--mute);font-size:.8rem}
.ed button[aria-pressed=true]{border-color:var(--blue);box-shadow:0 0 0 2px var(--wash);background:var(--wash)}
.ed button[aria-pressed=true] b{color:var(--blue)}
@media (max-width:520px){.ed button small{display:none}}
.empty{color:var(--mute);padding:60px 0;text-align:center}
footer{color:var(--mute);font-size:.85rem;padding:48px 0 40px}
@media (max-width:640px){header{padding-top:36px}.sheet{padding:0 16px}.course{grid-template-columns:1fr}.files{justify-content:flex-start}}
@media (prefers-reduced-motion:no-preference){.open,.dl,.tab{transition:background .15s,color .15s,border-color .15s}}
</style></head><body>
<div class="wrap">
<header><div><h1 id="t"></h1><div class="sub" id="s"></div></div>
<button id="theme" aria-label="Switch light or dark mode"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg></button></header>
<div class="bar"><div class="ed" id="ed" role="group" aria-label="Edition"></div><div class="search"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>
<input id="q" type="search" placeholder="Search a course, e.g. CSE 101 or math" autocomplete="off" aria-label="Search courses"></div>
<nav class="tabs" id="tabs" aria-label="Filter by term"></nav></div>
<main id="list"></main>
<footer>PDFs are compiled from LaTeX. This list updates after every commit.</footer>
</div>
<script>
const D=__DATA__;let term="all",q="",ed=(location.hash==="#book"?"book":"qb");
const ED=[["qb","Question Bank","Questions grouped by topic, with or without solutions"],["book","Book Style","Textbook layout, chapter by chapter, with or without solutions"]];
const has=(f)=>f.book===(ed==="book");
const termFiles=t=>t.courses.reduce((a,c)=>a+c.files.filter(has).length,0);
const DL='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 4v11m-5-5 5 5 5-5M5 20h14"/></svg>';
document.getElementById("t").textContent=D.title;
function sub(){const cs=D.terms.reduce((a,t)=>a+t.courses.filter(c=>c.files.some(has)).length,0),fs=D.terms.reduce((a,t)=>a+termFiles(t),0);
 document.getElementById("s").textContent=D.subtitle+", "+cs+" courses, "+fs+" PDFs"}
const tabs=document.getElementById("tabs"),list=document.getElementById("list");
function el(t,c,x){const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
function drawEd(){const box=document.getElementById("ed");box.textContent="";ED.forEach(([id,l,d])=>{const b=el("button");b.append(el("b",null,l),el("small",null,d));
 b.setAttribute("aria-pressed",String(ed===id));b.onclick=()=>{ed=id;history.replaceState(null,"",id==="book"?"#book":location.pathname+location.search);
  if(term!=="all"&&!D.terms.some(t=>t.id===term&&termFiles(t)))term="all";drawEd();drawTabs();draw();sub()};box.append(b)})}
function drawTabs(){tabs.textContent="";[["all","All terms"],...D.terms.filter(termFiles).map(t=>[t.id,t.title])].forEach(([id,l])=>{
 const b=el("button","tab",l);b.setAttribute("aria-pressed",String(term===id));b.onclick=()=>{term=id;drawTabs();draw()};tabs.append(b)})}
function draw(){list.textContent="";let any=false;
 D.terms.filter(t=>term==="all"||t.id===term).forEach(t=>{
  const cs=t.courses.filter(c=>c.files.some(has)&&(c.name+" "+t.title+" "+t.id).toLowerCase().includes(q));if(!cs.length)return;any=true;
  const sec=el("section"),hd=el("div","th");hd.append(el("h2",null,t.title),el("span","count",cs.length+(cs.length>1?" courses":" course")));
  const sh=el("div","sheet");
  cs.forEach(c=>{const row=el("div","course");row.append(el("h3",null,c.name));const fs=el("div","files");
   c.files.filter(has).forEach(f=>{const box=el("div","file"+(f.solved?" s":""));
    const a=el("a","open");a.href=f.path;a.target="_blank";a.rel="noopener";
    a.append(el("b",null,f.label),el("small",null,f.mb+" MB"+(f.updated?", updated "+f.updated:"")));
    const d=el("a","dl");d.href=f.path;d.setAttribute("download","");d.setAttribute("aria-label","Download "+c.name+" "+f.label+(f.book?" (book style)":""));d.innerHTML=DL;
    box.append(a,d);fs.append(box)});
   row.append(fs);sh.append(row)});
  sec.append(hd,sh);list.append(sec)});
 if(!any)list.append(el("div","empty",q?"No course matches \u201c"+q+"\u201d. Try a course code like CSE 205.":"Nothing here yet."))}
document.getElementById("q").oninput=e=>{q=e.target.value.trim().toLowerCase();draw()};
try{const s=localStorage.getItem("theme");if(s)document.documentElement.dataset.theme=s}catch(e){}
document.getElementById("theme").onclick=()=>{const dark=matchMedia("(prefers-color-scheme:dark)").matches;
 const cur=document.documentElement.dataset.theme||(dark?"dark":"light"),n=cur==="dark"?"light":"dark";
 document.documentElement.dataset.theme=n;try{localStorage.setItem("theme",n)}catch(e){}};
window.addEventListener("hashchange",()=>{const n=location.hash==="#book"?"book":"qb";if(n!==ed){ed=n;term="all";drawEd();drawTabs();draw();sub()}});
drawEd();drawTabs();draw();sub();
</script></body></html>
"""

if __name__ == "__main__":
    main()
