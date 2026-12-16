#!/usr/bin/env python3
"""Scan quizzes/ for .html files and write index.html. Run: python3 build.py"""
import json, re, html, pathlib
root = pathlib.Path(__file__).parent
qdir = root / "quizzes"
items = []
for p in sorted(qdir.rglob("*.html")):
    rel = p.relative_to(root).as_posix()
    parts = p.relative_to(qdir).parts
    txt = p.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"<title>([^<]*)", txt)
    title = html.unescape(m.group(1).strip()) if m else p.stem.replace("_", " ")
    n = len(re.findall(r'"q"\s*:', txt))
    course = next((x for x in parts if re.fullmatch(r"[A-Z]{2,4}\d{4}", x)), None)
    if not course:
        mm = re.match(r"([A-Z]{2,4}\d{4})", title) or re.match(r"([A-Z]{2,4}\d{4})", p.name)
        course = mm.group(1) if mm else "Other"
    low = rel.lower() + " " + title.lower()
    if "/old/" in low: kind = "Older version"
    elif "final" in low: kind = "Final practice"
    elif "mixed" in low or "mix" in p.name.lower(): kind = "Mixed"
    elif "tutorial" in low: kind = "Tutorial"
    elif "sample" in low: kind = "Sample quiz"
    elif re.search(r"\bw\d+", p.name.lower()) or "week" in low: kind = "Weekly drill"
    else: kind = "Quiz"
    w = re.search(r"[Ww]eeks?\s*(\d+)|\bW(\d+)", title + " " + p.name)
    week = int(next(g for g in w.groups() if g)) if w else None
    ys = re.search(r"Y(\d)S(\d)", rel)
    year = int(ys.group(1)) if ys else 1
    sem = int(ys.group(2)) if ys else 1
    items.append(dict(year=year, sem=sem, title=title, url=rel, course=course, kind=kind, n=n, week=week,
                      mtime=int(p.stat().st_mtime)))
MARK = "<!--hub-back-->"
for it in items:
    p = root / it["url"]
    s = p.read_text(encoding="utf-8", errors="ignore")
    s = re.sub(r"<!--hub-back-->.*?</a>", "", s, flags=re.S)
    href = "/#/y%d/s%d/%s" % (it["year"], it["sem"], it["course"])
    btn = (MARK + '<a id="hub-back" href="' + href + '" style="position:fixed;left:max(12px,env(safe-area-inset-left));bottom:max(14px,env(safe-area-inset-bottom));z-index:99999;'
           'display:inline-flex;align-items:center;gap:6px;padding:14px 22px;border-radius:999px;background:#F2C66D;color:#1A1400;'
           'border:0;font:700 16px/1 system-ui,-apple-system,sans-serif;text-decoration:none;box-shadow:0 6px 20px rgba(0,0,0,.45);min-height:48px">'
           '&#8592; Library</a>')
    if "</body>" in s:
        s = s.replace("</body>", btn + "</body>", 1)
    else:
        s += btn
    p.write_text(s, encoding="utf-8")
START_MARK = "<!--hub-start-->"
START_BLOCK = START_MARK + """<style>
#screen-start .meta-grid{display:none!important}
.hub-info{display:flex;flex-direction:column;gap:14px}
.hub-big{font-family:var(--f-display,system-ui);font-weight:800;font-size:clamp(34px,8vw,52px);line-height:1;letter-spacing:-.02em;color:var(--ink,#E6E8F2)}
.hub-big em{font-style:normal;color:#E8456B}
.hub-big span{color:#B4A5FF}
.hub-chips{display:flex;flex-wrap:wrap;gap:10px}
.hub-chip{display:inline-flex;align-items:center;gap:8px;font-weight:700;font-size:clamp(16px,3.6vw,19px);padding:10px 16px;border-radius:999px;border:1.5px solid var(--c);color:var(--c);background:color-mix(in srgb,var(--c) 14%,transparent)}
.hub-chip b{font-family:var(--f-mono,monospace);font-size:.8em;background:var(--c);color:#0B0E1A;border-radius:999px;padding:2px 9px}
</style><script>
(function(){
  try{
    var Q=(typeof QUIZ!=="undefined")?QUIZ:null; if(!Q) return;
    var g=document.querySelector("#screen-start .meta-grid"); if(!g) return;
    var cols=["#B4A5FF","#E8456B","#5FD39A","#F2C66D","#7DB4FF","#FF9F6B"], seen={}, order=[];
    Q.questions.forEach(function(q){var k=q.topic||"General"; if(!seen[k]){seen[k]=0;order.push(k);} seen[k]++;});
    var n=Q.questions.length, d=document.createElement("div"); d.className="hub-info";
    var h=document.createElement("div"); h.className="hub-big";
    h.innerHTML="<em>"+n+"</em> question"+(n===1?"":"s")+" <span>\u00b7</span> "+order.length+" topic"+(order.length===1?"":"s");
    var c=document.createElement("div"); c.className="hub-chips";
    order.forEach(function(k,i){var s=document.createElement("span"); s.className="hub-chip"; s.style.setProperty("--c",cols[i%cols.length]); s.textContent=k; var m=document.createElement("b"); m.textContent=seen[k]; s.appendChild(m); c.appendChild(s);});
    d.appendChild(h); d.appendChild(c); g.parentNode.insertBefore(d,g);
  }catch(e){}
})();
</script>"""
for it in items:
    p = root / it["url"]
    s = p.read_text(encoding="utf-8", errors="ignore")
    if START_MARK in s:
        continue
    s = s.replace("</body>", START_BLOCK + "</body>", 1) if "</body>" in s else s + START_BLOCK
    p.write_text(s, encoding="utf-8")
tpl = (root / "template.html").read_text(encoding="utf-8")
(root / "index.html").write_text(tpl.replace("__DATA__", json.dumps(items)), encoding="utf-8")
print(f"{len(items)} quizzes -> index.html")
