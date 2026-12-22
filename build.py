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
    qm = re.search(r'const QUIZ\s*=\s*\{\s*"id"\s*:\s*"([^"]+)"', txt)
    items.append(dict(qid=qm.group(1) if qm else None, year=year, sem=sem, title=title, url=rel, course=course, kind=kind, n=n, week=week,
                      mtime=int(p.stat().st_mtime)))
MARK = "<!--hub-back-->"
for it in items:
    p = root / it["url"]
    s = p.read_text(encoding="utf-8", errors="ignore")
    s = re.sub(r"<!--hub-back-->.*?</a>", "", s, flags=re.S)
    href = "/#/y%d/s%d/%s" % (it["year"], it["sem"], it["course"])
    btn = (MARK + '<a id="hub-back" href="' + href + '" onclick="try{if(document.referrer&&new window.URL(document.referrer).origin===location.origin&&history.length>1){history.back();return false}}catch(e){}" style="position:fixed;left:max(12px,env(safe-area-inset-left));bottom:max(14px,env(safe-area-inset-bottom));z-index:99999;'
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
TRACK_MARK = "<!--hub-track-->"
TRACK_TPL = TRACK_MARK + """<script>(function(){try{var Q=QUIZ,C="__C__",k="hub-recent",a=JSON.parse(localStorage.getItem(k)||"[]");a=a.filter(function(x){return x.id!==Q.id});a.unshift({id:Q.id,t:Date.now(),u:location.pathname+location.search,ti:Q.title,n:Q.questions.length});localStorage.setItem(k,JSON.stringify(a.slice(0,12)))}catch(e){}
function H(s){var h=5381;for(var i=0;i<s.length;i++)h=((h<<5)+h+s.charCodeAt(i))|0;return (h>>>0).toString(36)}
var IV=[0,1,2,4,8,16];
function rec(){try{
if(typeof state==="undefined"||!state.done||!state.hubKey)return;
var m=JSON.parse(localStorage.getItem("hub-q")||"{}"),now=Date.now(),seen=JSON.parse(localStorage.getItem("hub-seen")||"{}"),days=JSON.parse(localStorage.getItem("hub-days")||"{}");
state.order.forEach(function(_,n){var q=qAt(n),r=state.recs[n];if(r.t==="short"&&r.marks===null)return;
var h=H(q.q||""),e=m[h]||{b:0,pb:0,a:""},base=e.a===state.hubKey?e.pb:e.b,ok=marksAt(n)>=1,nb=ok?Math.min(5,base+1):0;
m[h]={c:C,b:nb,pb:base,a:state.hubKey,d:now+IV[nb]*864e5}});
if(!seen[state.hubKey]){var d=new Date(),ds=d.getFullYear()+"-"+("0"+(d.getMonth()+1)).slice(-2)+"-"+("0"+d.getDate()).slice(-2);days[ds]=(days[ds]||0)+state.order.length;seen[state.hubKey]=1;var ks=Object.keys(seen);if(ks.length>300)ks.slice(0,100).forEach(function(x){delete seen[x]})}
localStorage.setItem("hub-q",JSON.stringify(m));localStorage.setItem("hub-seen",JSON.stringify(seen));localStorage.setItem("hub-days",JSON.stringify(days))}catch(e){}}
try{var _p=paintTopics;paintTopics=function(){var r=_p.apply(this,arguments);rec();return r};
var _a=recordAttempt;recordAttempt=function(){state.hubKey=Q.id+":"+Date.now();return _a.apply(this,arguments)}}catch(e){}
})();</script>"""
for it in items:
    p = root / it["url"]
    s = p.read_text(encoding="utf-8", errors="ignore")
    s = re.sub(re.escape(TRACK_MARK) + r"<script>.*?</script>", "", s, flags=re.S)
    TRACK = TRACK_TPL.replace("__C__", it["course"])
    s = s.replace("</body>", TRACK + "</body>", 1) if "</body>" in s else s + TRACK
    p.write_text(s, encoding="utf-8")
# per-option "why this is wrong" explanations, embedded into each quiz page
def _H(s):
    h = 5381; bb = s.encode("utf-16-le")
    for i in range(0, len(bb), 2): h = ((h << 5) + h + (bb[i] | (bb[i+1] << 8))) & 0xFFFFFFFF
    d = "0123456789abcdefghijklmnopqrstuvwxyz"; r = ""
    while h: r = d[h % 36] + r; h //= 36
    return r or "0"
WR_MARK = "<!--hub-wrongs-->"
WR_JS = WR_MARK + """<script>(function(){try{var W=__W__;
function H(s){var h=5381;for(var i=0;i<s.length;i++)h=((h<<5)+h+s.charCodeAt(i))|0;return (h>>>0).toString(36)}
QUIZ.questions.forEach(function(q){var w=W[H(q.q||"")];if(w)q.wrongs=w});
var _b=bodyMcq;bodyMcq=function(n,q,rec){var out=_b(n,q,rec);try{
if(!shown(n)||rec.d===null||!q.wrongs)return out;
var orig=slotAt(n).map[rec.d];if(orig===q.ans)return out;
var w=q.wrongs[q.opts[orig]];if(!w)return out;
var kl=slotAt(n).map.indexOf(q.ans),old="<p>"+fmt(q.why)+"</p>";
if(out.indexOf(old)<0)return out;
return out.replace(old,function(){return "<p><b>Why "+LETTERS[rec.d]+" is wrong:</b> "+fmt(w)+"</p><p><b>Why "+LETTERS[kl]+" is right:</b> "+fmt(q.why)+"</p>"})}catch(e){return out}}}catch(e){}})();</script>"""
_wr = {}
for f in (root / "wrongs").glob("*.json"):
    try: _wr[f.stem] = json.loads(f.read_text(encoding="utf-8"))
    except Exception: pass
for it in items:
    p = root / it["url"]
    s = p.read_text(encoding="utf-8", errors="ignore")
    s = re.sub(re.escape(WR_MARK) + r"<script>.*?</script>", "", s, flags=re.S)
    m = re.search(r"const QUIZ\s*=\s*", s)
    W = {}
    if m and it["course"] in _wr:
        try:
            obj, _ = json.JSONDecoder().raw_decode(s[m.end():])
            for q in obj.get("questions", []):
                w = _wr[it["course"]].get(_H(q.get("q", "")))
                if w: W[_H(q.get("q", ""))] = w
        except Exception: pass
    if W:
        blk = WR_JS.replace("__W__", json.dumps(W, ensure_ascii=False).replace("<", "\\u003c"))
        s = s.replace("</body>", blk + "</body>", 1)
    p.write_text(s, encoding="utf-8")
# larger layout for quiz pages on iPad 13-inch (drill pages reuse these, so they get it too)
PAD_MARK = "<!--hub-ipad-->"
PAD_CSS = PAD_MARK + """<style>
@media (min-width:1000px) and (min-height:700px) and (any-pointer:coarse){
  html{scroll-padding-top:80px}
  .wrap,.topbar-in{zoom:1.22;max-width:760px}
  .ans{min-height:52px;align-items:center}
  .rung{width:9px}
}
@media (min-width:1000px) and (min-height:700px) and (any-pointer:coarse) and (orientation:landscape){
  .wrap,.topbar-in{zoom:1.28;max-width:800px}
}
</style>"""
for it in items:
    p = root / it["url"]
    s = p.read_text(encoding="utf-8", errors="ignore")
    s = re.sub(re.escape(PAD_MARK) + r"<style>.*?</style>", "", s, flags=re.S)
    s = s.replace("</body>", PAD_CSS + "</body>", 1) if "</body>" in s else s + PAD_CSS
    p.write_text(s, encoding="utf-8")
# mixed-drill question pools, one per course (older versions skipped, duplicate stems dropped)
import shutil
dd = root / "drill"
shutil.rmtree(dd, ignore_errors=True); dd.mkdir()
pools = {}
for it in items:
    if it["kind"] == "Older version": continue
    txt = (root / it["url"]).read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"const QUIZ\s*=\s*", txt)
    if not m: continue
    try: obj, _ = json.JSONDecoder().raw_decode(txt[m.end():])
    except Exception: continue
    P = pools.setdefault(it["course"], dict(tpl=it["url"], n_opts=4, seen={}, questions=[], idx={}))
    P["n_opts"] = max(P["n_opts"], obj.get("n_opts", 4))
    for q in obj.get("questions", []):
        key = q.get("q", "")
        if key not in P["seen"]:
            qq = dict(q); _w = _wr.get(it["course"], {}).get(_H(key))
            if _w: qq["wrongs"] = _w
            P["seen"][key] = len(P["questions"]); P["questions"].append(qq)
        if it.get("qid"): P["idx"].setdefault(it["qid"], []).append(P["seen"][key])
for c, P in pools.items():
    (dd / (c + ".json")).write_text(json.dumps(dict(tpl=P["tpl"], n_opts=P["n_opts"], questions=P["questions"], idx=P["idx"]), ensure_ascii=False), encoding="utf-8")
# service worker for offline use
import hashlib
from urllib.parse import quote
urls = ["/", "/drill.html", "/manifest.webmanifest", "/icon-512.png", "/apple-touch-icon.png"] + ["/" + quote(i["url"]) for i in items] + ["/drill/" + c + ".json" for c in pools]
ver = hashlib.md5(("".join(urls) + "".join(str((root / i["url"]).stat().st_size) for i in items) + (root / "template.html").read_text(encoding="utf-8") + (root / "drill.html").read_text(encoding="utf-8")).encode()).hexdigest()[:10]
sw = (root / "sw.template.js").read_text(encoding="utf-8").replace("__V__", ver).replace("__URLS__", json.dumps(urls))
(root / "sw.js").write_text(sw, encoding="utf-8")
tpl = (root / "template.html").read_text(encoding="utf-8")
(root / "index.html").write_text(tpl.replace("__DATA__", json.dumps(items)), encoding="utf-8")
print(f"{len(items)} quizzes -> index.html")
