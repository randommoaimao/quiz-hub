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
    items.append(dict(title=title, url=rel, course=course, kind=kind, n=n, week=week,
                      mtime=int(p.stat().st_mtime)))
tpl = (root / "template.html").read_text(encoding="utf-8")
(root / "index.html").write_text(tpl.replace("__DATA__", json.dumps(items)), encoding="utf-8")
print(f"{len(items)} quizzes -> index.html")
