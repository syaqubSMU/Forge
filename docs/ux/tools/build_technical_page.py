#!/usr/bin/env python3
"""Build public/signal/technical.html from docs/TECHNICAL_DOCUMENTATION.md (run from the repository root).

  python3 docs/ux/tools/build_technical_page.py

The page is generated, so to change its words edit the markdown file and run this again, then run
  python3 docs/ux/tools/check_technical_page.py
Everything from the heading "Internal notes" to the end of the markdown file is left out of the page.
The header, navigation and footer come from about.html, so the page always matches the other pages.
Supported markdown: ## headings, tables, fenced code, "- " bullets, "> " notes, paragraphs, **bold**, `code`.
No inline style, script or event handler is produced.
"""
import html, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parents[3]
SITE = ROOT / "public/signal"
doc = (ROOT / "docs/TECHNICAL_DOCUMENTATION.md").read_text(encoding="utf-8")
lines = doc.split("\n")


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    return t


def slug(h):
    s = re.sub(r"[^a-z0-9]+", "-", re.sub(r"^\d+\.\s*", "", h.lower())).strip("-")
    return s or "section"


# ---- split into the title, the intro, and the sections (stop at Internal notes)
title = lines[0].lstrip("# ").strip()
sections, cur, intro = [], None, []
for ln in lines[1:]:
    if ln.startswith("## "):
        if ln[3:].strip().lower().startswith("internal notes"):
            break
        cur = {"h": ln[3:].strip(), "lines": []}
        sections.append(cur)
    elif cur is None:
        intro.append(ln)
    else:
        cur["lines"].append(ln)

intro_text = "\n".join(intro)
m = re.search(r"checked against the code on branch `([^`]+)` at commit `([^`]+)` \(([^)]+)\)", intro_text)
branch, commit, updated = (m.groups() if m else ("", "", ""))
# the first sentence of the intro is a note for the page builder, not for readers
intro_paras = [p.strip() for p in intro_text.split("\n\n") if p.strip() and not p.strip().startswith(">")]
lead = intro_paras[0] if intro_paras else ""
lead = re.sub(r"^Source text for the public page.*?\)\.\s*", "", lead, flags=re.S)
callouts = [p[1:].strip() for p in intro_text.split("\n") if p.startswith(">")]


def render_table(rows, cap):
    head = [c.strip() for c in rows[0].strip().strip("|").split("|")]
    out = ['<div class="table-scroll" tabindex="0" role="region" aria-label="%s (table, scrolls sideways)">' % html.escape(cap, quote=True),
           '<table class="stack"><caption>%s</caption><thead><tr>' % html.escape(cap)]
    out += ['<th scope="col">%s</th>' % inline(h) for h in head]
    out.append("</tr></thead><tbody>")
    for r in rows[2:]:
        cells = [c.strip() for c in r.strip().strip("|").split("|")]
        if len(cells) < len(head):
            print("WARNING: table row has %d cells, header has %d; padded with empty cells: %s" % (len(cells), len(head), r[:70]))
            cells += [""] * (len(head) - len(cells))
        if len(cells) != len(head):
            raise SystemExit("table row has %d cells, header has %d: %s" % (len(cells), len(head), r[:80]))
        out.append("<tr>" + "".join('<td data-label="%s">%s</td>' % (html.escape(re.sub(r"[`*]", "", h), quote=True), inline(c)) for h, c in zip(head, cells)) + "</tr>")
    out.append("</tbody></table></div>")
    return "\n".join(out)


code_n = [0]


def render_code(lang, body):
    code_n[0] += 1
    cid = "code-%d" % code_n[0]
    text = "\n".join(body)
    if lang == "text" and "You assess whether a researcher fits" in text:
        src, label = "factor_system", "System prompt (exact text)"
    elif lang == "text" and text.lstrip().startswith("<question>"):
        src, label = "user_prompt_template", "Message sent for each opportunity (exact shape)"
    else:
        src, label = None, "Data flow diagram, as a text drawing. The table in section 2 holds the same facts."
    out = ['<div class="codebox">']
    if src:
        out.append('<h3 id="%s-h">%s</h3>' % (cid, html.escape(label)))
        out.append('<pre tabindex="0" role="region" aria-labelledby="%s-h" data-source="%s"><code id="%s">%s</code></pre>' % (cid, src, cid, html.escape(text)))
        out.append('<div class="copyrow"><button type="button" class="btn ghost s copybtn" data-target="%s" aria-describedby="%s-h">Copy</button><span class="copystatus" role="status" aria-live="polite"></span></div>' % (cid, cid))
    else:
        out.append('<pre tabindex="0" role="region" aria-label="%s"><code id="%s">%s</code></pre>' % (html.escape(label, quote=True), cid, html.escape(text)))
    out.append("</div>")
    return "\n".join(out)


