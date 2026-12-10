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
    base = re.sub(r"(_with_solve|QBank|Sorted)", "", stem, flags=re.I).strip("_ -")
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
            solved = pdf.stem.lower().endswith("_with_solve")
            name = NAMES.get(rel) or NAMES.get(f"{d.name}/{pdf.stem.replace('_with_solve', '')}.pdf") \
                or course_name(pdf.stem)
            c = courses.setdefault(name, {"name": name, "files": []})
            label = "With solutions" if solved else ("Questions" if pdf.stem.lower().endswith("qbank") else pdf.stem)
            if any(f["label"] == label for f in c["files"]):
                label = pdf.stem                      # two files with the same role: show the file name
            c["files"].append({"label": label, "solved": solved, "path": f"{d.name}/{pdf.name}",
                               "mb": round(pdf.stat().st_size / 1e6, 1), "updated": updated(pdf)})
        if courses:
            for c in courses.values():
                c["files"].sort(key=lambda f: (f["solved"], f["label"]))
            terms[d.name] = {"id": d.name, "title": f"Level {level} · Term {term}", "order": level * 10 + term,
                             "courses": sorted(courses.values(), key=lambda c: c["name"])}
    data = {"title": TITLE, "subtitle": SUBTITLE, "terms": sorted(terms.values(), key=lambda t: t["order"])}
    (OUT / "manifest.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    (OUT / "index.html").write_text(PAGE.replace("__DATA__", json.dumps(data)).replace("__TITLE__", TITLE),
                                    encoding="utf-8")
    (OUT / ".nojekyll").write_text("")
    n = sum(len(c["files"]) for t in terms.values() for c in t["courses"])
    print(f"Site built: {len(terms)} terms, {n} PDFs -> {OUT}")


PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>__TITLE__</title>
<style>
:root{--bg:#f6f7fb;--card:#fff;--ink:#1c2333;--mute:#667085;--line:#e3e6ee;--acc:#1f4e79;--acc2:#b45309;--chip:#eaf1f8}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#0f141c;--card:#171e29;--ink:#e8ecf3;--mute:#98a2b3;--line:#262f3d;--acc:#7fb2e5;--acc2:#f0a860;--chip:#1c2a3a}}
:root[data-theme=dark]{--bg:#0f141c;--card:#171e29;--ink:#e8ecf3;--mute:#98a2b3;--line:#262f3d;--acc:#7fb2e5;--acc2:#f0a860;--chip:#1c2a3a}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
header{padding:28px 16px 8px;max-width:1000px;margin:auto;display:flex;gap:12px;align-items:flex-start;justify-content:space-between}
h1{margin:0;font-size:1.6rem;line-height:1.2}.sub{color:var(--mute);margin-top:4px}
button{font:inherit;color:inherit;cursor:pointer}
#theme{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:6px 10px}
main{max-width:1000px;margin:auto;padding:8px 16px 48px}
.bar{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 18px;position:sticky;top:0;background:var(--bg);padding:8px 0;z-index:2}
#q{flex:1 1 220px;padding:10px 12px;border:1px solid var(--line);border-radius:10px;background:var(--card);color:var(--ink);font:inherit}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.chip{border:1px solid var(--line);background:var(--card);border-radius:999px;padding:6px 12px}
.chip[aria-pressed=true]{background:var(--acc);border-color:var(--acc);color:#fff}
@media (prefers-color-scheme:dark){.chip[aria-pressed=true]{color:#0f141c}}
h2{font-size:1.05rem;margin:26px 0 10px;color:var(--acc);border-bottom:1px solid var(--line);padding-bottom:6px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px}
.card h3{margin:0 0 10px;font-size:1.05rem}
.f{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 0;border-top:1px solid var(--line)}
.f:first-of-type{border-top:0}
.f a.open{color:var(--ink);text-decoration:none;font-weight:600}
.f a.open:hover{color:var(--acc)}
.meta{color:var(--mute);font-size:.8rem}
.tag{font-size:.7rem;background:var(--chip);color:var(--acc);border-radius:6px;padding:1px 6px;margin-left:6px}
.tag.s{color:var(--acc2)}
.dl{color:var(--mute);text-decoration:none;border:1px solid var(--line);border-radius:8px;padding:2px 8px;font-size:.85rem;white-space:nowrap}
.dl:hover{color:var(--acc);border-color:var(--acc)}
.empty{color:var(--mute);padding:30px 0;text-align:center}
footer{max-width:1000px;margin:auto;padding:0 16px 30px;color:var(--mute);font-size:.8rem}
</style></head><body>
<header><div><h1 id="t"></h1><div class="sub" id="s"></div></div><button id="theme" aria-label="Toggle dark mode">Theme</button></header>
<main>
<div class="bar"><input id="q" type="search" placeholder="Search course (e.g. CSE 101, math)…" autocomplete="off"><div class="chips" id="chips"></div></div>
<div id="list"></div></main>
<footer>PDFs are generated from LaTeX. The list updates automatically after every commit.</footer>
<script>
const D=__DATA__;let term="all",q="";
document.getElementById("t").textContent=D.title;document.getElementById("s").textContent=D.subtitle;
const chips=document.getElementById("chips"),list=document.getElementById("list");
function el(t,c,x){const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e}
function drawChips(){chips.textContent="";[["all","All"],...D.terms.map(t=>[t.id,t.title])].forEach(([id,l])=>{
 const b=el("button","chip",l);b.setAttribute("aria-pressed",String(term===id));b.onclick=()=>{term=id;drawChips();draw()};chips.append(b)})}
function draw(){list.textContent="";let any=false;
 D.terms.filter(t=>term==="all"||t.id===term).forEach(t=>{
  const cs=t.courses.filter(c=>(c.name+" "+t.title).toLowerCase().includes(q));if(!cs.length)return;any=true;
  list.append(el("h2",null,t.title));const g=el("div","grid");
  cs.forEach(c=>{const card=el("div","card");card.append(el("h3",null,c.name));
   c.files.forEach(f=>{const r=el("div","f");const l=el("div");const a=el("a","open",f.label);a.href=f.path;a.target="_blank";a.rel="noopener";
    l.append(a);const m=el("div","meta",f.mb+" MB"+(f.updated?" · updated "+f.updated:""));l.append(m);
    const d=el("a","dl","Download");d.href=f.path;d.setAttribute("download","");r.append(l,d);card.append(r)});
   g.append(card)});list.append(g)});
 if(!any)list.append(el("div","empty","No course found."))}
document.getElementById("q").oninput=e=>{q=e.target.value.trim().toLowerCase();draw()};
const th=document.getElementById("theme");
try{const s=localStorage.getItem("theme");if(s)document.documentElement.dataset.theme=s}catch(e){}
th.onclick=()=>{const dark=matchMedia("(prefers-color-scheme:dark)").matches;const cur=document.documentElement.dataset.theme||(dark?"dark":"light");
 const n=cur==="dark"?"light":"dark";document.documentElement.dataset.theme=n;try{localStorage.setItem("theme",n)}catch(e){}};
drawChips();draw();
</script></body></html>
"""

if __name__ == "__main__":
    main()
