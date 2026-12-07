"""Query expansion (FORGE_QUERY_EXPANSION=on, registry retrieval only): one short model call proposes up to 20 extra search terms
for the research areas, to widen what BM25 retrieves. The terms are used for ranking ONLY: they are never shown to the model that
judges fit, never quoted, and never change a rating. They are recorded on the run. Any failure means no expansion, not a failed run."""
import json
import re

MAX_TERMS = 20
MAX_TERM_CHARS = 40
SYSTEM = ("You propose search terms for matching a researcher's work to funding announcements. Reply with JSON only: "
          '{"terms": ["...", "..."]}. No explanations.')


def prompt(profile) -> str:
    areas = "\n".join(f"- {a}" for a in (profile.get("lanes") or []))
    return ("Research areas:\n" + areas + "\n\nPropose up to 20 short terms or phrases (one to four words each) that funders' announcements "
            "might use for this work: synonyms, methods, disease or technology names, and funder vocabulary. Do not repeat the words of the "
            "research areas themselves. Reply with the JSON object only.")


def clean(raw_terms, lanes) -> list:
    """Plain words only: letters, digits, spaces and hyphens, at most 40 characters, no duplicates, at most 20."""
    seen, out = {a.lower() for a in (lanes or [])}, []
    for t in raw_terms if isinstance(raw_terms, list) else []:
        if not isinstance(t, str):
            continue
        t = re.sub(r"\s+", " ", re.sub(r"[^A-Za-z0-9 \-]", " ", t)).strip()
        if t and len(t) <= MAX_TERM_CHARS and t.lower() not in seen:
            seen.add(t.lower()); out.append(t)
        if len(out) >= MAX_TERMS:
            break
    return out


def propose(adapter, profile) -> tuple:
    """Return (terms, note). One call, no retry: a failed or unreadable answer is recorded and the search goes on without it."""
    try:
        raw = adapter.complete(SYSTEM, prompt(profile))
        s = str(raw).strip()
        s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s)
        terms = clean(json.loads(s).get("terms"), profile.get("lanes"))
    except Exception as e:
        return [], f"failed: {type(e).__name__}"
    return terms, f"{len(terms)} terms" if terms else "no usable terms"
