"""One run, end to end (PRD FR-1 to FR-12): live pull -> shortlist -> screen -> cited judgment.

Division of labour, per the hard rules:
  * plain code  : paging, dates, the deadline window, the prefilter, the tier calculation
  * the model   : factor values and eligibility, each with an exact quote
  * the validator: rejects any quote not found in its source
Nothing about an opportunity is stored outside the run log.
"""
import os
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor, wait

from . import rubric as R
from .adapters.base import judge_fit
from .schemas import SchemaError
from . import retrieval
from .sources import grants_gov as gg
from .sources.registry import window_group
from .validator import validate_factors

# One cap on simultaneous model calls for the whole process, however many runs are in flight. Per process: with
# several server workers each has its own, so the demo runs one worker.
MODEL_MAX_CONCURRENT = max(1, int(os.environ.get("FORGE_MODEL_MAX_CONCURRENT", "16")))
_model_slots = threading.BoundedSemaphore(MODEL_MAX_CONCURRENT)

STOP = set("a an and are as at be by for from in into of on or that the their to with within using use via "
           "data new based study research approach approaches method methods program programs project projects "
           "support supports supporting include includes including section sec will may must".split())


def terms(texts) -> set:
    """Crude stem set, used ONLY to rank which opportunities are worth paying to screen.
    It is a cost control, never a fit judgment: the tier comes from the rubric."""
    out = set()
    for w in re.sub(r"[^a-z0-9 ]", " ", " ".join(texts).lower()).split():
        if len(w) >= 4 and w not in STOP:
            out.add(re.sub(r"(ing|ed|ies|es|s|ion|al|ity)$", "", w))
    return out


def profile_text(profile: dict) -> str:
    """The researcher evidence the model must quote. Supplied per run; never stored (hard rule 1)."""
    parts = []
    if profile.get("career_stage"):
        parts.append(f"Career stage: {profile['career_stage']}.")
    if profile.get("lanes"):
        parts.append("Established research areas: " + "; ".join(profile["lanes"]) + ".")
    for rule in profile.get("positioning_rules") or []:
        parts.append(f"Positioning rule: {rule}")
    return "\n".join(parts)


def rank_candidates_overlap(details, profile, limit):
    """The original ranking: shared stems with the profile text. Kept only as the baseline for the retrieval check."""
    pt = terms([profile_text(profile)])
    scored = []
    for d in details:
        shared = pt & terms([d.get("title", ""), d.get("description", "")])
        scored.append((-len(shared), d.get("close_date") or gg.date.max, d.get("source_record_id", ""), d, sorted(shared)))
    scored.sort(key=lambda x: (x[0], x[1], x[2]))
    ranked = [(d, sh) for _, _, _, d, sh in scored[:limit]]
    return ranked, max(0, len(details) - len(ranked))


def rank_candidates(details, profile, limit, extra_terms=()):
    """BM25 over title and text against the research areas (app/retrieval.py). Records sharing no term with the
    research areas (or, when query expansion is on, with its terms) are never sent to the model. Ties go to the nearest deadline.
    Returns (ranked, skipped_for_cap, no_overlap) where ranked is [(detail, matched_terms)]."""
    q = retrieval.query_text(profile)
    idx = retrieval.BM25([(d.get("title", ""), " ".join(x for x in (d.get("description"), d.get("eligibility_text")) if x))
                          for d in details])
    extra = " ".join(extra_terms or ())                # query expansion (ranking only); half the weight of the research areas' own terms
    scores = idx.scores(q, extra)
    order = sorted(range(len(details)), key=lambda i: (-scores[i], details[i].get("close_date") or gg.date.max,
                                                       details[i].get("source_record_id", "")))
    hits = [i for i in order if scores[i] > 0]
    top = hits[:limit]
    ranked = [(details[i], idx.matched_terms(i, q)) for i in top]
    if extra:                                          # which expansion terms a candidate matched, kept apart from the research areas' own terms
        ranked = [({**details[i], "expansion_matched": [t for t in idx.matched_terms(i, extra) if t not in sh]}, sh) for i, (_, sh) in zip(top, ranked)]
    return ranked, max(0, len(hits) - len(ranked)), len(details) - len(hits)


