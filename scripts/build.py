"""data/projects.json -> index.html 생성.

사용법:  python scripts/build.py
- 내용은 data/projects.json 만 고친다. index.html 은 생성물이다.
- "visible": false 인 프로젝트는 페이지에서 제외된다 (비공개 보류용).
- 연락처는 이 저장소에 두지 않는다. (워크스페이스 private 저장소의 career-private/ 참고)
- 고객사명은 앞 글자 + xxx 로 표기한다 (예: 삼xxx). 원본 이미지의 고객사 표기는 모자이크 처리한 파일만 assets/ 에 둔다.
"""
import json
from datetime import date
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
data = json.loads((ROOT / "data" / "projects.json").read_text(encoding="utf-8"))
site = data["site"]
projects = [p for p in data["projects"] if p.get("visible", True)]


def facts(p):
    items = [("회사", p.get("company")), ("기간", p.get("period")), ("역할", p.get("role")), ("고객사", p.get("client"))]
    return "".join("<span><b>%s</b>%s</span>" % (k, e(v)) for k, v in items if v)


def card(i, p):
    o = ['<section class="project" id="%s">' % e(p["id"])]
    o.append('<div class="p-no">PROJECT %02d</div><h2>%s</h2>' % (i, e(p["title"])))
    o.append('<div class="facts">%s</div>' % facts(p))
    o.append('<div class="chips">%s</div>' % "".join('<span class="chip">%s</span>' % e(t) for t in p["tech"]))
    o.append('<p class="lead">%s</p>' % e(p["hero"]))

    if p["blocks"]:
        o.append('<div class="panels">')
        for b in p["blocks"]:
            o.append('<div class="panel"><h3>%s</h3><ul>%s</ul></div>' % (
                e(b["title"]), "".join("<li>%s</li>" % e(l) for l in b["lines"])))
        o.append("</div>")

    if p["troubleshooting"]:
        o.append('<div class="sub">Key Troubleshooting</div>')
        for t in p["troubleshooting"]:
            o.append(
                '<div class="case"><h4>%s</h4><div class="cols">'
                '<div class="col bad"><small>Challenge</small>%s</div>'
                '<div class="col good"><small>Solution</small>%s</div></div></div>'
                % (e(t["title"]), e(t["challenge"]), e(t["solution"])))

    for g in p["galleries"]:
        if not g["images"]:
            continue
        o.append('<div class="sub">%s</div><div class="gallery">' % e(g["category"]))
        for im in g["images"]:
            alt = im["caption"] or p["title"]
            cap = '<figcaption>%s</figcaption>' % e(im["caption"]) if im["caption"] else ""
            o.append('<figure><img src="%s" alt="%s" loading="lazy">%s</figure>' % (e(im["file"]), e(alt), cap))
        o.append("</div>")

    if p.get("download"):
        d = p["download"]
        o.append('<a class="btn" href="%s" download="%s">%s</a>' % (e(d["file"]), e(d["filename"]), e(d["label"])))
    o.append("</section>")
    return "\n".join(o)


def period(p):
    return p.get("period") or ""


stats = "".join('<div class="stat"><div class="value">%s</div><div class="label">%s</div></div>'
                % (e(h["value"]), e(h["label"])) for h in site.get("highlights", []))
toc = "".join('<a href="#%s"><span class="no">%02d</span><span class="t">%s</span><span class="p">%s</span></a>'
              % (e(p["id"]), i, e(p["title"]), e(period(p))) for i, p in enumerate(projects, 1))
cards = "\n".join(card(i, p) for i, p in enumerate(projects, 1))
today = date.today().isoformat()

page = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(site["title"])}</title>
<meta name="description" content="{e(site["summary"])}">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
<nav class="topbar"><div class="wrap">
<a class="brand" href="#top">{e(site["name"])}</a>
<span class="updated">Updated {today}</span>
</div></nav>

<main class="wrap" id="top">
<header class="hero">
<div class="eyebrow">{e(site["tagline"])}</div>
<h1>{e(site["name"])}</h1>
<p class="summary">{e(site["summary"])}</p>
<div class="stats">{stats}</div>
</header>

<nav class="toc" aria-label="프로젝트 목록">{toc}</nav>

{cards}

<footer>
<div class="name">{e(site["name"])}</div>
<div>{e(site["footer"])}</div>
</footer>
</main>

<dialog class="lightbox" id="lightbox"><img alt=""></dialog>
<script>
const box = document.getElementById("lightbox"), big = box.querySelector("img");
document.querySelectorAll(".gallery img").forEach(function (img) {{
  img.addEventListener("click", function () {{ big.src = img.src; big.alt = img.alt; box.showModal(); }});
}});
box.addEventListener("click", function () {{ box.close(); }});
</script>
</body>
</html>
"""
(ROOT / "index.html").write_text(page, encoding="utf-8")
print("index.html 생성: 프로젝트 %d개, %s" % (len(projects), today))
