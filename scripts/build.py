"""data/projects.json -> index.html 생성.

사용법:  python scripts/build.py
- 내용은 data/projects.json 만 고친다. index.html 은 생성물이다.
- "visible": false 인 프로젝트는 페이지에서 제외된다 (비공개 보류용).
- 연락처는 전화·이메일만, site.contact 에 인코딩된 값으로 둔다 (평문 금지). 주소·생년은 넣지 않는다.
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


resume = data.get("resume", {})
by_id = {p["id"]: (i, p) for i, p in enumerate(projects, 1)}


def experience():
    out = []
    for j in resume.get("experience", []):
        body = ['<div class="job-head"><h3>%s</h3><div class="job-role">%s</div></div>' % (
            e(j["company"]), e(" · ".join(x for x in (j.get("dept"), j.get("position"), j.get("field")) if x)))]
        if j.get("desc"):
            body.append('<p class="job-desc">%s</p>' % e(j["desc"]))
        links = [by_id[i] for i in j.get("projects", []) if i in by_id]
        if links:
            body.append('<ul class="job-projects">%s</ul>' % "".join(
                '<li><a href="#%s"><span class="no">%02d</span>%s</a></li>' % (e(p["id"]), n, e(p["title"]))
                for n, p in links))
        out.append('<div class="job"><div class="job-period">%s<small>%s</small></div><div class="job-body">%s</div></div>'
                   % (e(j["period"]), e(j.get("duration", "")), "".join(body)))
    return "".join(out)


def education_block():
    top, wide = [], []
    for ed in resume.get("education", []):
        top.append('<div class="panel"><h3>학력</h3><div class="row"><b>%s</b><span>%s</span><small>%s</small></div></div>'
                   % (e(ed["school"]), e(" · ".join(x for x in (ed.get("major"), ed.get("status")) if x)), e(ed.get("period", ""))))
    if resume.get("certs"):
        rows = "".join('<div class="row"><b>%s</b><span>%s</span><small>%s</small></div>'
                       % (e(c["name"]), e(c["detail"]), e(c["date"])) for c in resume["certs"])
        top.append('<div class="panel"><h3>자격 · 어학</h3>%s</div>' % rows)
    for t in resume.get("training", []):
        items = "".join("<li><b>%s</b><br>%s</li>" % (e(i["title"]), e(i["text"])) for i in t["items"])
        wide.append('<div class="panel wide"><h3>교육 · %s <small>%s</small></h3><ul>%s</ul></div>'
                    % (e(t["name"]), e(t.get("period", "")), items))
    return '<div class="panels">%s</div>' % "".join(top + wide)


def about_block():
    return '<div class="about">%s</div>' % "".join(
        '<div class="panel"><h3>%s</h3><p>%s</p></div>' % (e(a["title"]), e(a["text"])) for a in resume.get("about", []))


def skills_block():
    return '<div class="chips">%s</div>' % "".join('<span class="chip">%s</span>' % e(s) for s in resume.get("skills", []))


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
<meta property="og:title" content="{e(site["name"])} — {e(site["tagline"])}">
<meta property="og:description" content="{e(site["summary"])}">
<meta property="og:type" content="website">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
<nav class="topbar"><div class="wrap">
<a class="brand" href="#top">{e(site["name"])}</a>
<div class="menu"><a href="#experience">경력</a><a href="#projects">프로젝트</a><a href="#education">학력·자격</a><a href="#about">자기소개</a></div>
<span class="updated">Updated {today}</span>
</div></nav>

<main class="wrap" id="top">
<header class="hero">
<div class="eyebrow">{e(site["tagline"])}</div>
<h1>{e(site["name"])}</h1>
<p class="summary">{e(site["summary"])}</p>
<div class="contact" id="contact"><a data-k="email" data-p="mailto:"></a><a data-k="phone" data-p="tel:"></a>
<noscript>연락처는 자바스크립트를 켜야 표시됩니다.</noscript></div>
<div class="stats">{stats}</div>
<div class="actions"><a class="btn" href="#experience">경력 보기</a><button class="btn ghost" onclick="window.print()">PDF로 저장 / 인쇄</button></div>
</header>

<section class="block" id="experience"><h2 class="sec">경력</h2>{experience()}</section>
<section class="block" id="skills"><h2 class="sec">보유 기술</h2>{skills_block()}</section>

<section class="block" id="projects"><h2 class="sec">프로젝트</h2>
<nav class="toc" aria-label="프로젝트 목록">{toc}</nav>
{cards}
</section>

<section class="block" id="education"><h2 class="sec">학력 · 교육 · 자격</h2>{education_block()}</section>
<section class="block" id="about"><h2 class="sec">자기소개</h2>{about_block()}</section>

<footer>
<div class="name">{e(site["name"])}</div>
<div>{e(site["footer"])}</div>
</footer>
</main>

<dialog class="lightbox" id="lightbox"><img alt=""></dialog>
<script>
const C = {json.dumps(site.get("contact", {}))};
document.querySelectorAll(".contact a").forEach(function (a) {{
  var v = C[a.dataset.k]; if (!v) {{ a.remove(); return; }}
  v = atob(v).split("").reverse().join("");
  a.textContent = v; a.href = a.dataset.p + v.replace(/-/g, "");
}});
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