def run_match(db, run_id, adapter, settings, profile, question, lister=None, detailer=None, refresher=None, expansion_terms=()) -> dict:
    """Execute one run. Source and model failures are recorded, never silently dropped."""
    lister = lister or gg.list_opportunities
    detailer = detailer or gg.fetch_details
    t0 = time.time()
    rubric = db.published_rubric() or R.load(__import__("os").path.join(__import__("os").path.dirname(__file__), "..", "rubrics", "default.json"))

    statuses = tuple(settings.get("opportunity_statuses") or ("posted",))
    listed = lister(statuses, timeout=settings["source_timeout_s"], cache_ttl_minutes=settings["cache_ttl_minutes"])
    # Reading the stored copy is free, so every record in the window is ranked. The cap only guards live pulls,
    # where each record is a network request; there it would otherwise cut by nearest deadline before relevance.
    is_local = getattr(detailer, "is_local", None)
    cap = None if (is_local and is_local()) else settings["max_detail_fetches"]
    short = gg.shortlist(listed, horizon_months=settings["horizon_months"],
                         include_undated=settings["include_undated_deadlines"], limit=cap,
                         no_gate=bool(settings.get("retrieval_no_date_gate")))
    details, failures = detailer([r["source_record_id"] for r in short],
                                 timeout=settings["source_timeout_s"], concurrency=settings["source_concurrency"])
    source_status = {r["source_record_id"]: r.get("status") for r in short}
    list_sponsor = {r["source_record_id"]: (r.get("sponsor") or "").strip() for r in short}
    for d in details:
        d.setdefault("source_status", source_status.get(d.get("source_record_id")))
        # The search list names the agency. The detail record's agency field is sometimes a contact person's
        # name or empty, so the list's name wins and the detail's is only the fallback.
        d["sponsor"] = list_sponsor.get(d.get("source_record_id")) or d.get("sponsor", "")
    for f in failures:
        db.add_source_failure(run_id, f.get("source_record_id", ""), f.get("error", ""))

    ranked, skipped, no_overlap = rank_candidates(details, profile, settings["max_judgments"], extra_terms=expansion_terms)
    if refresher is not None:                        # registry retrieval: the best candidates are read fresh before they are judged
        ranked, reread_failures = refresher(ranked)
        for f in reread_failures:
            db.add_source_failure(run_id, f.get("source_record_id", ""), f.get("error", ""))
        failures = list(failures) + reread_failures
    prof_text = profile_text(profile)
    results = []
    prepared = []
    t_start_judging = time.time()
    for d, shared in ranked:
        opp_id = d["url"]
        sources = {opp_id: "\n\n".join(x for x in (d.get("description"), d.get("eligibility_text")) if x),
                   "researcher-profile": prof_text}
        db.add_source(run_id, opp_id, d["url"], R.version({"t": sources[opp_id]}))
        prepared.append((d, shared, opp_id, sources))

    # Model calls run in a bounded thread pool; the database is only touched from this thread, in ranked order,
    # so the log and the result order do not depend on which call finishes first.
    cancelled = threading.Event()                    # set at the judging deadline: queued calls must not start a paid call

    def call(item):
        try:
            with _model_slots:
                if cancelled.is_set():
                    return None, "model call timed out (judging budget)", True
                return judge_fit(adapter, item[3], question, rubric), None, False
        except SchemaError as e:
            return None, f"model output invalid: {e}", False
        except Exception as e:                       # rate limit after retries, timeout, refusal: never a key in the text
            return None, f"model call failed: {type(e).__name__}", True

    workers = max(1, min(int(settings.get("judge_concurrency") or 1), 16, len(prepared) or 1))
    deadline = float(settings.get("judge_deadline_s") or 0)
    pool = ThreadPoolExecutor(max_workers=workers)
    futures = [pool.submit(call, p) for p in prepared]
    wait(futures, timeout=deadline or None)
    cancelled.set()
    usage_at_deadline = dict(adapter.total_usage)         # calls finishing after this are not counted in the run's totals
    outcomes = []
    for f in futures:
        if f.done():
            outcomes.append(f.result())
        else:                                        # past the time budget: stop waiting, record it, move on
            f.cancel()
            outcomes.append((None, f"model call timed out (judging budget {int(deadline)} s)", True))
    pool.shutdown(wait=False, cancel_futures=True)
    t_judged = time.time()
    model_failures = call_failures = 0
    for (d, shared, opp_id, sources), (fj, err, was_call) in zip(prepared, outcomes):
        if err:
            model_failures += 1
            call_failures += was_call
            db.add_source_failure(run_id, opp_id, err)
            continue
        checked = validate_factors(fj, sources, rubric)
        tier = R.evaluate(rubric, checked["factors"])
        for name, cites in checked["factor_citations"].items():
            for c in cites:
                db.add_citation(run_id, c.source_id, c.quote, True, f"factor:{name}")
        for c in checked["eligibility_citations"]:
            db.add_citation(run_id, c.source_id, c.quote, True, "eligibility")
        for f in checked["failed_citations"]:
            db.add_citation(run_id, f["source_id"], f["quote"], False, "quote not found in source")
        row = {
            "title": d["title"], "sponsor": d["sponsor"], "number": d["number"], "url": d["url"],
            "close_date": d["close_date"].isoformat() if d.get("close_date") else None,
            "source_status": d.get("source_status"),
            "funder_type": d.get("funder_type", "federal"), "found_by": d.get("found_by"), "deadline_checked": d.get("deadline_checked"),
            "cost_sharing": d.get("cost_sharing"),
            "days_to_deadline": gg.days_until(d.get("close_date")),
            "award_floor": d.get("award_floor"), "award_ceiling": d.get("award_ceiling"),
            "currency_flags": d.get("currency_flags", []),
            "related_opportunity_ids": d.get("related_opportunity_ids", []),
            "tier": tier.tier, "fit": tier.word, "eligibility": checked["eligibility"],
            "rationale": checked["rationale"],
            "how_calculated": {"factors": checked["factors"], "rules_fired": tier.rule_ids,
                               "reasons": tier.rules, "adjustments": checked["adjustments"]},
            "citations": [{"source_id": c.source_id, "quote": c.quote, "for": name}
                          for name, cs in checked["factor_citations"].items() for c in cs]
                         + [{"source_id": c.source_id, "quote": c.quote, "for": "eligibility"}
                            for c in checked["eligibility_citations"]],
            "failed_citation_count": len(checked["failed_citations"]),
            "prefilter_shared_terms": shared,
        }
        if expansion_terms:
            row["matched_expansion_terms"] = d.get("expansion_matched") or []   # found through a proposed term, not the research areas' words
        if settings.get("retrieval_mode") == "registry":
            row["window_group"] = window_group(d.get("close_date"), settings["horizon_months"])   # grouping only: the window no longer gates
            row["text_source"] = d.get("reread") or "stored"          # "live" = read fresh for this run; "stored" = the stored copy
        if tier.word is not None:                      # Excluded stays in the log, not in results
            results.append(row)
        db.add_match(run_id, row)
    results.sort(key=lambda r: ({"High": 0, "Medium": 1, "Low": 2}.get(r["fit"], 3),
                                r["days_to_deadline"] if r["days_to_deadline"] is not None else 10 ** 6))
    return {"results": results, "counters": {
        "opportunities_listed": len(listed), "in_horizon": len(short), "details_fetched": len(details),
        "judged": len(ranked) - model_failures, "model_failures": model_failures, "model_call_failures": call_failures, "not_judged_due_to_cap": skipped, "no_term_overlap": no_overlap, "source_failures": len(failures),
        "latency_ms": int((time.time() - t0) * 1000),
        "judging_ms": int((t_judged - t_start_judging) * 1000), "judge_concurrency": workers,
        "input_tokens": usage_at_deadline.get("input_tokens", 0),
        "output_tokens": usage_at_deadline.get("output_tokens", 0)}}
