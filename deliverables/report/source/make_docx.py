"""Make the .docx edition from the same master (report.html, via the _build.html that build_report.py writes).

Run after build_report.py:
  E:\\tools\\conda-envs\\portparadox\\python.exe deliverables/report/source/make_docx.py
Then finish_docx.ps1 (Word) applies styles, the contents field, page numbers and table formatting.
"""
import re, subprocess
from pathlib import Path
from bs4 import BeautifulSoup

SRC = Path(__file__).resolve().parent
REPORT = SRC.parent
PANDOC = r"E:\tools\quarto-msi\Quarto\bin\tools\pandoc.exe"
s = (SRC / "_build.html").read_text(encoding="utf-8")
soup = BeautifulSoup(s, "html.parser")
CM = 16.5  # text width in cm


def style(tag, name):
    # pandoc applies custom styles only to divs (paragraph styles) and spans, so wrap anything else
    if tag.name == "div":
        tag["data-custom-style"] = name
    else:
        w = soup.new_tag("div"); w["data-custom-style"] = name
        tag.wrap(w)


# no HTML <title>: pandoc would turn it into an extra title page
if soup.title:
    soup.title.decompose()

# header rows for tables that have none (Word shades the first row as a header)
for sel, heads in [("table.lox", ["Number", "Title"]), ("table.abbr", ["Abbreviation", "Meaning", "Abbreviation", "Meaning"])]:
    for t in soup.select(sel):
        th = soup.new_tag("thead"); tr = soup.new_tag("tr"); th.append(tr)
        for h in heads:
            c = soup.new_tag("th"); c.string = h; tr.append(c)
        t.insert(0, th)

# cover -> one image of the rendered PDF cover page
import pypdfium2 as pdfium  # cover image = page 1 of the built PDF
pdfium.PdfDocument(str(REPORT / "The_Port_Paradox_Research_Report.pdf"))[0].render(scale=200 / 72).to_pil().save(REPORT / "assets" / "_cover_page.png")
cov = soup.select_one("section.cover")
new = soup.new_tag("div"); style(new, "Cover")
img = soup.new_tag("img", src=str(REPORT / "assets" / "_cover_page.png")); img["style"] = "width:15.2cm"
new.append(img); cov.replace_with(new)

# contents -> placeholder for a Word TOC field; list of exhibits keeps titles only
for sec in soup.select("section#contents"):
    sec.clear()
    h = soup.new_tag("div"); h["data-custom-style"] = "TOC Heading"; h.string = "Contents"; sec.append(h)
    p = soup.new_tag("p"); p.string = "[[TOC]]"; sec.append(p)
for td in soup.select("table.lox td.pg, table.toc td.pg"):
    td.decompose()

# front-matter titles
for t in soup.select(".fm-title, .bm-title"):
    t.name = "h1"
for t in soup.select(".eyebrow"):
    if t.get_text(strip=True) == "Back matter":
        t.decompose(); continue
    nxt = t.find_next_sibling(["h1", "h2"])
    t.name = "h1"
    if nxt is not None:
        nxt.name = "p"; style(nxt, "Lead Heading")
for t in soup.select(".imprint h3"):
    t.name = "p"; style(t, "Box Heading")

# chapter openers -> Heading 1 "n. Kicker", then the action title and key messages
for ch in soup.select("section.chapter"):
    num = ch.select_one(".ch-num").get_text(strip=True).lstrip("0")
    kick = ch.select_one(".ch-kicker").get_text(strip=True)
    title = ch.select_one(".ch-title")
    h = soup.new_tag("h1"); h.string = f"{num}. {kick}"
    ch.select_one(".ch-num").decompose(); ch.select_one(".ch-kicker").replace_with(h)
    title.name = "p"; style(title, "Chapter Title")
    km = ch.select_one("ul.km")
    if km:
        lab = soup.new_tag("p"); lab.string = "Key messages"
        km.insert_before(lab); style(lab, "Box Heading")
        wrap = soup.new_tag("div"); style(wrap, "Key Messages"); km.wrap(wrap)

