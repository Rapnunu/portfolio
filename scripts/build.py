"""Build the portfolio's Projects section and the resume PDF from the same data.

    python scripts/build.py

Reads content/projects.json and content/resume.json, then:
  1. rewrites the Projects list in index.html (between the PROJECTS:START and PROJECTS:END markers)
  2. renders files/Raphael_Edrian_Tan_Resume.pdf, tightening the spacing so it stays on one page

Needs Python 3.10+ and Playwright with Chromium:
    pip install playwright && python -m playwright install --with-deps chromium
"""
from __future__ import annotations

import json
import re
import sys
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECTS = json.loads((ROOT / "content/projects.json").read_text(encoding="utf-8"))
RESUME = json.loads((ROOT / "content/resume.json").read_text(encoding="utf-8"))
INDEX = ROOT / "index.html"
PDF = ROOT / "files/Raphael_Edrian_Tan_Resume.pdf"


# ---------------------------------------------------------------- website

def ext(url: str) -> str:
    return f' href="{e(url)}" target="_blank" rel="noopener"'


def site_project(n: int, p: dict) -> str:
    title, image, alt = p["title"], p["image"], p.get("alt", p["title"])
    shots = p.get("screenshots", [])
    if p.get("live"):
        cover = f'<a class="cover"{ext(p["live"])} aria-label="Open {e(title)}"><img src="{image}" alt="{e(alt)}" loading="lazy"></a>'
    elif p.get("cover_full"):
        cover = (f'<button class="cover" type="button" data-src="{p["cover_full"]}" data-cap="{e(title)}{" · " + e(p["cover_caption"]) if p.get("cover_caption") else ""}" '
                 f'aria-label="Enlarge the {e(title)} screen"><img src="{image}" alt="{e(alt)}" loading="lazy"></button>')
    else:
        cover = f'<div class="cover"><img src="{image}" alt="{e(alt)}" loading="lazy"></div>'
    if shots:
        cover += ('<div class="shots" aria-label="Screenshots">' + "".join(
            f'<button class="shot" type="button" data-src="{s["image"]}" data-cap="{e(title)} · {e(s["caption"])}">'
            f'<img src="{s["image"]}" alt="{e(title)} {e(s["caption"].lower())} screen" loading="lazy"><span>{e(s["caption"])}</span></button>'
            for s in shots) + '</div><p class="shotnote">Screens from the system. Tap one to enlarge.</p>')

    tags = '<div class="tags">' + "".join(f"<span>{e(t)}</span>" for t in p.get("tech", [])) + "</div>"
    if p.get("tech_note"):
        tags += f'<p class="tnote">{e(p["tech_note"])}</p>'
    rows = [("Problem", f'<p>{e(p["problem"])}</p>'),
            ("Solution", f'<p>{e(p["solution"])}</p>'),
            ("My contribution", "<ul>" + "".join(f"<li>{c}</li>" for c in p["contribution"]) + "</ul>"),
            ("Built with", tags)]
    if p.get("result"):
        rows.append(("Result", f'<p>{e(p["result"])}</p>'))

    links = ""
    if p.get("live"):
        links += f'<a{ext(p["live"])}>{e(p["live"].split("//", 1)[1])} ↗</a>'
    if p.get("code"):
        links += f'<a{ext(p["code"])}>Source code ↗</a>'
    return f'''
      <article class="prj reveal">
        <div class="pmedia">{cover}</div>
        <div class="pbody">
          <span class="num">{n:02d} · {e(p["kind"])} · {e(p["when"])}</span>
          <h3>{e(title)}</h3>
          <p class="rl">{e(p["role"])}</p>
          <p class="sum">{e(p["summary"])}</p>
          <dl class="case">{"".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in rows)}</dl>
          {f'<div class="plinks">{links}</div>' if links else ""}
        </div>
      </article>'''


def build_site() -> None:
    html = INDEX.read_text(encoding="utf-8")
    pat = re.compile(r"(<!-- PROJECTS:START[^>]*-->).*?(\n\s*<!-- PROJECTS:END -->)", re.S)
    if not pat.search(html):
        sys.exit("index.html is missing the PROJECTS:START / PROJECTS:END markers")
    body = "".join(site_project(i + 1, p) for i, p in enumerate(PROJECTS))
    INDEX.write_text(pat.sub(lambda m: m.group(1) + body + m.group(2), html, count=1), encoding="utf-8")
    print(f"index.html: {len(PROJECTS)} projects")


# ---------------------------------------------------------------- resume

def short_url(url: str) -> str:
    return re.sub(r"^https?://(www\.)?", "", url).rstrip("/")


