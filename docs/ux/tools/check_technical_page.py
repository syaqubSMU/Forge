#!/usr/bin/env python3
"""Release check for public/signal/technical.html (run from the repository root; needs no network and no model).

  python3 docs/ux/tools/check_technical_page.py [path/to/technical.html]

Checks, and exits 1 if any fails:
  1. no placeholder is left (any element with a data-todo attribute, or the words 'Placeholder:' / '[version]' / '[date]');
  2. every <pre data-source="..."> block equals its source in the repository, after collapsing white space:
       data-source="factor_system"  -> backend/app/adapters/base.py build_factor_system(rubric) with backend/rubrics/default.json
       data-source="user_prompt_template" -> build_prompt() filled with the placeholder sources used in the content file
       data-source="rubric"         -> backend/rubrics/default.json (parsed JSON, compared as JSON)
     an unknown data-source value fails, so a new block cannot be added without a source check;
  3. no secret-like string appears anywhere in the page (keys, tokens, connection strings, access codes, other email addresses);
  4. every h2 in docs/TECHNICAL_DOCUMENTATION.md (when that file exists) appears as a heading in the page;
  5. Content-Security-Policy readiness: the page has no inline <script>, no on*= event handler, no style= attribute, no <style>
     block and no javascript: address, and its own scripts do not set style attributes (setAttribute("style"), style: "..." in el()).
     The same scan is run over every other page and script in public/signal and printed as a REPORT; those findings do not
     change the exit code unless --strict is given (existing pages are reported, not fixed).
"""
import html, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
args = [a for a in sys.argv[1:] if not a.startswith('--')]
STRICT = '--strict' in sys.argv
page_path = pathlib.Path(args[0]) if args else ROOT / "public/signal/technical.html"
src = page_path.read_text(encoding="utf-8")
problems = []


def norm(t):
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


# 1. placeholders
if re.search(r"\bdata-todo\b", src):
    problems.append("placeholder elements (data-todo) are still in the page")
for w in ("Placeholder:", "[version]", "[date]"):
    if w in src:
        problems.append("placeholder text found: " + w)

# 2. source check of code blocks
sys.path.insert(0, str(ROOT / "backend"))
blocks = re.findall(r'<pre[^>]*data-source="([^"]+)"[^>]*>\s*<code[^>]*>(.*?)</code>\s*</pre>', src, flags=re.S)
if not blocks:
    problems.append("no <pre data-source=...> blocks found")
rubric = json.loads((ROOT / "backend/rubrics/default.json").read_text(encoding="utf-8"))
for key, body in blocks:
    text = html.unescape(re.sub(r"<[^>]+>", "", body))
    if key == "factor_system":
        from app.adapters.base import build_factor_system
        expected = build_factor_system(rubric)
        if norm(text) != norm(expected):
            problems.append("code block 'factor_system' differs from build_factor_system(rubric)")
    elif key == "user_prompt_template":
        from app.adapters.base import build_prompt
        expected = build_prompt(
            {"https://www.grants.gov/search-results-detail/<record id>": "<notice description>\n\n<notice eligibility text>",
             "researcher-profile": "Career stage: <stage>.\nEstablished research areas: <area 1>; <area 2>.\nPositioning rule: <rule>"},
            "<question>")
        if norm(text) != norm(expected):
            problems.append("code block 'user_prompt_template' differs from build_prompt() with the placeholder sources")
    elif key == "rubric":
        try:
            same = json.loads(text) == rubric
        except ValueError:
            same = False
        if not same:
            problems.append("code block 'rubric' is not the same JSON as backend/rubrics/default.json")
    else:
        problems.append("code block has an unknown data-source: " + key)