# matrix views: colour does not survive pandoc, so each chip becomes its own paragraph with a text marker
MARK = {"hi": "●", "re": "●", "md": "◐", "ad": "◐", "lo": "○", "av": "○"}
for c in soup.select("span.chip"):
    k = next((x for x in c.get("class", []) if x in MARK), None)
    if k:
        c.insert(0, MARK[k] + " ")
    if c.find_parent(class_="mxlegend"):
        c.append("   ")
    else:
        p = soup.new_tag("p"); c.wrap(p)

# exhibits
for t in soup.select(".exh-label"):
    t.name = "p"; style(t, "Exhibit Label")
for t in soup.select(".exh-title"):
    t.name = "p"; style(t, "Exhibit Title")
for t in soup.select(".exh-sub"):
    t.name = "p"; style(t, "Exhibit Subtitle")
for t in soup.select(".note, .src"):
    if t.name == "div":
        t.name = "p"
    style(t, "Source Note")
for im in soup.select("figure img"):
    w = {"w90": .9, "w80": .8, "w70": .7, "w60": .6}
    f = next((w[c] for c in im.get("class", []) if c in w), 1.0)
    if "tall" in im.get("class", []):
        f = min(f, .9)
    im["style"] = f"width:{CM * f:.1f}cm"
    im["src"] = str((SRC / im["src"]).resolve())
for fig in soup.select("figure"):
    fig.name = "div"
for im in soup.select("img"):
    if not Path(im["src"]).is_absolute():
        im["src"] = str((SRC / im["src"]).resolve())

# boxes -> shaded paragraph styles
for cls, name in [("take", "Takeaway"), ("limits", "Note Box"), ("side", "Side Box"), ("spot", "Side Box"),
                  ("rq", "Dark Box"), ("final", "Dark Box"), ("implic", "Dark Box")]:
    for b in soup.select(f".{cls}"):
        style(b, name)
        for h in b.find_all(["h3", "h4"]):
            h.name = "p"; style(h, "Box Heading")
for h in soup.select(".box h4"):
    h.name = "p"; style(h, "Box Heading")
for q in soup.select("p.q"):
    style(q, "Question Line")
for q in soup.select("p.lead, p.ch-intro"):
    style(q, "Lead Paragraph")

# hero numbers and roadmap columns -> simple tables
hero = soup.select_one(".hero")
if hero:
    tb = soup.new_tag("table"); tr = soup.new_tag("tr"); tb.append(tr)
    for d in hero.find_all("div", recursive=False):
        td = soup.new_tag("td")
        n = soup.new_tag("p"); n.string = d.select_one(".hero-n").get_text()
        l = soup.new_tag("p"); l.string = d.select_one(".hero-l").get_text()
        td.append(n); td.append(l); tr.append(td); style(n, "Hero Number"); style(l, "Source Note")
    hero.replace_with(tb)
for grid in soup.select(".implic-grid, .roadmap"):
    tb = soup.new_tag("table"); tr = soup.new_tag("tr"); tb.append(tr)
    for d in grid.find_all("div", recursive=False):
        td = soup.new_tag("td")
        for c in list(d.children):
            td.append(c)
        tr.append(td)
    grid.replace_with(tb)
for d in soup.select(".rm-h"):
    d.name = "p"; style(d, "Box Heading")

# evidence tags -> bracketed labels
for t in soup.select("span.tag, span.str, span.st"):
    t.string = f"[{t.get_text(strip=True)}]"

out = SRC / "_docx_input.html"
out.write_text(str(soup), encoding="utf-8")
target = REPORT / "_pandoc.docx"
subprocess.run([PANDOC, str(out), "-f", "html", "-t", "docx", "-o", str(target),
                "--resource-path", str(SRC)], check=True)
print("pandoc ->", target)
