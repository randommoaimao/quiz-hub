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
    if MARK in s:
        continue
    href = "/#/y%d/s%d/%s" % (it["year"], it["sem"], it["course"])
    btn = (MARK + '<a id="hub-back" href="' + href + '" style="position:fixed;left:max(12px,env(safe-area-inset-left));bottom:max(14px,env(safe-area-inset-bottom));z-index:99999;'
           'display:inline-flex;align-items:center;gap:6px;padding:11px 18px;border-radius:999px;background:rgba(18,22,41,.92);color:#B4A5FF;'
           'border:1px solid #323A5E;font:600 15px/1 system-ui,-apple-system,sans-serif;text-decoration:none;backdrop-filter:blur(8px);min-height:44px">'
           '&#8592; Library</a>')
    if "</body>" in s:
        s = s.replace("</body>", btn + "</body>", 1)
    else:
        s += btn
    p.write_text(s, encoding="utf-8")
tpl = (root / "template.html").read_text(encoding="utf-8")
(root / "index.html").write_text(tpl.replace("__DATA__", json.dumps(items)), encoding="utf-8")
print(f"{len(items)} quizzes -> index.html")