def render_body(sec):
    L, out, i, tn = sec["lines"], [], 0, 0
    while i < len(L):
        ln = L[i]
        if not ln.strip():
            i += 1
        elif ln.startswith("```"):
            lang = ln[3:].strip()
            body = []
            i += 1
            while not L[i].startswith("```"):
                body.append(L[i]); i += 1
            i += 1
            out.append(render_code(lang, body))
        elif ln.startswith("|"):
            rows = []
            while i < len(L) and L[i].startswith("|"):
                rows.append(L[i]); i += 1
            tn += 1
            first = re.sub(r"[`*]", "", rows[0].strip().strip("|").split("|")[0]).strip()
            out.append(render_table(rows, "%s, table %d (%s)" % (re.sub(r"^\d+\.\s*", "", sec["h"]), tn, first)))
        elif ln.startswith("- "):
            items = []
            while i < len(L) and L[i].startswith("- "):
                items.append("<li>%s</li>" % inline(L[i][2:])); i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
        elif ln.startswith(">"):
            out.append('<p class="notice">%s</p>' % inline(ln.lstrip("> ").strip())); i += 1
        else:
            para = [ln]
            i += 1
            while i < len(L) and L[i].strip() and not L[i].startswith(("```", "|", "- ", ">")):
                para.append(L[i]); i += 1
            out.append("<p>%s</p>" % inline(" ".join(para)))
    return "\n".join(out)


# ---- page shell from about.html
about = (SITE / "about.html").read_text(encoding="utf-8")
head = about[: about.index('<main id="main">')]
tail = about[about.index("<footer"):]
head = head.replace("<title>About | FORGE SIGNAL</title>", "<title>Technical documentation for reviewers | FORGE SIGNAL</title>")
head = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="How FORGE SIGNAL works, what it does with data, how it was checked, and what is not known, for technical reviewers.">', head)
head = head.replace('<link rel="stylesheet" href="app.css">', '<link rel="stylesheet" href="app.css">\n<link rel="stylesheet" href="technical.css">')
head = head.replace('data-page="about"', 'data-page="technical"').replace(' aria-current="page"', "")
tail = tail.replace('<script src="app.js"></script>', '<script src="app.js"></script>\n<script src="technical.js"></script>')

toc = "\n".join('    <li><a href="#%s">%s</a></li>' % (slug(s["h"]), html.escape(s["h"])) for s in sections)
body = []
for s in sections:
    sid = slug(s["h"])
    body.append('  <section id="%s" aria-labelledby="%s-h"><h2 id="%s-h">%s</h2>\n%s\n  </section>' % (sid, sid, sid, html.escape(s["h"]), render_body(s)))

meta = ""
if commit:
    meta = '<span>Last updated %s</span> <span>Checked against release <code>%s</code></span> ' % (html.escape(updated), html.escape(commit))
callout_html = "\n".join('  <p class="notice">%s</p>' % inline(c) for c in callouts)
page = head + '''<main id="main">
<section class="pagehead tech-head"><div class="wrap">
 <p class="eyebrow">For reviewers</p>
 <h1>%s</h1>
 <p class="lead">%s</p>
 <p class="tech-meta">%s<button type="button" class="btn ghost s" id="print">Print this page</button></p>
</div></section>

<div class="wrap tech-wrap">
 <nav class="tech-toc" aria-label="On this page">
  <details class="toc-details" open>
   <summary>On this page</summary>
   <ol>
%s
   </ol>
  </details>
 </nav>

 <div class="tech-body">
%s
%s
 </div>
</div>
</main>
''' % (html.escape(title), inline(lead), meta, toc, callout_html, "\n\n".join(body)) + tail
(SITE / "technical.html").write_text(page, encoding="utf-8")
print("wrote public/signal/technical.html: %d sections, %d code blocks" % (len(sections), code_n[0]))