def resume_html() -> str:
    r = RESUME
    out = [f'<h1>{e(r["name"])}</h1><div class="contact">']
    out += [f"<div>{e(c)}</div>" for c in r["contact"]]
    out.append(f'<div><a href="{e(r["link"]["url"])}">{e(r["link"]["text"])}</a></div></div>')

    out.append(f'<h2>Objective</h2><p>{e(r["objective"])}</p>')

    out.append("<h2>Education</h2>")
    for ed in r["education"]:
        out.append(f'<div class="item"><b>{e(ed["school"])}</b>&nbsp; | &nbsp;{e(ed["years"])}<br>{e(ed["degree"])}</div>')

    out.append("<h2>Project Experience</h2>")
    for p in PROJECTS:
        rv = p["resume"]
        meta = f'{e(rv["role"])}&nbsp; | &nbsp;{e(p["when"])}'
        if p.get("live"):
            meta += f'&nbsp; | &nbsp;<a href="{e(p["live"])}">{e(short_url(p["live"]))}</a>'
        out.append(f'<div class="item proj"><b>{e(rv["heading"])}</b><div class="meta">{meta}</div><ul>'
                   + "".join(f"<li>{e(b)}</li>" for b in rv["bullets"]) + "</ul></div>")

    out.append("<h2>Technical Skills</h2><div class=\"item\">")
    out += [f'<div><b>{e(s["label"])}:</b> {e(s["items"])}</div>' for s in r["skills"]]
    out.append("</div>")

    out.append("<h2>Certifications &amp; Honors</h2><div class=\"item\">")
    out += [f"<div>{e(c)}</div>" for c in r["certifications"]]
    out.append("</div>")

    out.append("<h2>Organizations &amp; Affiliations</h2>")
    for o in r["organizations"]:
        out.append(f'<div class="org"><b>{e(o["name"])}</b><div class="meta">{e(o["detail"])}</div></div>')

    title = r["name"].title().replace(" V. ", " V. ")
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>{e(title)} - Resume</title>
<style>
  @page {{ size: Letter; margin: 0; }}
  :root {{ --gap: 1; }}
  * {{ box-sizing: border-box; }}
  html, body {{ margin: 0; }}
  body {{ font-family: Arial, "Liberation Sans", Helvetica, sans-serif; font-size: 10pt; line-height: 1.24; color: #000;
          width: 8.5in; padding: calc(0.5in * var(--gap) + 0.1in) 0.68in 0.4in; }}
  a {{ color: #0000ff; text-decoration: underline; }}
  h1 {{ font-size: 17pt; text-align: center; margin: 0 0 calc(3pt * var(--gap)); }}
  .contact {{ text-align: center; line-height: 1.35; }}
  h2 {{ font-size: 10.6pt; text-transform: uppercase; margin: calc(13pt * var(--gap)) 0 calc(6pt * var(--gap));
        padding-bottom: calc(3pt * var(--gap)); border-bottom: 1.3px solid #a9b2c3; }}
  p {{ margin: 0; }}
  .proj {{ margin-bottom: calc(5pt * var(--gap)); }}
  .proj:last-child {{ margin-bottom: 0; }}
  .meta {{ font-style: italic; }}
  .meta a {{ font-style: normal; }}
  ul {{ margin: calc(3pt * var(--gap)) 0 0; padding-left: 0.6in; }}
  li {{ margin: 0 0 calc(1.5pt * var(--gap)); padding-left: 0.05in; }}
  .org + .org {{ margin-top: calc(2pt * var(--gap)); }}
</style></head><body>{"".join(out)}</body></html>"""


def build_resume() -> None:
    from playwright.sync_api import sync_playwright

    page_px = 11 * 96  # one Letter page in CSS pixels
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 816, "height": page_px})
        page.set_content(resume_html(), wait_until="load")
        chosen = None
        for gap in (1.0, 0.9, 0.8, 0.7, 0.6, 0.5):
            page.evaluate(f"document.documentElement.style.setProperty('--gap', '{gap}')")
            if page.evaluate("document.body.scrollHeight") <= page_px:
                chosen = gap
                break
        if chosen is None:
            print("warning: the resume does not fit on one page even with tight spacing. "
                  "Shorten some resume bullets in content/projects.json. It will run to two pages for now.")
            page.evaluate("document.documentElement.style.setProperty('--gap', '1')")
        PDF.parent.mkdir(parents=True, exist_ok=True)
        page.pdf(path=str(PDF), format="Letter", print_background=True, prefer_css_page_size=True)
        browser.close()
    print(f"{PDF.relative_to(ROOT)}: {'one page' if chosen else 'two pages'}"
          + (f" (spacing {int(chosen * 100)}%)" if chosen else ""))


if __name__ == "__main__":
    build_site()
    build_resume()