# 3. secret-like strings
visible = html.unescape(re.sub(r"<[^>]+>", " ", src)) + "\n" + src
patterns = {
    "Anthropic or OpenAI style key": r"\bsk-[A-Za-z0-9_-]{16,}",
    "GitHub token": r"\bgh[pousr]_[A-Za-z0-9]{20,}",
    "AWS access key id": r"\bAKIA[0-9A-Z]{16}\b",
    "bearer token": r"\bBearer\s+[A-Za-z0-9._-]{16,}",
    "access code (fsa_...)": r"\bfsa_[A-Za-z0-9_-]{8,}",
    "connection string": r"\b(postgres(ql)?|mysql|mongodb|redis)://\S+",
    "private key block": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "key or token assignment": r"\b(api[_-]?key|secret|token|password|passwd|admin_token|forge_salt)\s*[:=]\s*[\"']?[A-Za-z0-9/+_.-]{12,}",
    "long hex or base64 run": r"(?<![A-Za-z0-9])[A-Fa-f0-9]{40,}(?![A-Za-z0-9])",
}
for name, pat in patterns.items():
    for m in re.finditer(pat, visible):
        problems.append("secret-like string (%s): %s..." % (name, m.group(0)[:12]))
        break
allowed_mail = set()   # the page publishes no email address at all
for m in set(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", visible)):
    if m.lower() not in allowed_mail:
        problems.append("email address in the page (none is allowed): " + m)

# 4. headings from the content file
doc = ROOT / "docs/TECHNICAL_DOCUMENTATION.md"
if doc.exists():
    page_heads = {norm(re.sub(r"<[^>]+>", "", h)).lower() for h in re.findall(r"<h2[^>]*>(.*?)</h2>", src, flags=re.S)}
    for line in doc.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            if line[3:].strip().lower().startswith("internal notes"):
                break   # the page builder leaves this section out
            h = line[3:].strip().lower()
            if h not in page_heads:
                problems.append("heading from TECHNICAL_DOCUMENTATION.md missing in the page: " + line[3:].strip())

# 5. Content-Security-Policy readiness
def csp_findings(text, is_js=False):
    out = []
    if not is_js:
        for m in re.finditer(r"<script\b([^>]*)>", text, flags=re.I):
            if not re.search(r"\bsrc\s*=", m.group(1)):
                out.append("inline <script> block")
        n = len(re.findall(r"<style\b", text, flags=re.I))
        if n: out.append("%d <style> block(s)" % n)
        n = len(re.findall(r"<[a-zA-Z][^>]*\s(?:style)\s*=", text))
        if n: out.append("%d style= attribute(s)" % n)
        n = len(re.findall(r"<[a-zA-Z][^>]*\son[a-z]+\s*=", text))
        if n: out.append("%d inline event handler(s)" % n)
        n = len(re.findall(r"(?:href|src|action)\s*=\s*[\"']\s*javascript:", text, flags=re.I))
        if n: out.append("%d javascript: address(es)" % n)
    else:
        n = len(re.findall(r"setAttribute\(\s*[\"']style[\"']", text))
        if n: out.append("%d setAttribute(\"style\") call(s)" % n)
        n = len(re.findall(r"[\{,]\s*style\s*:\s*[\"']", text))
        if n: out.append("%d style: \"...\" attribute(s) built in JS" % n)
        n = len(re.findall(r"\.innerHTML\s*=|insertAdjacentHTML|document\.write\(|\beval\(|new Function\(", text))
        if n: out.append("%d innerHTML/eval-style call(s)" % n)
        n = len(re.findall(r"\bon[a-z]+\s*=\s*[\"']", text))
        if n: out.append("%d on*= attribute string(s) in JS" % n)
    return out

for f in csp_findings(src):
    problems.append("CSP: " + f)
own_js = page_path.parent / "technical.js"
if own_js.exists():
    for f in csp_findings(own_js.read_text(encoding="utf-8"), is_js=True):
        problems.append("CSP (technical.js): " + f)

report = []
site = ROOT / "public/signal"
for f in sorted(site.glob("*.html")) + sorted(site.glob("*.js")):
    if f.name in (page_path.name, "technical.js", "mock-data.js", "recorded-run.js"):
        continue
    for item in csp_findings(f.read_text(encoding="utf-8"), is_js=f.suffix == ".js"):
        report.append("%s: %s" % (f.name, item))
if report:
    print("CSP REPORT (existing pages and scripts; not failures%s):" % (" unless --strict" if not STRICT else ""))
    for r in report:
        print("   * " + r)
    if STRICT:
        problems += ["CSP (existing): " + r for r in report]

if problems:
    print("technical page check: FAILED")
    for p in problems:
        print(" - " + p)
    sys.exit(1)
print("technical page check: OK (%d code block(s) match their source)" % len(blocks))
