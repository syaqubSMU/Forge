/* Shared rendering for the FORGE SIGNAL interface.
   Live: the pages call the engine's API. Recorded: one real earlier run (recorded-run.js), clearly labelled.
   All text is inserted as text nodes, never as HTML: opportunity text is sponsor-supplied. */
(function () {
  "use strict";
  var CFG = window.SIGNAL || { live: false, api: "" };
  var LIVE = !!CFG.live;               // true: talk to the API; false: show the recorded run only
  /* Any copy without an engine (GitHub Pages, the design-review preview) is a demonstration (decision D7): a blank guided search
     runs a simulated search, then the recorded run is shown as clearly labelled demonstration results. */
  var DEMO = !LIVE;
  var DEMO_KEY = "signal.demo";        // the last simulated search's label, this tab only
  function urlFlag(re) { return re.test(location.search); }
  var M = window.MOCK || {};
  var RUN_KEY = "signal.run";          // the latest run, kept in this browser tab only
  var RMODE = false;                   // true while a page shows the recorded run
  function isLive() { return LIVE && !RMODE; }
  /* The recorded example is an address, never a mode (F1): results, deadlines and the alert draft show it only with
     ?example=recorded. It never reads or writes your draft or your search, and nothing about it is kept in the tab. */
  var WORKSPACE = /^(results|calendar|review)$/.test(document.body.getAttribute("data-page") || "");
  var ON_EXAMPLE = WORKSPACE && urlFlag(/[?&]example=recorded\b/);
  try { sessionStorage.removeItem("signal.mode"); } catch (e) { /* older copies remembered the example in the tab */ }

  function api(path, opts) {
    opts = opts || {};
    return fetch((CFG.api || "") + path, {
      method: opts.method || "GET",
      headers: Object.assign(opts.body ? { "Content-Type": "application/json" } : {}, opts.headers || {}),
      body: opts.body ? JSON.stringify(opts.body) : undefined,
      signal: opts.signal
    }).then(function (r) {
      return r.text().then(function (t) {
        var j = null; try { j = t ? JSON.parse(t) : null; } catch (e) { j = null; }
        if (!r.ok) {
          var d = j && j.detail;
          if (Array.isArray(d)) d = d.map(function (x) { return x.msg; }).join("; ");
          else if (d && typeof d === "object") d = d.message || d.code || null;
          if (!d && (r.status === 413 || r.status === 411)) d = "That request is too large. Shorten the research areas or the project description and try again.";
          var er = new Error(d || ("The server answered " + r.status + ".")); er.status = r.status;
          if (j && j.detail && typeof j.detail === "object" && !Array.isArray(j.detail) && typeof j.detail.code === "string") er.code = j.detail.code;
          if (j && j.detail && typeof j.detail === "object" && j.detail.recorded_example === true) er.recorded = true;
          throw er;
        }
        return j;
      });
    }, function (e) {
      if (e && e.name === "AbortError") throw e;
      var ne = new Error("The SIGNAL server could not be reached. Check your connection and try again."); ne.network = true; throw ne;
    });
  }
  function readRun() { try { return JSON.parse(sessionStorage.getItem(RUN_KEY) || "null"); } catch (e) { return null; } }
  function saveRun(o) { try { sessionStorage.setItem(RUN_KEY, JSON.stringify(o)); } catch (e) { /* private mode: the run just is not remembered */ } }

  function el(tag, attrs, kids) {
    var n = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      if (k === "class") n.className = attrs[k]; else n.setAttribute(k, attrs[k]);
    });
    (kids || []).forEach(function (c) { if (c != null) n.appendChild(typeof c === "string" ? document.createTextNode(c) : c); });
    return n;
  }
  function $(id) { return document.getElementById(id); }
  function clear(n) { while (n && n.firstChild) n.removeChild(n.firstChild); }
  function money(v) { return v == null ? null : "$" + Number(v).toLocaleString("en-US"); }
  function dateLong(iso) {
    if (!iso) return null;
    var p = String(iso).split("-");
    return new Date(+p[0], +p[1] - 1, +p[2]).toLocaleDateString("en-US", { year: "numeric", month: "short", day: "numeric" });
  }
  function monthLabel(iso) { var p = String(iso).split("-"); return new Date(+p[0], +p[1] - 1, 1).toLocaleDateString("en-US", { year: "numeric", month: "long" }); }
  function pad2(n) { return (n < 10 ? "0" : "") + n; }
  function dayStart(d) { return new Date(d.getFullYear(), d.getMonth(), d.getDate()); }
  function isoDay(d) { return d.getFullYear() + "-" + pad2(d.getMonth() + 1) + "-" + pad2(d.getDate()); }
  function parseDay(iso) { var p = String(iso).split("-"); return new Date(+p[0], +p[1] - 1, +p[2]); }
  function daysUntil(iso) { return Math.round((parseDay(iso) - dayStart(new Date())) / 864e5); }
  function addDays(iso, k) { var d = parseDay(iso); d.setDate(d.getDate() + k); return isoDay(d); }
  function orNot(v, word) { return v == null || v === "" ? el("span", { class: "nostate" }, [word || "Not specified"]) : document.createTextNode(String(v)); }
  function sentence(m) { m = String(m || "").trim(); return /[.!?]$/.test(m) ? m : m + "."; }   // a server message ends its own sentence
  function plural(n, one, many) { return n + " " + (n === 1 ? one : (many || one + "s")); }
  function factorLabel(k) { var t = String(k).replace(/_/g, " ").replace(/\bpi\b/gi, "PI"); return t.charAt(0).toUpperCase() + t.slice(1); }

  /* ---------------------------------------------------------------- status vocabulary
     Fit and eligibility always carry words; the meter and the symbols are shapes, so colour is never the only signal. */
  /* the fit word only; the rubric tier is shown and explained in "How this fit was calculated" (owner decision B-19) */
  function fitLabel(r) {
    if (!r.fit) return el("span", { class: "fit excluded" }, ["Set aside"]);
    return el("span", { class: "fit " + r.fit.toLowerCase() }, [el("span", { class: "meter", "aria-hidden": "true" }, [el("i"), el("i"), el("i")]), r.fit]);
  }
  function eligLabel(e) {
    var c = e === "Eligible" ? "yes" : e === "Not eligible" ? "no" : "check";
    return el("span", { class: "elig " + c }, [e || "Needs verification"]);
  }
  function statusText(r) {
    if (r.status) return r.status;
    if (r.source_status) return r.source_status.charAt(0).toUpperCase() + r.source_status.slice(1);
    return null;
  }
  function awardText(r) {
    if (r.amount) return String(r.amount);
    if (r.award_floor != null && r.award_ceiling != null && r.award_floor !== r.award_ceiling) return money(r.award_floor) + " to " + money(r.award_ceiling);
    if (r.award_ceiling != null) return "Up to " + money(r.award_ceiling);
    if (r.award_floor != null) return "From " + money(r.award_floor);
    return null;
  }
  function daysText(r) {
    if (r.days_to_deadline == null) return null;
    if (r.passed || r.days_to_deadline < 0) return "Passed";
    if (r.days_to_deadline === 0) return "Today";
    return plural(r.days_to_deadline, "day") + " left";
  }

  /* links go only to Grants.gov, or to a page the server itself read for this search (a funder-list page, or a Texas government page from the web search; the server's own
     record url, never an address found in sponsor text); anything else is shown as plain text */
  function safeUrl(u) {
    if (typeof u !== "string") return null;
    if (/^https:\/\/www\.grants\.gov\//.test(u)) return u;
    return /^https:\/\//.test(u) && (M.results || []).some(function (r) { return r.url === u && r.funder_type && r.funder_type !== "federal"; }) ? u : null;
  }
  function funderTypeText(r) { return r.funder_type === "foundation" ? "Foundation (funder list)" : r.funder_type === "state" ? (r.found_by === "web search" ? "Texas state (web search)" : "State (funder list)") : null; }
  function isProfile(c) { return c.source_id === "researcher-profile"; }

  function citationBlock(c, r) {
    var prof = isProfile(c);
    var src = prof ? el("span", {}, ["From your entries for this search"])
      : !safeUrl(c.source_id) ? el("span", {}, ["Official source (link not shown)"])
      : el("a", { href: c.source_id, rel: "noopener noreferrer", target: "_blank", "aria-label": "Official source for " + (r && r.number ? r.number : "this opportunity") + " (opens in a new tab)" }, ["Official source"]);
    var when = (M.retrieved_at || "").slice(0, 10);
    return el("div", { class: "quote" + (prof ? " input" : ""), role: "group", "aria-label": factorLabel(c["for"]) + " evidence" }, [
      el("span", { class: "for-tag" }, [factorLabel(c["for"])]),
      el("q", {}, [c.quote]),
      el("span", { class: "src" }, [src, prof ? null : el("span", {}, ["Retrieved " + (dateLong(when) || "today")])])
    ]);
  }

  function howCalculated(r) {
    var h = r.how_calculated || {}, d = el("details", { class: "calc" });
    d.appendChild(el("summary", {}, ["How this fit was calculated"]));
    var body = el("div", { class: "body" });
    body.appendChild(el("p", { class: "hint" }, ["The model reported these factor values with quotes. The rating is calculated from the published rubric, not chosen by the model."]));
    var kv = el("dl", { class: "kv" });
    if (r.tier) { kv.appendChild(el("dt", {}, ["Rubric tier"])); kv.appendChild(el("dd", {}, [r.tier + (r.fit ? ", shown as " + r.fit : "")])); }
    Object.keys(h.factors || {}).forEach(function (k) {
      kv.appendChild(el("dt", {}, [factorLabel(k)]));
      kv.appendChild(el("dd", {}, [String(h.factors[k])]));
    });
    body.appendChild(kv);
    var ul = el("ul", { class: "rule-list" });
    (h.reasons || []).forEach(function (reason, i) {
      ul.appendChild(el("li", {}, [reason + " ", el("span", { class: "pill" }, ["Rule " + ((h.rules_fired || [])[i] || "not stated")])]));
    });
    body.appendChild(ul);
    (h.adjustments || []).forEach(function (a) { body.appendChild(el("div", { class: "adjust" }, ["Adjusted: " + a])); });
    if (r.failed_citation_count) {
      body.appendChild(el("div", { class: "adjust" }, [plural(r.failed_citation_count, "quote") +
        " could not be found in the source and " + (r.failed_citation_count === 1 ? "was" : "were") + " discarded. Unsupported claims never raise a rating."]));
    }
    if ((r.prefilter_shared_terms || []).length) {
      body.appendChild(el("p", { class: "hint" },
        ["Shortlisted because these terms appear in both your entries and the announcement: " +
         r.prefilter_shared_terms.join(", ") + ". The shortlist only decides which announcements are read; it is not the fit judgment."]));
    }
    d.appendChild(body);
    return d;
  }

  /* fixed wording keyed to the eligibility value and flags; never written by the model */
  function yourCheck(r) {
    var t = r.eligibility === "Eligible"
      ? "Confirm the deadline and the eligibility wording on the sponsor page before any outreach."
      : r.eligibility === "Not eligible"
        ? "A stated restriction may exclude this researcher. Read the quoted sentence and the sponsor page before ruling it out."
        : "The announcement does not clearly say who may apply. Read the eligibility section on the sponsor page, or ask the program officer.";
    var fl = (r.flags || []).join(" ").toLowerCase();
    if (fl.indexOf("limited") >= 0) t += " Limited submission: ask your research office about the internal selection.";
    if (fl.indexOf("invitation") >= 0) t += " Invitation only: contact the program officer.";
    if (r.status === "Rolling") t += " Rolling program: confirm the topic with the program officer.";
    return t;
  }

  /* ---------------------------------------------------------------- shell */
  var WIDE = function () { return window.matchMedia("(min-width: 1280px)").matches; };
  function shellState() {
    var chip = $("sys-status");
    if (chip) {
      if (RMODE) { chip.textContent = DEMO_RUN ? "Demonstration" : "Recorded example"; chip.setAttribute("data-state", "recorded"); }
      else if (isLive()) { chip.textContent = "Sources: Grants.gov, funder list, Texas web search"; chip.setAttribute("data-state", "live"); }
      else if (DEMO) { chip.textContent = "Demonstration"; chip.setAttribute("data-state", "recorded"); }
    }
    var hasRun = RMODE || !!(readRun() && readRun().response);
    if (DEMO && readDemo()) {
      hasRun = true;
      document.querySelectorAll("[data-run-link] a").forEach(function (a) { a.setAttribute("href", "results.html?demo=1"); });
    }
    document.querySelectorAll("[data-run-link]").forEach(function (n) { n.hidden = !hasRun; });
  }

  /* the search's name: a researcher, the start of a project description, or the topics */
  function searchName() {
    var p = M.profile || {}, lanes = p.lanes || ((((M.recorded_run || {}).input_sent || {}).profile || {}).lanes) || [];
    if (p.type !== "project" && p.type !== "keywords") return p.investigator || "";
    var s = lanes[0] || ""; if (!s) return "";
    s = "\u201c" + (s.length > 60 ? s.slice(0, 60) + "\u2026" : s) + "\u201d";
    return p.type === "project" ? "the project " + s : s;
  }
  /* a result's address in Results (#r=<key>); _rank is its place among the rated results */
  function rowKey(r) { return String(r.number || "n" + r._rank); }
  /* workspace header: which search these views belong to (live, demonstration or the recorded example) */
  function shellContext() {
    var c = $("shell-context"); if (!c || !M) return;
    var parts;
    if (DEMO_RUN) { var d = readDemo(); parts = ["Demonstration", d && d.label]; }
    else if (RMODE) parts = ["Recorded example", (M.profile || {}).investigator, dateLong(((M.recorded_run || {}).recorded_at || "").slice(0, 10))];
    else {
      var hz = (M.settings || {}).horizon_months;
      parts = [searchName() || "Your search", hz && "next " + hz + " months", M.retrieved_at && "read " + dateLong(String(M.retrieved_at).slice(0, 10))];
    }
    parts = parts.filter(Boolean);
    c.textContent = "";
    c.appendChild(el("b", {}, [parts[0]]));
    if (parts.length > 1) c.appendChild(document.createTextNode(" \u00b7 " + parts.slice(1).join(" \u00b7 ")));
    c.hidden = false;
    var rl = $("runid-line"), rid = M.run_id || (M.recorded_run || {}).run_id;   // one search, one Run ID on all three views
    if (rl && rid) { rl.textContent = (RMODE && !DEMO_RUN ? "Recorded example, Run ID " : "Run ID ") + rid + ". Quote it if you contact the administrator about this search."; rl.hidden = false; }
  }
  /* Start new search: one search per tab, so ask before its results are replaced (decision D2) */
  function clearSearch() { [DRAFT_KEY, RUN_KEY, DEMO_KEY].forEach(function (k) { try { sessionStorage.removeItem(k); } catch (e) { /* nothing kept */ } }); }
  /* phones: one Menu for the workspace actions (D3); Escape closes it and returns focus */
  function wireShellMenu() {
    var b = $("shell-menu"), hdr = b && b.closest(".site-header"); if (!b) return;
    function set(open) { hdr.classList.toggle("menu-open", open); b.setAttribute("aria-expanded", String(open)); }
    b.addEventListener("click", function () { set(b.getAttribute("aria-expanded") !== "true"); });
    hdr.addEventListener("keydown", function (e) { if (e.key === "Escape" && b.getAttribute("aria-expanded") === "true") { set(false); b.focus(); } });
  }
  function wireNewSearch() {
    var a = $("new-search"); if (!a) return;
    a.addEventListener("click", function (e) {
      var held = (readRun() && readRun().response) || readDemo();
      if (!held) { clearSearch(); return; }
      e.preventDefault();
      confirmFirst(a, "Start a new search?", "This replaces the results in this tab. Download the CSV first if you need them.",
        "Start new search", "Keep these results", function () { clearSearch(); location.href = a.getAttribute("href"); });
    });
  }
  /* ask before anything is discarded; the safe choice has focus */
  function confirmFirst(from, title, text, yes, no, onYes) {
    if (!window.HTMLDialogElement) { onYes(); return; }
    var ok = el("button", { type: "button", class: "btn", value: "yes" }, [yes]);
    var keep = el("button", { type: "button", class: "btn secondary", value: "keep", autofocus: "" }, [no]);
    var dlg = el("dialog", { class: "confirm", "aria-labelledby": "cf-h", "aria-describedby": "cf-p" }, [
      el("h2", { id: "cf-h" }, [title]), el("p", { id: "cf-p" }, [text]), el("div", { class: "btn-row" }, [ok, keep])]);
    function done(go) { dlg.close(); dlg.parentNode.removeChild(dlg); if (go) onYes(); else from.focus(); }
    ok.addEventListener("click", function () { done(true); });
    keep.addEventListener("click", function () { done(false); });
    dlg.addEventListener("cancel", function (e) { e.preventDefault(); done(false); });   // Esc keeps everything
    document.body.appendChild(dlg); dlg.showModal(); keep.focus();
  }

  function noRun(message) {
    document.querySelectorAll("[data-run-content]").forEach(function (w) { w.hidden = true; });
    var nav = document.querySelector(".runnav"); if (nav) nav.hidden = true;
    ["edit-search", "rerun-search", "new-search"].forEach(function (id) { var n = $(id); if (n) n.hidden = true; });
    var host = $("run-main") || document.querySelector("main");
    host.appendChild(el("div", { class: "status none" }, [el("h1", { class: "sr" }, [document.title.split(" | ")[0]]),
      el("h2", {}, ["No search in this tab"]),
      el("p", {}, [message || "Results last only while the tab they were made in is open; files you downloaded still work. Start a search, or explore an example."]),
      el("div", { class: "btn-row" }, [el("a", { class: "btn", href: "match.html" }, ["Find funding"]),
        el("a", { class: "btn secondary", href: "results.html?example=recorded" }, ["Explore an example"])])]));
  }

  var RANKS = { "High only": ["High"], "Medium and above": ["High", "Medium"], "All": ["High", "Medium", "Low"], "Low and above": ["High", "Medium", "Low"] };

  /* the saved run plus the engine's calendar for it, shaped like the recorded run the pages were built on */
  function loadLive() {
    var saved = readRun();
    if (!saved || !saved.response) return Promise.resolve(null);
    var resp = saved.response, inp = saved.input || {};
    return api("/api/runs/" + encodeURIComponent(resp.run_id) + "/calendar").then(function (cal) {
      var byUrl = {};
      Object.keys(cal.groups).forEach(function (g) { cal.groups[g].forEach(function (r) { byUrl[r.url] = r; }); });
      var keep = RANKS[inp.minfit] || RANKS["All"];
      var results = resp.results.filter(function (r) { return keep.indexOf(r.fit) >= 0; }).map(function (r) {
        var c = byUrl[r.url] || {};
        ["status", "flags", "internal_deadline", "amount", "next_action"].forEach(function (k) { if (c[k] != null) r[k] = c[k]; });
        if (r.close_date && r.days_to_deadline == null) { r.days_to_deadline = daysUntil(r.close_date); r.passed = r.days_to_deadline < 0; }
        return r;
      });
      return { run_id: resp.run_id, profile: { investigator: inp.name || "", lanes: inp.lanes || [], type: inp.type },
               settings: { lead_time_days: cal.lead_days, horizon_months: inp.horizon || null }, retrieved_at: resp.retrieved_at, counters: resp.counters,
               results: results, excluded_count: resp.results.filter(function (r) { return !r.fit; }).length,
               source_failures: resp.source_failures || [], source: resp.source, hidden_by_filter: resp.results.filter(function (r) { return r.fit && keep.indexOf(r.fit) < 0; }).length,
               screened_at: saved.savedAt };
    });
  }

  function lines(id) { return ($(id).value || "").split("\n").map(function (x) { return x.trim(); }).filter(Boolean); }
  function firstNumber(text, fallback) { var m = /(\d+)/.exec(text || ""); return m ? +m[1] : fallback; }

  /* ---------------------------------------------------------------- run status
     The server does not report steps, so there are no step ticks: an elapsed timer and honest wording only. */
  function say(msg) { var n = $("runsay"); if (n) n.textContent = msg; }
  function reveal(n) { if (n && n.scrollIntoView) n.scrollIntoView({ block: "center" }); }
  function fmtTime(sec) { var m = Math.floor(sec / 60), r = sec % 60; return m ? m + " min " + r + " s" : r + " s"; }
  var FIELD_HINT = { "pi-name": "pi-name-hint", lanes: "lanes-hint", abstract: "abstract-hint", kw: "kw-hint" };
  function clearInvalid() {
    document.querySelectorAll(".field-err").forEach(function (n) { n.parentNode.removeChild(n); });
    document.querySelectorAll("[aria-invalid]").forEach(function (n) {
      if (n.id === "access-code") return;
      n.removeAttribute("aria-invalid");
      if (FIELD_HINT[n.id]) n.setAttribute("aria-describedby", FIELD_HINT[n.id]); else n.removeAttribute("aria-describedby");
    });
  }
  /* required fields: checked when the person leaves a field they have typed in, cleared as soon as it is fixed */
  var REQUIRED = { "pi-name": "Enter the researcher\u2019s name.", lanes: "Enter at least one research area to help us identify relevant funding opportunities.",
                   abstract: "Paste a project description.", kw: "Enter at least one topic." };
  function unmark(id) {
    var f = $(id), e = $(id + "-err"); if (e) e.parentNode.removeChild(e);
    f.removeAttribute("aria-invalid");
    if (FIELD_HINT[id]) f.setAttribute("aria-describedby", FIELD_HINT[id]); else f.removeAttribute("aria-describedby");
    if (!document.querySelector("#runform [aria-invalid]:not(#access-code)")) $("runerror").hidden = true;
  }
  function inlineValidation() {
    Object.keys(REQUIRED).forEach(function (id) {
      var f = $(id), touched = false; if (!f) return;
      f.addEventListener("input", function () { touched = true; if (f.getAttribute("aria-invalid") && f.value.trim()) unmark(id); });
      f.addEventListener("blur", function () { if (touched && !f.value.trim() && !f.getAttribute("aria-invalid")) markInvalid(id, REQUIRED[id]); });
    });
  }
  function markInvalid(id, msg) {
    var f = $(id); if (!f) return null;
    f.setAttribute("aria-invalid", "true");
    var eid = id + "-err";
    f.setAttribute("aria-describedby", eid + (FIELD_HINT[id] ? " " + FIELD_HINT[id] : ""));
    f.parentNode.insertBefore(el("p", { class: "field-err", id: eid }, [msg]), f.nextSibling);
    return f;
  }
  /* act: "retry" (Try again) when nothing about the entries is wrong, "edit" (Edit search) when they are; limits offer the example */
  function showError(head, msg, act) {
    var err = $("runerror"); clear(err); say("");          // the alert speaks; the "Search started" status must not linger
    err.appendChild(el("h2", {}, [head])); err.appendChild(el("p", {}, [msg]));
    if (act) {
      var b = el("button", { class: "btn s", type: "button" }, [act === "edit" ? "Edit search" : "Try again"]);
      b.addEventListener("click", act === "edit"
        ? function () { err.hidden = true; if (GOTO) GOTO("details"); }
        : function () { err.hidden = true; $("runbtn").click(); });
      err.appendChild(el("div", { class: "btn-row" }, [b]));
    }
    err.hidden = false; $("progress").hidden = true; $("done").hidden = true;
  }
  function showDone(count, note, runId) {
    $("progress").hidden = true; $("runerror").hidden = true;
    var done = $("done");
    $("donecount").textContent = plural(count, "funding opportunity", "funding opportunities");
    $("donenote").textContent = note || "";
    var rid = $("donerun"); if (rid) { rid.hidden = !runId; rid.textContent = runId ? "Run ID " + runId + ". Quote it if you contact the administrator about this search." : ""; }
    done.hidden = false; reveal(done);
    var next = done.querySelector("a.btn"); (next || done).focus();     // one Enter from here opens the results
    say("Search finished. " + plural(count, "funding opportunity", "funding opportunities") + " rated.");
    shellState();
  }

  var DEMO_RUN = false;                 // set on load: a results page opened from a simulated search
  function readDemo() { try { return JSON.parse(sessionStorage.getItem(DEMO_KEY) || "null"); } catch (e) { return null; } }
  /* demo: links between a run's pages keep ?demo=1 or ?example=recorded, including links drawn later (detail panel) */
  function carryState(param) {
    var pagesRe = /^(results|calendar|review)\.html/;
    document.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest("a[href]"); if (!a) return;
      var h = a.getAttribute("href"); if (!pagesRe.test(h) || h.indexOf(param) >= 0) return;
      var parts = h.split("#"), base = parts[0].split("?")[0];
      a.setAttribute("href", base + "?" + param + (parts[1] ? "#" + parts[1] : ""));
    }, true);
  }
  function demoNotice() {
    var ul = document.querySelector(".privacy ul"); if (!ul) return;
    document.querySelectorAll(".privacy .live-only").forEach(function (n) { n.parentNode.removeChild(n); });
    ul.insertBefore(el("li", {}, [el("strong", {}, ["Demonstration."]), " Nothing you enter leaves this browser and nothing is logged. Find funding runs a simulated search, then shows a recorded example\u2019s results, not results for your entries."]), ul.firstChild);
    var h = $("runhint"); if (h) h.textContent = "The simulated search takes a few seconds. Nothing is sent or submitted.";
  }
  /* demo: the same progress panel as a live search, stepping through what a live search does; no request is made */
  function demoRun(input, iv, btn, stopped) {
    var steps = ["Reading announcements in your deadline window", "Shortlisting by terms shared with your entries", "Reading the closest announcements in full",
                 "Checking every quote against its source", "Rating fit from the published rubric"];
    var prog = $("progress"), note = prog.querySelector("p:not([id])"), i = 0;
    if (note) note.textContent = "Demonstration: these steps are simulated and no announcements are read. A live search takes one to two minutes.";
    clearInterval(iv);
    var label = input.type === "pi_name" ? input.name : input.type === "project" ? "a project description" : (input.lanes[0] || "topics");
    var gl = $("g-lead"); if (gl) gl.textContent = "Simulating a search for " + label + ". A live search would read federal opportunities, the funders on the office\u2019s list and Texas state agency pages.";
    (function next() {
      if (stopped()) {
        showError("You stopped the demonstration", "Nothing was searched. Your entries are still here.", "retry");
        btn.disabled = false; if (RUNHOOK) RUNHOOK("error"); return;
      }
      if (i < steps.length) { $("runtimer").textContent = "Step " + (i + 1) + " of " + steps.length + ": " + steps[i]; say(steps[i] + "."); i++; setTimeout(next, 1100); return; }
      try { sessionStorage.setItem(DEMO_KEY, JSON.stringify({ label: String(label).slice(0, 80), at: new Date().toISOString() })); } catch (e) { /* the address still carries the demo */ }
      var go = $("done").querySelector("a.btn"); if (go) go.setAttribute("href", "results.html?demo=1");
      $("donehead").textContent = "Demonstration finished";
      btn.disabled = false;
      showDone((M.results || []).length || 7, " These are a recorded example\u2019s results, shown for the demonstration. They were not generated from your entries.");
      if (RUNHOOK) RUNHOOK("done");
    })();
  }


  /* ---------------------------------------------------------------- guided search: one decision at a time
     The steps only show, hide and check the fields liveRun() reads; the request it sends is unchanged. */
  var RUNHOOK = null;                    // the guided shell follows the search: running, done or error
  var GOTO = null;                       // opens a step of the guided search (Edit search from an error)
  var DRAFT_KEY = "signal.draft";        // the form as typed, kept in this browser tab only (owner decision)
  var DRAFT_FIELDS = ["pi-name", "lanes", "rules", "abstract", "kw", "lead", "minfit"];
  var STEPS = ["type", "details", "criteria", "review"];
  var AT = "";                         // the step reached, kept with the draft so Find funding reopens it
  /* each step answers: what to provide (lead), why SIGNAL needs it (why), what happens next and that answers stay editable (after) */
  var AGAIN = " You can go back to any step; your entries stay in this tab.";
  var GUIDE = {
    type: ["What are you seeking funding for?", "Choose a starting point for your funding search.", "It decides what announcements are compared against.", "Next: the details of the researcher, project or topics." + AGAIN],
    details: {
      "p-pi": ["Tell us about the researcher.", "The researcher\u2019s name and established research areas, in their own words.", "SIGNAL checks announcements only against the areas you enter. It never infers new ones.", "Next: the deadline window and other criteria." + AGAIN],
      "p-project": ["What is the research project about?", "An abstract or a short summary of aims and methods.", "SIGNAL reads the description as written. It does not pick out key terms or add research characteristics.", "Next: the deadline window and other criteria." + AGAIN],
      "p-keywords": ["What research topics are you exploring?", "Topics or keywords, separated by commas.", "An exploratory search: results show what mentions these topics, not what fits a particular person.", "Next: the deadline window and other criteria." + AGAIN]
    },
    criteria: ["Refine your funding search.", "Set the deadline window, or continue with the defaults.", "Only announcements closing in this window are read, which keeps a search to one or two minutes.", "Next: check everything before you search." + AGAIN],
    review: ["Ready to find funding?", "Check your entries. Nothing is searched until you choose Find funding.", "Edit any group to change it; you return here afterwards.", "A search takes one to two minutes. Results open with the quoted evidence behind each rating."]
  };
  /* the engine's own limits (backend RunIn): characters per field, or [lines, characters per line] */
  var LIMITS = { "pi-name": [4000], abstract: [4000], kw: [4000], lanes: [40, 300], rules: [20, 600] };
  function pick(name) { var r = document.querySelector('input[name="' + name + '"]:checked'); return r ? r.value : ""; }
  function modePanel() { var r = document.querySelector("[data-panel]:checked"); return r ? r.getAttribute("data-panel") : ""; }
  function n0(v) { return Number(v).toLocaleString("en-US"); }
  function saveDraft() {
    var d = { mode: pick("mode"), stage: pick("stage"), horizon: pick("horizon"), step: AT };
    DRAFT_FIELDS.forEach(function (id) { var f = $(id); if (f) d[id] = f.value; });
    try { sessionStorage.setItem(DRAFT_KEY, JSON.stringify(d)); } catch (e) { /* private mode: the draft is not kept */ }
  }
  function restoreDraft() {
    var d = null; try { d = JSON.parse(sessionStorage.getItem(DRAFT_KEY) || "null"); } catch (e) { d = null; }
    if (!d) return;
    if (STEPS.indexOf(d.step) >= 0) AT = d.step;
    DRAFT_FIELDS.forEach(function (id) { var f = $(id); if (f && typeof d[id] === "string") f.value = d[id]; });
    ["mode", "stage", "horizon"].forEach(function (n) {
      document.querySelectorAll('input[name="' + n + '"]').forEach(function (r) { if (r.value === d[n]) r.checked = true; });
    });
  }
  function fieldProblem(id) {
    var f = $(id), v = f.value.trim(), lim = LIMITS[id];
    if (REQUIRED[id] && !v) return REQUIRED[id];
    if (lim.length === 1 && v.length > lim[0]) return "Shorten this to " + n0(lim[0]) + " characters or fewer. It is now " + n0(v.length) + ".";
    if (lim.length === 2) {
      var ls = lines(id);
      if (ls.length > lim[0]) return "Use at most " + lim[0] + " lines. There are now " + ls.length + ".";
      if (ls.some(function (l) { return l.length > lim[1]; })) return "Keep each line to " + lim[1] + " characters or fewer.";
    }
    return null;
  }
  function detailFields() { var p = modePanel(); return p === "p-pi" ? ["pi-name", "lanes", "rules"] : p === "p-project" ? ["abstract"] : ["kw"]; }
  function complete(step) {
    if (step === "type") return !!modePanel();
    if (step === "details") return !!modePanel() && detailFields().every(function (id) { return !fieldProblem(id); });
    return true;
  }
  function reached(step) { for (var i = 0; i < STEPS.indexOf(step); i++) if (!complete(STEPS[i])) return false; return true; }

  function guided(form) {
    var cur = "type", editing = false, main = document.querySelector(".gshell"), q = $("g-q"), lead = $("g-lead"), msg = $("g-msg");
    function listNode(items) { return el("ul", { class: "rv-list" }, items.map(function (t) { return el("li", {}, [t]); })); }
    function renderReview() {
      var host = $("review-list"), p = modePanel(); clear(host);
      function group(title, step, rows) {
        var b = el("button", { type: "button", class: "btn quiet s" }, ["Edit", el("span", { class: "sr" }, [" " + title.toLowerCase()])]);
        b.addEventListener("click", function () { editing = true; show(step, true); });   // from Review: Continue returns there
        var dl = el("dl", { class: "rv-dl" });
        rows.forEach(function (r) { if (r[1] == null || r[1] === "") return; dl.appendChild(el("dt", {}, [r[0]])); dl.appendChild(el("dd", {}, [r[1]])); });
        host.appendChild(el("section", { class: "rv" }, [el("div", { class: "rv-h" }, [el("h3", {}, [title]), b]), dl]));
      }
      group("Search type", "type", [["Seeking funding for", { "p-pi": "A researcher", "p-project": "A research project", "p-keywords": "Research topics" }[p]]]);
      if (p === "p-pi") {
        var rules = lines("rules");
        group("Researcher", "details", [["Name", $("pi-name").value.trim()], ["Research areas", listNode(lines("lanes"))],
          ["Career stage", pick("stage")], ["Positioning rules", rules.length ? listNode(rules) : "None"]]);
      } else if (p === "p-project") {
        var a = $("abstract").value.trim();
        group("Project", "details", [["Description", a.length > 280 ? a.slice(0, 280).trim() + "…" : a], ["Length", n0(a.length) + " characters"]]);
      } else group("Topics", "details", [["Topics", $("kw").value.trim()]]);
      group("Search criteria", "criteria", [["Deadline window", pick("horizon")], ["Funding sources", "Federal (Grants.gov), the funder list and a Texas state web search"],
        ["Internal deadline", firstNumber($("lead").value, 14) + " days before each sponsor deadline"], ["Show results rated", $("minfit").value]]);
    }
    function steps(i) {
      $("g-steps").querySelectorAll("li").forEach(function (li, k) {
        var s = li.getAttribute("data-for"), lab = li.getAttribute("data-label") || li.textContent.replace(/^\d+/, "").trim();
        li.setAttribute("data-label", lab); clear(li);
        li.className = k < i ? "done" : k === i ? "current" : "todo";
        li.appendChild(el("span", { class: "gs-n", "aria-hidden": "true" }, [k < i ? "" : String(k + 1)]));
        if (k < i) {
          var b = el("button", { type: "button", class: "gs-l" }, [lab, el("span", { class: "sr" }, [", completed"])]);
          b.addEventListener("click", function () { if (cur === "review") editing = true; show(s, true); });
          li.appendChild(b);
        } else li.appendChild(el("span", k === i ? { class: "gs-l", "aria-current": "step" } : { class: "gs-l" }, [lab]));
      });
      $("g-count").textContent = "Step " + (i + 1) + " of " + STEPS.length + " \u00b7 " + $("g-steps").querySelectorAll("li")[i].getAttribute("data-label");
    }
    function show(step, focus, fromHistory) {
      cur = AT = step; main.setAttribute("data-step", step);
      if (modePanel()) saveDraft();
      STEPS.forEach(function (s) { $("step-" + s).hidden = s !== step; });
      var p = modePanel() || "p-pi", i = STEPS.indexOf(step);
      document.querySelectorAll(".input-panel").forEach(function (pn) { pn.hidden = pn.id !== p; });
      var g = step === "details" ? GUIDE.details[p] : GUIDE[step];
      q.textContent = g[0]; lead.textContent = g[1]; $("g-why").textContent = g[2] || ""; $("g-after").textContent = g[3] || "";
      steps(i);
      $("g-back").hidden = i === 0; $("g-next").hidden = step === "review"; $("runbtn").hidden = step !== "review";
      if (step === "review") editing = false;
      $("g-next").textContent = editing ? "Return to review" : "Continue";
      msg.textContent = "";
      if (step === "review") renderReview();
      if (!fromHistory && location.hash !== "#" + step) history[focus ? "pushState" : "replaceState"](null, "", "#" + step);
      if (focus) { window.scrollTo(0, 0); q.focus(); }
    }
    function next() {
      if (cur === "type" && !modePanel()) {
        msg.textContent = "Choose what you are seeking funding for to continue.";
        if (!$("type-err")) {                                     // C-04: the error sits with the options too
          var fs = $("step-type").querySelector("fieldset");
          fs.insertBefore(el("p", { class: "field-err", id: "type-err" }, ["Choose what you are seeking funding for to continue."]), fs.querySelector(".options"));
          fs.setAttribute("aria-describedby", "type-err");
        }
        document.querySelector('input[name="mode"]').focus(); return;
      }
      if (cur === "details") {
        clearInvalid();
        var bad = detailFields().map(function (id) { var m = fieldProblem(id); return m ? markInvalid(id, m) : null; }).filter(Boolean);
        if (bad.length) { msg.textContent = bad.length === 1 ? "One field needs attention." : bad.length + " fields need attention."; bad[0].focus(); return; }
      }
      show(editing && reached("review") ? "review" : STEPS[STEPS.indexOf(cur) + 1], true);
    }
    function advState() {
      var n = ($("lead").selectedIndex !== 0 ? 1 : 0) + ($("minfit").value !== "All" ? 1 : 0), s = $("adv-state");
      s.textContent = n ? n + " changed from the defaults" : "defaults in use"; s.classList.toggle("changed", !!n);
    }
    function counter() {
      var n = $("abstract").value.length, c = $("abstract-count");
      c.textContent = n0(n) + " of 4,000 characters" + (n > 4000 ? ", " + n0(n - 4000) + " over the limit" : "");
      c.classList.toggle("over", n > 4000);
    }
    function summary() {
      var p = modePanel(), what = p === "p-pi" ? "the research areas you entered for " + $("pi-name").value.trim()
        : p === "p-project" ? "your project description" : "your topics";
      return "Checking federal opportunities closing in the " + pick("horizon").replace(/^Next/, "next") + ", the funders on the office\u2019s list and Texas state agency pages, against " + what + ".";
    }

    $("g-next").addEventListener("click", next);
    $("start-over").addEventListener("click", function () {   // the only control that discards entries (D2)
      var b = this;
      confirmFirst(b, "Start over?", "This clears everything you entered for this search. Results you already have stay until you search again.",
        "Clear my entries", "Keep my entries", function () { try { sessionStorage.removeItem(DRAFT_KEY); } catch (e) { /* nothing kept */ } location.replace("match.html"); });
    });
    $("g-back").addEventListener("click", function () { show(STEPS[STEPS.indexOf(cur) - 1], true); });
    $("g-again").addEventListener("click", function () { main.removeAttribute("data-run"); $("done").hidden = true; show("review", true); });
    form.addEventListener("input", function () { saveDraft(); advState(); counter(); });
    form.addEventListener("change", function (e) {
      saveDraft(); advState();
      if (e.target.name === "mode") { clearInvalid(); $("runerror").hidden = true; msg.textContent = ""; var te = $("type-err"); if (te) { te.parentNode.removeChild(te); te = $("step-type").querySelector("fieldset"); te.removeAttribute("aria-describedby"); } }   // entries in other modes are kept, never sent
    });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (cur !== "review") { next(); return; }                                 // Enter in a field means Continue
      if (!reached("review")) { show(complete("type") ? "details" : "type", true); next(); return; }
      liveRun(form);
    });
    window.addEventListener("popstate", function () {
      var h = location.hash.slice(1);
      if (main.getAttribute("data-run") === "running") { history.replaceState(null, "", "#" + cur); return; }
      if (STEPS.indexOf(h) >= 0 && reached(h)) show(h, true, true); else history.replaceState(null, "", "#" + cur);
    });
    GOTO = function (s) { main.removeAttribute("data-run"); show(s, true); };
    RUNHOOK = function (state) {
      if (state === "running") { main.setAttribute("data-run", "running"); q.textContent = "Searching for funding"; lead.textContent = summary(); q.focus(); }   // the button it came from is hidden now
      else if (state === "done") { main.setAttribute("data-run", "done"); q.textContent = "Your search is finished"; lead.textContent = "Open the results to see each rating and the sentence it rests on. Your entries and results stay in this tab until you close it."; }
      else { main.removeAttribute("data-run"); show("review", false); $("runerror").focus(); }
    };

    advState(); counter();
    /* a Home card answers Step 1 (D1): set the type, keep any other entries, open Step 2 */
    var start = (location.search.match(/[?&]for=(pi|project|keywords)\b/) || [])[1];
    if (start) { form.querySelector('input[name="mode"][value="' + start + '"]').checked = true; history.replaceState(null, "", "match.html#details"); }
    var h = location.hash.slice(1) || AT;   // Find funding (no step in the address) reopens the step reached
    show(STEPS.indexOf(h) >= 0 && reached(h) ? h : "type", false);
    /* Rerun search (L2): the same entries at Step 4, with what running again costs; nothing is sent until Find funding */
    var rn = $("rerun-note"), held = readRun();
    if (rn && /[?&]rerun=1\b/.test(location.search) && held && held.response && cur === "review") rn.hidden = false;
  }

  function liveRun(form) {
    var btn = $("runbtn"), prog = $("progress"), stop = $("stopwait");
    if (btn.disabled) return;                                             // no duplicate submissions
    var picked = document.querySelector("[data-panel]:checked"), panel = picked ? picked.getAttribute("data-panel") : "p-pi";
    var horizon = firstNumber(pick("horizon"), 3);
    var body = { options: { horizon_months: horizon, lead_time_days: firstNumber($("lead").value, 14) } };
    var input = { minfit: $("minfit").value, funders: "Federal, funder list and Texas web search", horizon: horizon, name: "", lanes: [], type: "" };
    clearInvalid(); $("runerror").hidden = true; $("done").hidden = true;
    var rn0 = $("rerun-note"); if (rn0) rn0.hidden = true;
    var dup0 = $("rec-offer"); if (dup0) dup0.hidden = false;

    var bad = [];
    if (panel === "p-pi") {
      var name = $("pi-name").value.trim(), lanes = lines("lanes");
      if (!name) bad.push(markInvalid("pi-name", REQUIRED["pi-name"]));
      if (!lanes.length) bad.push(markInvalid("lanes", REQUIRED.lanes));
      body.input_type = "pi_name"; body.input_text = name;
      body.profile = { career_stage: pick("stage") || "Not stated", lanes: lanes, positioning_rules: lines("rules") };
      input.name = name; input.lanes = lanes; input.type = "pi_name";
    } else if (panel === "p-project") {
      var abs = $("abstract").value.trim();
      if (!abs) bad.push(markInvalid("abstract", REQUIRED.abstract));
      body.input_type = "project"; body.input_text = abs; body.profile = { career_stage: "", lanes: [], positioning_rules: [] };
      input.lanes = [abs.slice(0, 160)]; input.type = "project";
    } else {
      var kw = $("kw").value.trim();
      if (!kw) bad.push(markInvalid("kw", REQUIRED.kw));
      body.input_type = "keywords"; body.input_text = kw; body.profile = { career_stage: "", lanes: [], positioning_rules: [] };
      input.lanes = [kw]; input.type = "keywords";
    }
    bad = bad.filter(Boolean);
    if (bad.length) {
      showError(bad.length === 1 ? "One field needs attention" : bad.length + " fields need attention",
                "Fix the highlighted " + (bad.length === 1 ? "field" : "fields") + ", then choose Find funding again. Nothing was searched.");
      bad[0].focus(); return;
    }

    var t0 = Date.now(), ac = window.AbortController ? new AbortController() : null, over = false;
    if (RUNHOOK) RUNHOOK("running");
    prog.hidden = false; btn.disabled = true; stop.hidden = !ac; reveal(prog);
    var rw0 = $("runwake"), st0 = $("runstill"), rb0 = $("runrecbtn"); if (rw0) rw0.hidden = true; if (st0) { st0.hidden = true; st0.textContent = ""; } if (rb0) rb0.hidden = true;
    say("Search started. This can take a minute or more.");
    function tick() {
      var sec = Math.round((Date.now() - t0) / 1000);
      $("runtimer").textContent = "Elapsed " + fmtTime(sec);
      if (sec > 0 && sec % 30 === 0) say("Still searching. " + fmtTime(sec) + " so far.");
      var rw = $("runwake"); if (rw && ENGINE.pending && Date.now() - ENGINE.t0 >= 8000) rw.hidden = false;   // keyed to the health check only, never to how long the search takes
      var st = $("runstill"), rb = $("runrecbtn");
      if (st && sec >= 20) {
        st.hidden = false;
        st.textContent = sec >= 60 ? "Still working. You can keep waiting or look at the recorded example. Leaving does not cancel the search: it may still finish and count against today's limit."
                                   : "Still working. A search can take longer when several people search at once.";
      }
      if (rb && sec >= 60 && rb.hidden) { rb.hidden = false; say("Still working. You can keep waiting or look at the recorded example."); }
    }
    tick(); var iv = setInterval(tick, 1000);
    stop.onclick = function () { over = true; if (ac) ac.abort(); };
    var recbtn = $("runrecbtn"); if (recbtn) recbtn.onclick = function () { over = true; if (ac) ac.abort(); chooseRecorded(); };
    if (DEMO) { demoRun(input, iv, btn, function () { return over; }); return; }

    api("/api/runs", { method: "POST", body: body, headers: codeHeaders(), signal: ac ? ac.signal : undefined }).then(function (resp) {
      saveRun({ input: input, response: resp, savedAt: new Date().toISOString() });
      var keep = RANKS[input.minfit] || RANKS["All"];
      var n = resp.results.filter(function (r) { return keep.indexOf(r.fit) >= 0; }).length;
      var note = n === 0 ? " Nothing was rated at or above your setting; the results page explains why." : "";
      var gaps = coverageGaps(resp.source, resp.counters);
      note += " Read for this search: Grants.gov, the office\u2019s funder list and a Texas state web search." + (gaps ? " " + gaps : "");
      if (resp.access && typeof resp.access.remaining === "number") {
        ACC.remaining = resp.access.remaining;
        note += " " + plural(ACC.remaining, "live search", "live searches") + " left on this code.";
        if (ACC.required || ACC.open) renderAccess("accepted", null, false);
      }
      showDone(n, note, resp.run_id);
    }, function (e) {
      if (over || (e && e.name === "AbortError")) {
        showError("You stopped waiting", "The search may still finish on the server and appear in the run log; it was not cancelled. Your entries are still here.", "retry");
      } else if (accessRunError(e) || publicLimitError(e)) {
        /* shown by accessRunError or publicLimitError */
      } else if (e.status === 413 || e.status === 411 || e.status === 400 || e.status === 422) {
        showError(e.status === 400 || e.status === 422 ? "Check your entries" : "Request too large", e.message, "edit");
      } else if (e.status === 429) {
        showError("Search limit reached", sentence(e.message) + " Your entries are still here."); offerInError();
      } else if (e.status === 502) {
        // every model call failed or every answer was unreadable: not the same as "no results"
        showError("Nothing could be rated", sentence(e.message) + " No results were saved. Your entries are still here. The recorded example shows what a completed search looks like.", "retry");
        offerInError();
      } else if (e.status === 503) {
        if (e.code === "budget_reached") { showError("Live searches are paused", e.message); offerInError(); }
        // ponytail: the daily cap answers with plain text and no code; matched by its wording until the server sends a code
        else if (/daily search limit/i.test(e.message || "")) { showError("Daily search limit reached", e.message); offerInError(); }
        else { showError("Service not available", sentence(e.message) + " Your entries are still here.", "retry"); offerInError(); }
      } else if (e.status === 409) {
        showError("Search not started", e.message); offerInError();
      } else {
        showError("The search did not finish", e.network ? "The SIGNAL server could not be reached. Your entries are still here. Check your connection, then choose Find funding again." : e.message, "retry");
      }
      reveal($("runerror"));
    }).then(function () {
      clearInterval(iv);
      if (RUNHOOK) RUNHOOK($("done").hidden ? "error" : "done");
      if (!ACC.required && !(ACC.open && getCode())) { btn.disabled = false; return; }
      btn.disabled = true;                                   // held until the server says what the code can still do
      return checkAccess(null, true, true);                  // after a success or any error: the server's count is the truth
    });
  }

  /* ---------------------------------------------------------------- tester access code
     Kept in this tab only (sessionStorage, else memory), sent only in the X-Access-Code header,
     never put in a URL, never shown back, never written to the page or console. */
  var CODE_KEY = "signal.code", memCode = "", ACC = { required: false, state: "unknown", remaining: null, expires: null };
  function getCode() { try { var v = sessionStorage.getItem(CODE_KEY); if (v) return v; } catch (e) { /* use memory */ } return memCode; }
  function setCode(v) { memCode = v || ""; try { if (v) sessionStorage.setItem(CODE_KEY, v); else sessionStorage.removeItem(CODE_KEY); } catch (e) { /* memory only */ } }
  function codeHeaders() { var c = getCode(); return c ? { "X-Access-Code": c } : {}; }

  var ACCESS_HEAD = {
    missing: "Access code needed",
    invalid: "Access code not accepted",
    expired: "Access code expired",
    revoked: "Access code withdrawn",
    allowance_used: "No live searches left on this code",
    too_many_attempts: "Search not started",
    run_in_progress: "Search not started"
  };
  var NEED_FIX = "Fix the access code, or choose Search without a code.";

  /* Codes required: the card is always shown and the search waits for an accepted code.
     Open demo window (server says required:false): searching works without a code; the card is a small link.
     A code that is sent is always honoured by the server, so a wrong code is shown as a problem and the page
     never quietly falls back to a public search: the person chooses "Search without a code" themselves. */
  function renderAccess(kind, msg, focus) {
    var host = $("access"); if (!host) return;
    clear(host); host.hidden = false;
    var runBtn = $("runbtn"), need = $("runneed");
    function setRun(enabled, why) { if (runBtn) runBtn.disabled = !enabled; if (need) { need.hidden = !why; need.textContent = why || ""; } }
    host.className = "card"; host.setAttribute("data-kind", kind);
    if (kind === "collapsed") {
      host.className = "access-collapsed";
      var h0 = el("h2", { id: "access-head", class: "sr", tabindex: "-1" }, ["Access code"]);
      var open = el("button", { class: "linkbtn", type: "button" }, ["I have an access code"]);
      open.addEventListener("click", function () { renderAccess("entry", null, true); });
      host.appendChild(h0); host.appendChild(el("p", {}, [document.createTextNode("No access code needed today; searches without one are limited each day. "), open]));
      setRun(true); return;
    }
    var ok = kind === "accepted";
    var title = ok ? "Access code accepted" : kind === "entry" ? "Access code" : (ACCESS_HEAD[kind] || "Access code");
    var head = el("h2", { id: "access-head", tabindex: "-1" }, [title]);
    host.appendChild(head);
    if (ok) {
      var parts = [];
      if (ACC.remaining != null) parts.push(plural(ACC.remaining, "live search", "live searches") + " left");
      if (ACC.expires) parts.push("valid until " + dateLong(String(ACC.expires).slice(0, 10)));
      host.appendChild(el("p", {}, ["Your code is saved for this tab only." + (parts.length ? " " + parts.join(", ") + "." : "")]));
      var forget = el("button", { class: "btn secondary s", type: "button" }, ["Forget code"]);
      forget.addEventListener("click", function () { setCode(""); ACC.remaining = null; ACC.expires = null; renderAccess(ACC.open ? "collapsed" : "missing", null, true); });
      host.appendChild(el("div", { class: "btn-row mt1" }, [forget]));
      setRun(ACC.remaining !== 0, ACC.remaining === 0 ? "This code has no live searches left." : "");
    } else {
      var text = kind === "entry" ? "Enter your access code to use its live searches. Searches without a code are limited each day."
                                  : (msg || "Live searches are for approved testers. Enter your access code, or look at the recorded example.");
      host.appendChild(el("p", { class: "hint" }, [text]));
      if (kind !== "too_many_attempts" && kind !== "run_in_progress") {
        var f = el("div", { class: "field w-m" });
        var inp = el("input", { type: "password", id: "access-code", name: "access-code", autocomplete: "off", spellcheck: "false", autocapitalize: "off" });
        f.appendChild(el("label", { for: "access-code" }, ["Access code"]));
        f.appendChild(inp);
        f.appendChild(el("p", { class: "hint", id: "access-hint" }, ["Starts with fsa_. Kept in this tab only."]));
        inp.setAttribute("aria-describedby", "access-hint");
        if (kind === "invalid") inp.setAttribute("aria-invalid", "true");
        host.appendChild(f);
        var show = el("button", { class: "btn secondary s", type: "button", "aria-pressed": "false" }, ["Show code"]);
        show.addEventListener("click", function () {
          var on = inp.type === "password"; inp.type = on ? "text" : "password";
          show.setAttribute("aria-pressed", on ? "true" : "false");      // the label stays "Show code"; aria-pressed carries the state
        });
        var use = el("button", { class: "btn s", type: "button" }, ["Use this code"]);
        function go() { var v = inp.value.trim(); if (!v) { renderAccess(ACC.open ? "entry" : "missing", "Enter your access code first.", true); return; } checkAccess(v); }
        use.addEventListener("click", go);
        inp.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); go(); } });
        host.appendChild(el("div", { class: "btn-row" }, [use, show]));
      }
      var row = el("div", { class: "btn-row" });
      var rec = el("button", { class: "btn quiet s", type: "button" }, ["Explore an example"]);
      rec.addEventListener("click", chooseRecorded);
      if (ACC.open) {
        var pub = el("button", { class: "btn quiet s", type: "button" }, [kind === "entry" ? "I don’t have a code" : "Search without a code"]);
        pub.addEventListener("click", function () { setCode(""); ACC.remaining = null; ACC.expires = null; renderAccess("collapsed", null, true); });
        row.appendChild(pub);
      }
      row.appendChild(rec);
      host.appendChild(row);
      if (ACC.open) setRun(kind === "entry", kind === "entry" ? "" : NEED_FIX);
      else setRun(false, "Enter an access code first.");
    }
    if (focus) head.focus();
  }

  function openIdle() {            // open window, no code in use
    ACC.open = true; ACC.required = false; ACC.remaining = null; ACC.expires = null;
    renderAccess("collapsed", null, false); offerRecorded();
  }

  function checkAccess(typed, quiet, afterRun) {
    var code = typed != null ? typed : getCode();
    var sayN = $("accessay"); if (sayN && !quiet) sayN.textContent = "Checking the code.";
    return api("/api/access/check", { headers: code ? { "X-Access-Code": code } : {} }).then(function (r) {
      if (sayN) sayN.textContent = "";
      if (r && r.required === false && r.remaining == null) {          // open window and no code sent
        if (afterRun && ACC.open) { var rb0 = $("runbtn"); if (rb0) rb0.disabled = false; return; }
        openIdle(); return;
      }
      ACC.open = r.required === false; ACC.required = !ACC.open;
      setCode(code); ACC.remaining = r.remaining; ACC.expires = r.expires_at; renderAccess("accepted", null, typed != null);
    }, function (e) {
      if (sayN) sayN.textContent = "";
      if (e.status === 403 || e.status === 429) {
        if (!ACC.open) ACC.required = true;
        if (typed == null && e.code === "missing") { renderAccess("missing", e.message, false); offerRecorded(); return; }
        var hadSaved = typed == null && !!getCode();
        if (e.code === "expired" || e.code === "revoked" || e.code === "allowance_used") setCode("");
        else if (e.code === "invalid" && typed == null) setCode("");
        if (e.code !== "too_many_attempts") { ACC.remaining = null; ACC.expires = null; }
        renderAccess(e.code || "invalid", e.message, typed != null);
        if (hadSaved && !ACC.open) {
          api("/api/access/check").then(function (r2) { if (r2 && r2.required === false) { ACC.open = true; ACC.required = false; renderAccess(e.code || "invalid", e.message, false); } }, function () { /* stay in the stricter state */ });
        }
        return;
      }
      if (afterRun) { var rb = $("runbtn"); if (rb) rb.disabled = ACC.remaining === 0; return; }
      ACC.required = false; ACC.open = false;       // the check itself failed: do not hide the search behind it; the search will say what is wrong
      var h2 = $("access"); if (h2) { h2.hidden = true; clear(h2); }
      if ($("runbtn")) $("runbtn").disabled = false;
      offerRecorded();
    });
  }

  function setupAccess() {
    var slot = $("access-slot"), form = $("runform"); if (!form || $("access")) return;
    var host = el("div", { class: "card", id: "access", role: "region", "aria-labelledby": "access-head", hidden: "" });
    if (slot) slot.appendChild(host); else form.parentNode.insertBefore(host, form);
    host.parentNode.insertBefore(el("p", { class: "sr", id: "accessay", role: "status", "aria-live": "polite" }), host);
    var hint = $("runhint"), gmsg = $("g-msg"), need = el("p", { class: "hint", id: "runneed", hidden: "" }, [""]);
    if (gmsg) { need.className = "gbar-msg"; gmsg.parentNode.insertBefore(need, gmsg.nextSibling); $("runbtn").setAttribute("aria-describedby", "runneed"); }   // the reason sits beside the button it disables
    else if (hint) hint.parentNode.insertBefore(need, hint);
    if ($("runbtn")) $("runbtn").disabled = true;      // until the server says whether a code is needed
    checkAccess(null, true);
  }

  function accessRunError(e) {
    if (!e.code || !ACCESS_HEAD[e.code]) return false;
    showError(ACCESS_HEAD[e.code], e.message); offerInError();
    if (e.code === "expired" || e.code === "revoked") setCode("");
    if (e.code !== "run_in_progress" && e.code !== "too_many_attempts" && (ACC.required || ACC.open)) renderAccess(e.code, e.message, false);
    return true;
  }

  function publicLimitError(e) {
    var reserved = e.code === "budget_reached" && e.recorded && /reserved/i.test(e.message || "");
    if (!(e.code === "public_cap_reached" || reserved)) return false;
    showError("Search not started", e.message); offerInError();
    if (ACC.open) {
      var b = el("button", { class: "btn secondary", type: "button" }, ["I have an access code"]);
      b.addEventListener("click", function () { renderAccess("entry", null, true); var h = $("access"); if (h && h.scrollIntoView) h.scrollIntoView({ block: "center" }); });
      var row = $("runerror").querySelector(".btn-row"); if (row) row.appendChild(b);
    }
    return true;
  }

  /* ---------------------------------------------------------------- recorded run
     One real run (fictional researcher, public Grants.gov copy). The default on a deploy with no backend,
     and an opt-in on a live deploy. A labelled strip sits under the header on every page that shows it. */
  function loadRecorded() {
    return new Promise(function (resolve, reject) {
      if (window.MOCK && window.MOCK.recorded_run) { resolve(window.MOCK); return; }
      var sc = document.createElement("script");
      sc.src = "recorded-run.js";
      sc.onload = function () { window.MOCK && window.MOCK.recorded_run ? resolve(window.MOCK) : reject(new Error("The recorded example is not in the expected form.")); };
      sc.onerror = function () { reject(new Error("The recorded example could not be loaded.")); };
      document.head.appendChild(sc);
    });
  }

  function asOfLine() { return "Days are counted from " + dateLong(M.recorded_run.as_of_date) + ", the day this was recorded. A deadline before today shows as passed."; }
  function recStamp(iso) { return iso ? new Date(iso).toLocaleString("en-US", { dateStyle: "medium", timeStyle: "short", timeZone: "UTC" }) + " UTC" : "unknown time"; }

  function prepRecorded() {
    var lead = (M.settings && M.settings.lead_time_days) || 14;
    M.screened_at = (M.recorded_run || {}).recorded_at;
    (M.results || []).forEach(function (r) {   // one day count per row, computed here in code from close_date
      if (r.close_date) {
        var asof = (M.recorded_run || {}).as_of_date;
        r.days_to_deadline = Math.round((parseDay(r.close_date) - parseDay(asof)) / 864e5);   // counted from the recording date; the page says so
        r.internal_deadline = addDays(r.close_date, -lead);
        r.passed = daysUntil(r.close_date) < 0;                                              // passed only when the close date is before the viewer's today
      } else { r.days_to_deadline = null; r.internal_deadline = null; r.passed = false; }
    });
  }

  function recordedBar() {
    var R = M.recorded_run || {}, hdr = document.querySelector(".site-header");
    var wide = hdr && hdr.querySelector(".wrap.wide");
    var w = el("div", { class: "wrap" + (wide ? " wide" : "") });
    var d = DEMO_RUN ? readDemo() : null, day = dateLong((R.recorded_at || "").slice(0, 10));
    w.appendChild(DEMO_RUN
      ? el("p", {}, [el("strong", {}, ["Demonstration results."]), document.createTextNode(" Your search" + (d && d.label ? " for " + d.label : "") +
          " was simulated. These are a recorded example\u2019s results, not generated from what you entered.")])
      : el("p", {}, [el("strong", {}, ["Recorded example, not your search."]), document.createTextNode(" A real search on " + day + " for a fictional researcher, Grants.gov only.")]));
    w.appendChild(exampleInputs());
    if (!DEMO_RUN) w.appendChild(el("a", { class: "btn s", href: "match.html" }, ["Start your own search"]));
    var strip = el("div", { class: "rec-strip", role: "region", "aria-label": DEMO_RUN ? "Demonstration notice" : "Recorded example notice" }, [w]);
    if (hdr) hdr.parentNode.insertBefore(strip, hdr.nextSibling); else document.body.insertBefore(strip, document.body.firstChild);
  }
  /* the recorded search's own inputs, read-only, inside the example (never on the search page, which is always yours) */
  function exampleInputs() {
    var R = M.recorded_run || {}, inp = R.input_sent || {}, pr = inp.profile || {}, st = M.settings || {};
    var retrieved = (R.source && R.source.retrieved_at) || M.retrieved_at;
    function dl(rows) {
      var kv = el("dl", {});
      rows.forEach(function (p) { if (p[1] == null || p[1] === "") return; kv.appendChild(el("dt", {}, [p[0]])); kv.appendChild(el("dd", {}, [String(p[1])])); });
      return kv;
    }
    function list(h, items) { return items && items.length ? el("div", {}, [el("h3", {}, [h]), el("ul", {}, items.map(function (t) { return el("li", {}, [t]); }))]) : null; }
    return el("details", { class: "rec-inputs" }, [el("summary", {}, ["View original search inputs"]),
      dl([["Search type", "A researcher"], ["Researcher", (M.profile || {}).investigator], ["Career stage", pr.career_stage || "Not stated"],
          ["Deadline window", st.horizon_months ? "Next " + st.horizon_months + " months" : null], ["Funding sources", "Federal (Grants.gov)"],
          ["Question put to the model", inp.question], ["Opportunities checked at most", inp.max_judgments]]),
      list("Research areas", pr.lanes), list("Positioning rules", pr.positioning_rules),
      el("h3", {}, ["Recording details"]),
      dl([["Recorded", recStamp(R.recorded_at)], ["Model", R.model], ["Announcements retrieved", dateLong((retrieved || "").slice(0, 10))],
          ["Rubric version", R.rubric_version], ["Run ID", R.run_id], ["Day counts", asOfLine()]])].filter(Boolean));
  }

  function recordedChrome() {
    recordedBar();
    carryState(DEMO_RUN ? "demo=1" : "example=recorded");
    document.querySelectorAll(".live-only").forEach(function (n) { n.parentNode.removeChild(n); });
    if (!DEMO_RUN) ["edit-search", "rerun-search", "new-search"].forEach(function (id) { var n = $(id); if (n) n.hidden = true; });   // the example is not your search
  }

  /* Home: the real Results workspace from the recorded run. The signature moment: the announcements read in full sit together,
     the ones set aside recede, the rated ones remain, and the best fit opens on the sentence it rests on. Every value comes from the run. */
  function homeSpecimen(data) {
    var c0 = data.counters || {}, rows = (data.results || []).filter(function (x) { return x.fit; });
    var figs = { opportunities_listed: c0.opportunities_listed, in_horizon: c0.in_horizon, judged: c0.judged, rated: rows.length };
    document.querySelectorAll(".narrow li").forEach(function (li) {           /* the narrowing, drawn to scale */
      var f = li.querySelector(".fig"), v = figs[f.getAttribute("data-k")];
      if (v == null) { li.hidden = true; return; }
      f.textContent = Number(v).toLocaleString("en-US");
      li.style.setProperty("--w", Math.max(v / (figs.opportunities_listed || v), 0.004));
    });
    var fig = $("homecard"); if (!fig) return;
    var r = rows.filter(function (x) { return x.fit === "High"; })[0] || rows[0];
    var c = r && (r.citations || []).filter(function (x) { return !isProfile(x); })[0];
    if (!r || !c) { fig.hidden = true; return; }
    var R = data.recorded_run || {}, day = (R.recorded_at || "").slice(0, 10);
    var mix = rows.map(function (x) { return { r: x, kept: true }; }).concat((data.excluded || []).map(function (x) { return { r: x, kept: false }; }))
      .sort(function (a, b) { return String(a.r.number).localeCompare(String(b.r.number)); });
    var ol = el("ol", { class: "demo-list", "aria-label": "The " + mix.length + " announcements read in full" });
    mix.forEach(function (m) {
      var x = m.r;
      ol.appendChild(el("li", { class: (m.kept ? "kept" : "aside") + (x === r ? " pick" : "") }, [
        el("span", { class: "id" }, [x.number || ""]), el("span", { class: "t" }, [x.title]),
        m.kept ? fitLabel(x) : el("span", { class: "aside-tag" }, ["Set aside"])]));
    });
    var tally = el("p", { class: "demo-tally" });
    [["read", c0.opportunities_listed], ["in window", c0.in_horizon], ["read in full", c0.judged], ["rated", rows.length]].forEach(function (t, i) {
      if (t[1] == null) return;
      if (i) tally.appendChild(el("span", { class: "arrow", "aria-hidden": "true" }, ["→"]));
      tally.appendChild(el("span", {}, [el("b", { class: "tnum" }, [Number(t[1]).toLocaleString("en-US")]), " " + t[0]]));
    });
    var link = el("a", { href: "results.html?example=recorded" }, ["Open this search"]);
    var src = /^https:\/\/www\.grants\.gov\//.test(r.url || "") ? r.url : safeUrl(r.url);
    var why = r.rationale ? (r.rationale.length > 200 ? r.rationale.slice(0, 200).replace(/\s+\S*$/, "") + "…" : r.rationale) : null;
    var detail = el("div", { class: "demo-detail" }, [
      el("p", { class: "dd-id" }, [el("span", { class: "id" }, [r.number]), " · " + (r.sponsor || "")]),
      el("p", { class: "dd-title" }, [r.title]),
      el("div", { class: "dd-verdict" }, [fitLabel(r), eligLabel(r.eligibility)]),
      el("div", { class: "dd-block confirmed" }, [el("p", { class: "dd-k" }, ["From the announcement, word for word"]),
        el("blockquote", {}, [el("q", {}, [el("mark", {}, [c.quote])])]),
        src ? el("a", { class: "dd-src", href: src, rel: "noopener noreferrer", target: "_blank" }, ["Original announcement on Grants.gov"]) : null]),
      why ? el("div", { class: "dd-block inferred" }, [el("p", { class: "dd-k" }, ["SIGNAL’s reading"]), el("p", {}, [why])]) : null,
      el("div", { class: "dd-block unstated" }, [el("p", { class: "dd-k" }, ["Who may apply"]), el("p", {}, [el("span", { class: "nostate" }, ["Not clearly stated. Check the sponsor page."])])])]);
    clear(fig); fig.className = "demo";
    fig.appendChild(el("div", { class: "demo-win" }, [
      el("div", { class: "demo-bar" }, [el("span", { class: "demo-name" }, ["Results"]), el("span", { class: "demo-who" }, [(data.profile || {}).investigator || "Recorded example"]), tally]),
      el("div", { class: "demo-body" }, [ol, detail])]));
    fig.appendChild(el("figcaption", {}, ["The recorded example: a real search made on " + (dateLong(day) || "an earlier date") + " for a fictional researcher, reading Grants.gov only. Not live. ", link]));
    /* the reveal runs once when the workspace is on screen; with reduced motion it starts finished */
    var still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (still || !window.IntersectionObserver) { fig.classList.add("is-sifted", "is-open"); return; }
    var played = false;
    function play() { if (played) return; played = true; io.disconnect(); fig.classList.add("is-sifted"); setTimeout(function () { fig.classList.add("is-open"); }, 900); }
    var io = new IntersectionObserver(function (es) { if (es[0].isIntersecting) setTimeout(play, 500); }, { threshold: 0.35 });
    io.observe(fig);
    setTimeout(play, 4000);   /* never leave the panel empty if the observer does not fire */
  }
  /* Home: the search start hands its entries to the guided search as a draft, then opens step 2 */

  /* Wake the engine while the form is filled: one silent, read-only GET to our own origin (no code, no spend). */
  var ENGINE = { up: false, slow: false, pending: false, t0: 0 };
  function wakeEngine() {
    var note = $("wakenote"), done = false;
    ENGINE.pending = true; ENGINE.t0 = Date.now();
    var timer = setTimeout(function () { if (!done) { ENGINE.slow = true; if (note) note.hidden = false; } }, 8000);
    function finish(ok) { done = true; ENGINE.pending = false; clearTimeout(timer); if (ok) ENGINE.up = true; if (note) note.hidden = true; }
    api("/api/health").then(function () { finish(true); }, function () { finish(false); });
  }

  /* A fictional researcher (the one in the recorded example) so a first-time visitor can try a search without writing anything. */
  var EXAMPLE = {
    name: "Dr. Sample Researcher (fictional)",
    stage: "Established investigator",
    lanes: ["Cancer early detection and biomarkers", "Tumor imaging and image-guided therapy", "Artificial intelligence for cancer imaging and pathology"],
    rules: ["Clinical trials only where a named clinical collaborator is in place", "Population-science programs only where an imaging or biomarker component is central"]
  };
  function setupExample() {
    var row = $("example-row"), btn = $("example"); if (!row || !btn) return;
    row.hidden = false;
    btn.addEventListener("click", function () {
      var pi = document.querySelector('[data-panel="p-pi"]');
      if (pi && !pi.checked) { pi.checked = true; pi.dispatchEvent(new Event("change", { bubbles: true })); }
      clearInvalid(); $("runerror").hidden = true;
      $("pi-name").value = EXAMPLE.name; $("lanes").value = EXAMPLE.lanes.join("\n"); $("rules").value = EXAMPLE.rules.join("\n");
      var st = document.querySelector('input[name="stage"][value="' + EXAMPLE.stage + '"]'); if (st) st.checked = true;
      $("example-note").textContent = "Filled in, with a career stage and two positioning rules. This researcher is fictional.";
      $("runform").dispatchEvent(new Event("input"));                // keeps the tab draft in step
      var go = $("g-next"); if (go) go.focus();
    });
  }

  function chooseRecorded() { window.location.href = "results.html?example=recorded"; }
  function offerRecorded() {
    var anchor = $("runhint") || $("runstatus"); if (!anchor || $("rec-offer")) return;
    var b = el("a", { href: "results.html?example=recorded" }, ["explore an example"]);   // a link: it goes somewhere (glossary F19)
    anchor.parentNode.insertBefore(el(anchor.tagName === "LI" ? "li" : "p", { class: "hint", id: "rec-offer" }, [
      document.createTextNode("Live searches are limited in this pilot. If one is not available, you can "), b, document.createTextNode(" instead.")]), anchor);
  }
  function offerInError() {
    var dup = $("rec-offer"); if (dup) dup.hidden = true;      // the message already offers the recorded example
    var row = $("runerror").querySelector(".btn-row");
    var b = el("button", { class: row ? "btn secondary s" : "btn s", type: "button" }, ["Explore an example"]);   // the recovery itself when nothing can be retried
    b.addEventListener("click", chooseRecorded);
    if (row) row.appendChild(b); else $("runerror").appendChild(el("div", { class: "btn-row" }, [b]));
  }


  /* ---------------------------------------------------------------- results: table + detail panel */
  var ICON = {
    close: "M18 6 6 18M6 6l12 12", back: "m15 18-6-6 6-6", up: "m18 15-6-6-6 6", down: "m6 9 6 6 6-6", ext: "M15 3h6v6M10 14 21 3M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"
  };
  function icon(name) {
    var ns = "http://www.w3.org/2000/svg", s = document.createElementNS(ns, "svg");
    s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("fill", "none"); s.setAttribute("stroke", "currentColor"); s.setAttribute("stroke-width", "2");
    s.setAttribute("stroke-linecap", "round"); s.setAttribute("stroke-linejoin", "round"); s.setAttribute("aria-hidden", "true"); s.setAttribute("focusable", "false");
    var p = document.createElementNS(ns, "path"); p.setAttribute("d", ICON[name]); s.appendChild(p); return s;
  }

  function renderDetail(r, ctx) {
    var host = $("detail"); clear(host);
    var narrow = !WIDE();
    host.hidden = false;
    if (narrow) { host.setAttribute("role", "dialog"); host.setAttribute("aria-modal", "true"); document.body.classList.add("detail-open"); }
    else { host.removeAttribute("role"); host.removeAttribute("aria-modal"); document.body.classList.remove("detail-open"); }
    $("workspace").classList.add("has-detail");

    var back = el("button", { class: "btn quiet s back-btn", type: "button" }, [icon("back"), "Back to results"]);
    back.addEventListener("click", ctx.close);
    var prev = el("button", { class: "icon-btn", type: "button", "aria-label": "Previous opportunity" }, [icon("up")]);
    var next = el("button", { class: "icon-btn", type: "button", "aria-label": "Next opportunity" }, [icon("down")]);
    var close = el("button", { class: "icon-btn", type: "button", "aria-label": "Close details" }, [icon("close")]);
    prev.disabled = ctx.index <= 0; next.disabled = ctx.index >= ctx.total - 1;
    prev.addEventListener("click", function () { ctx.step(-1); });
    next.addEventListener("click", function () { ctx.step(1); });
    close.addEventListener("click", ctx.close);
    host.appendChild(el("div", { class: "detail-head" }, [back, el("span", { class: "crumb" }, [(ctx.index + 1) + " of " + ctx.total]), el("div", { class: "nav" }, [prev, next, close])]));

    var body = el("div", { class: "detail-body" });
    var url = safeUrl(r.url);
    var ids = el("p", { class: "ids" }, [el("span", {}, [r.sponsor]), funderTypeText(r) ? el("span", {}, [funderTypeText(r)]) : null, r.number ? el("span", { class: "tnum" }, [r.number]) : null,
      url ? el("a", { href: url, rel: "noopener noreferrer", target: "_blank" }, ["Official announcement", el("span", { class: "sr" }, [" (opens in a new tab)"])]) : null]);
    body.appendChild(el("header", {}, [el("h2", { id: "detail-title", tabindex: "-1" }, [r.title]), ids,
      el("div", { class: "verdict" }, [el("span", {}, [el("span", { class: "sr" }, ["Fit: "]), fitLabel(r)]), el("span", {}, [el("span", { class: "sr" }, ["Eligibility: "]), eligLabel(r.eligibility)])]),
      el("p", { class: "hint" }, [r.fit === "High" && r.eligibility !== "Eligible"
        ? "Fit is not eligibility. This High fit holds only if the sponsor page confirms the researcher\u2019s institution may apply."
        : "Fit is not eligibility: they are rated separately."])]));

    /* three kinds of information, kept visibly apart: quoted (confirmed), SIGNAL's reading (inferred), Not stated */
    var why = el("section", { class: "kind-inferred", "aria-labelledby": "why-h" }, [el("h3", { id: "why-h" }, ["Why it fits ", el("span", { class: "kind" }, ["SIGNAL\u2019s reading"])]),
      el("p", {}, [r.rationale || "No explanation was returned."]), el("p", { class: "hint" }, ["A summary written by the model from the quotes above. It is not a quote, and it does not set the rating."])]);

    var cites = r.citations || [], src = cites.filter(function (c) { return !isProfile(c); }), mine = cites.filter(isProfile);
    var ev = el("section", { class: "kind-confirmed", "aria-labelledby": "ev-h" }, [el("h3", { id: "ev-h" }, ["Evidence ", el("span", { class: "kind" }, ["Quoted from the source"])])]);
    if (!cites.length) ev.appendChild(el("p", { class: "nostate" }, ["No explicit support found in the provided sources."]));
    if (src.length) ev.appendChild(el("div", { class: "ev-group" }, [el("h4", {}, ["From the announcement (" + src.length + ") ", el("span", { class: "hint" }, ["found word for word in the source"])])].concat(src.map(function (c) { return citationBlock(c, r); }))));
    if (mine.length) ev.appendChild(el("div", { class: "ev-group" }, [el("h4", {}, ["From your entries (" + mine.length + ") ", el("span", { class: "hint" }, ["not counted as support from the sponsor"])])].concat(mine.map(function (c) { return citationBlock(c, r); }))));
    ev.appendChild(howCalculated(r));
    body.appendChild(ev);
    body.appendChild(why);

    var lead = (M.settings && M.settings.lead_time_days) || 14;
    function fact(label, value, sub) { return el("div", {}, [el("dt", {}, [label]), el("dd", {}, [value, sub ? el("span", { class: "sub" }, [sub]) : null])]); }
    var st = statusText(r);
    body.appendChild(el("section", { class: "kind-unstated", "aria-labelledby": "facts-h" }, [el("h3", { id: "facts-h" }, ["Key facts"]),
      el("dl", { class: "facts" }, [
        fact("Sponsor deadline", orNot(dateLong(r.close_date), "Not stated"), daysText(r)),
        fact("Internal deadline", orNot(dateLong(r.internal_deadline), "Not available"), r.internal_deadline ? lead + " days before the sponsor deadline" : "No sponsor date to count from"),
        fact("Award", orNot(awardText(r), "Not stated"), awardText(r) && !r.amount ? "As listed on Grants.gov" : null),
        fact("Status", orNot(st, "Not stated"), null)]),
      el("p", { class: "hint" }, ["\u201cNot stated\u201d means the announcement does not give it. SIGNAL leaves it empty rather than guess."])]));
    body.appendChild(el("section", { class: "kind-check", "aria-labelledby": "elig-h" }, [el("h3", { id: "elig-h" }, ["Eligibility ", el("span", { class: "kind" }, ["Check before applying"])]),
      el("p", {}, [eligLabel(r.eligibility)]), el("p", { class: "mt1" }, [yourCheck(r)])]));
    var conds = (r.flags || []).map(function (f) { return el("span", { class: "tag" }, [f]); })
      .concat((r.currency_flags || []).map(function (f) { return el("span", { class: "tag warn" }, [f]); }));
    if (conds.length) body.appendChild(el("div", {}, [el("h3", {}, ["Conditions"]), el("div", { class: "conditions" }, conds)]));


    var actions = el("div", { class: "btn-row" });
    if (url) actions.appendChild(el("a", { class: "btn s", href: url, rel: "noopener noreferrer", target: "_blank" }, ["Open the official announcement", el("span", { class: "sr" }, [" (opens in a new tab)"])]));
    actions.appendChild(el("a", { class: "btn secondary s", href: "calendar.html" }, ["See deadlines"]));
    if (r.fit === "High" || r.fit === "Medium") actions.appendChild(el("a", { class: "btn secondary s", href: "review.html" }, ["Draft an alert"]));
    body.appendChild(el("section", { class: "next", "aria-labelledby": "next-h" }, [el("h3", { id: "next-h" }, ["Next steps"]), actions,
      (r.fit === "High" || r.fit === "Medium") ? el("p", { class: "hint" }, ["High and Medium results are included in the alert draft."]) : el("p", { class: "hint" }, ["Low results are left out of the alert draft unless you add them yourself."])]));
    if (narrow) {
      var pb = el("button", { class: "btn secondary s", type: "button" }, ["Previous"]), nb = el("button", { class: "btn secondary s", type: "button" }, ["Next"]);
      pb.disabled = prev.disabled; nb.disabled = next.disabled;
      pb.addEventListener("click", function () { ctx.step(-1); }); nb.addEventListener("click", function () { ctx.step(1); });
      body.appendChild(el("div", { class: "btn-row detail-foot" }, [pb, nb]));
    }
    host.appendChild(body);
    host.scrollTop = 0;
    if (ctx.focus || narrow) $("detail-title").focus();   // full screen is a modal: focus always goes inside
  }

  /* ---------------------------------------------------------------- pages */
  var pages = {
    results: function () {
      var all = M.results.filter(function (r) { return r.fit; });
      var list = $("list"), chips = $("chips");
      var controls = { q: $("q"), fit: $("f-fit"), elig: $("f-elig"), status: $("f-status"), sponsor: $("f-sponsor") };
      var sortSel = $("sort");
      all.forEach(function (r, i) { r._rank = i; });

      function fill(sel, values) { values.forEach(function (v) { sel.appendChild(el("option", { value: v }, [v])); }); }
      fill(controls.status, [...new Set(all.map(statusText).filter(Boolean))].sort());
      fill(controls.sponsor, [...new Set(all.map(function (r) { return r.sponsor; }).filter(Boolean))].sort());

      /* context: what was searched */
      var p = M.profile || {}, ctxN = $("context"), lanes = p.lanes || ((M.recorded_run || {}).input_sent || {}).profile && M.recorded_run.input_sent.profile.lanes || [];
      function ctxItem(label, value) { if (value) ctxN.appendChild(el("span", {}, [label + ": ", el("b", {}, [value])])); }
      var type = p.type === "project" ? "Project" : p.type === "keywords" ? "Keywords" : "Researcher";
      var what = searchName();
      if (what) $("run-h").textContent = "Results for " + what;   /* the title names the search (F24) */
      if (type === "Researcher" && lanes.length) ctxItem("Research areas", lanes.slice(0, 3).join("; ") + (lanes.length > 3 ? " and " + (lanes.length - 3) + " more" : ""));
      var hz = (M.settings || {}).horizon_months; ctxItem("Deadline window", hz ? "next " + hz + " months" : null);
      ctxItem("Sources", RMODE ? "federal (Grants.gov)" : "federal (Grants.gov), the funder list and a Texas state web search");   /* the recorded search (Nov 25) read Grants.gov only */

      var c = M.counters || {};
      /* the counters below already say how many were checked and rated; the lead only adds what they do not */
      $("count").textContent = all.length
        ? all.length + " rated" + (c.judged != null ? " of " + Number(c.judged).toLocaleString("en-US") + " read in full" : "") + "." + (M.hidden_by_filter ? " " + M.hidden_by_filter + " more rated below your setting are hidden." : "")
        : (c.judged === 0 ? "Nothing was checked in this search." : "Nothing was rated at or above your setting in this search.");
      $("count").hidden = !$("count").textContent;
      var stats = $("counters");
      var excludedN = RMODE ? (M.excluded || []).length : M.excluded_count;
      /* the funnel: the four narrowing steps; the side counts are stated, zeros included, in About these results */
      [["read", c.opportunities_listed], ["in window", c.in_horizon], ["read in full", c.judged], ["rated", all.length]].forEach(function (s) {
        if (s[1] == null) return;
        stats.appendChild(el("div", { class: "step" }, [el("dt", {}, [s[0]]), el("dd", {}, [Number(s[1]).toLocaleString("en-US")])]));
      });
      var side = [], nf = function (n) { return Number(n).toLocaleString("en-US"); };
      if (excludedN != null) side.push(nf(excludedN) + " set aside, each with the rule that excluded it (a stated restriction or no real overlap).");
      if (c.not_judged_due_to_cap != null) side.push(nf(c.not_judged_due_to_cap) + " in the window were not checked because of the per-search limit.");
      side.push(nf((c.model_call_failures || 0) + (c.source_failures || 0)) + " could not be read.");
      $("sidecounts").textContent = side.join(" ");
      provenance(); retrievalStatus();
      var when = M.screened_at || M.retrieved_at;
      if (when && RMODE) $("screened").textContent = "Recorded " + recStamp(when) + ".";   // a live search's time is the server's, in Data retrieval status (E5.4)
      var rid = M.run_id || (M.recorded_run || {}).run_id;
      if (rid) $("runid").textContent = "Run ID " + rid + " (quote it when asking the administrator about this search).";
      $("exports-note").textContent = (RMODE ? "" : "These results last only while this tab is open. Download the CSV to keep them. ") + (rid ? "Run ID " + rid + "." : "");
      if (c.no_term_overlap) $("sidecounts").appendChild(document.createTextNode(" " + c.no_term_overlap + " announcements in the window share no words with your entries and were not checked."));
      var fails = M.source_failures || [];
      /* a source error already starts with its address, so it is not printed twice */
      if (fails.length) {
        $("failwrap").hidden = false; $("failcount").textContent = fails.length;
        fails.map(function (x) { return { k: failSource(x.source_id), x: x }; }).sort(function (a, b) { return a.k < b.k ? -1 : a.k > b.k ? 1 : 0; }).forEach(function (f) {
          var e = String(f.x.error || "");
          $("failures").appendChild(el("li", {}, [el("strong", {}, [f.k + ": "]), e.indexOf(f.x.source_id) === 0 ? e : f.x.source_id + ": " + e]));
        });
      }

      /* one note instead of the same caveat on every row */
      var needAll = all.length > 1 && all.every(function (r) { return r.eligibility === "Needs verification"; });
      if (needAll) {                                          // the caveat's line becomes this note; its general sentence moves inside
        var cv = $("caveat"), sum = cv.querySelector("summary"), more = sum.querySelector(".more"), gen = sum.firstChild.textContent.trim();
        cv.querySelector(".body").insertBefore(el("p", {}, [gen]), cv.querySelector(".body").firstChild);
        clear(sum); cv.classList.add("warn");
        sum.appendChild(el("span", {}, [el("strong", {}, ["Every result needs eligibility verification. "]),
          "None of these announcements clearly says whether this researcher’s institution may apply. SIGNAL does not guess; check the sponsor page before any outreach. ", more]));
      }

      /* excluded opportunities, recorded example only (live ones are kept in the run log) */
      var ex = RMODE ? (M.excluded || []) : [];
      if (ex.length) {
        var ul = el("ul", { class: "rule-list" });
        ex.forEach(function (x) {
          var t = safeUrl(x.url) ? el("a", { href: x.url, rel: "noopener noreferrer", target: "_blank" }, [x.title]) : document.createTextNode(String(x.title));
          var li = el("li", {}, [t, el("span", { class: "row-sub" }, [x.number || ""])]);
          (x.reasons || []).forEach(function (why) { li.appendChild(el("div", { class: "hint" }, [why])); });
          ul.appendChild(li);
        });
        $("workspace").parentNode.insertBefore(el("details", { class: "disclosure mt3" }, [el("summary", {}, ["Set aside (" + ex.length + ")", el("span", { class: "hint" }, ["read in full and set aside, with the rule that excluded each"])]),
          el("div", { class: "body" }, [ul])]), $("workspace").nextSibling);
      }

      var shownRows = [], selected = null, lastBtn = null;
      var hasAward = all.some(function (r) { return awardText(r); });

      function matches(r) {
        var term = controls.q.value.trim().toLowerCase();
        if (term && [r.title, r.sponsor, r.number, r.rationale].join(" ").toLowerCase().indexOf(term) < 0) return false;
        if (controls.fit.value && r.fit !== controls.fit.value) return false;
        if (controls.elig.value && r.eligibility !== controls.elig.value) return false;
        if (controls.status.value && statusText(r) !== controls.status.value) return false;
        if (controls.sponsor.value && r.sponsor !== controls.sponsor.value) return false;
        return true;
      }
      function sorter(a, b) {
        var k = sortSel.value;
        if (k === "deadline") { if (!a.close_date) return b.close_date ? 1 : a._rank - b._rank; if (!b.close_date) return -1; return a.close_date < b.close_date ? -1 : a.close_date > b.close_date ? 1 : a._rank - b._rank; }
        if (k === "title") return String(a.title).localeCompare(String(b.title));
        return a._rank - b._rank;
      }
      function chip(label, reset) {
        var cN = el("span", { class: "chip" }, [label]);
        var b = el("button", { type: "button", "aria-label": "Remove filter: " + label }, [icon("close")]);
        b.onclick = function () { reset(); render(); controls.q.focus(); };
        cN.appendChild(b); chips.appendChild(cN);
      }
      function keepInHash(r) { history.replaceState(null, "", location.pathname + location.search + (r ? "#r=" + encodeURIComponent(rowKey(r)) : "")); }
      function closeDetail() {
        var host = $("detail"); host.hidden = true; clear(host); selected = null; keepInHash(null);
        $("workspace").classList.remove("has-detail"); document.body.classList.remove("detail-open");
        list.querySelectorAll("tr.is-selected").forEach(function (t) { t.classList.remove("is-selected"); t.querySelector(".row-open").removeAttribute("aria-current"); });
        if (lastBtn && document.contains(lastBtn)) lastBtn.focus();
      }
      function open(r, focus, byUser) {
        selected = r; keepInHash(r);
        list.querySelectorAll("tbody tr").forEach(function (t) {
          var on = t._r === r; t.classList.toggle("is-selected", on);
          var b = t.querySelector(".row-open"); if (on) { b.setAttribute("aria-current", "true"); lastBtn = b; } else b.removeAttribute("aria-current");
        });
        var i = shownRows.indexOf(r);
        renderDetail(r, { index: i, total: shownRows.length, focus: focus, close: closeDetail,
          step: function (d) { var n = shownRows[i + d]; if (n) open(n, true, true); } });
        // T-9: on wide screens, bring the panel up to its sticky position so it uses the full viewport height
        var dp = $("detail");
        if (dp && byUser && WIDE()) { var stick = parseFloat(getComputedStyle(dp).top) || 0, gap = dp.getBoundingClientRect().top - stick; if (gap > 1) window.scrollBy(0, gap); }
      }

      var filt = $("filt"), bar = document.querySelector(".toolbar");
      filt.addEventListener("click", function () { var o = bar.classList.toggle("open"); filt.setAttribute("aria-expanded", String(o)); });
      function render() {
        clear(chips); clear(list);
        var nOn = ["fit", "elig", "status", "sponsor"].filter(function (k) { return controls[k].value; }).length;
        clear(filt); filt.appendChild(el("span", {}, ["Filter", el("span", { class: "m-only" }, [" and sort"]), nOn ? " (" + nOn + " on)" : ""]));
        if (controls.q.value.trim()) chip('Search: "' + controls.q.value.trim() + '"', function () { controls.q.value = ""; });
        [["fit", "Fit"], ["elig", "Eligibility"], ["status", "Status"], ["sponsor", "Sponsor"]].forEach(function (pp) {
          var cc = controls[pp[0]];
          if (cc.value) chip(pp[1] + ": " + cc.value, function () { cc.value = ""; });
        });
        if (chips.children.length > 1) {
          var b = el("button", { class: "clear-all", type: "button" }, ["Clear all filters"]);
          b.onclick = function () { Object.keys(controls).forEach(function (k) { controls[k].value = ""; }); render(); controls.q.focus(); };
          chips.appendChild(b);
        }
        if (!all.length) {
          document.querySelector(".toolbar").hidden = true;
          $("shown").textContent = "";
          var more = M.hidden_by_filter ? [el("p", {}, [M.hidden_by_filter + " more were rated below your “Show results rated” setting and are hidden. Choose “All” under Advanced criteria to see them."])] : [];
          list.appendChild(el("div", { class: "status none" }, [
            el("h2", {}, [c.judged === 0 ? "No opportunities were checked" : "No funding opportunities matched these criteria"]),
            el("p", {}, [(c.judged === 0 && c.no_term_overlap) ? "None of the " + c.no_term_overlap + " announcements in your deadline window share words with your entries, so none were checked. Try the words funders use for this field."
              : c.judged === 0 ? "No announcements closed inside your deadline window." : "SIGNAL checked " + c.judged + " opportunities. Each was ruled out by a stated restriction, had no supported connection to your entries, or was rated below your setting. Ruled-out items are kept in the run log."])
          ].concat(more).concat([
            el("p", {}, ["You could try a longer deadline window, research areas written in more detail, or a keyword search."]),
            el("div", { class: "btn-row" }, [el("a", { class: "btn", href: "match.html#review" }, ["Edit search"])])])));
          return;
        }
        var shown = all.filter(matches).sort(sorter); shownRows = shown;
        $("shown").textContent = shown.length === all.length ? "Showing all " + all.length + " rated opportunities." : "Showing " + shown.length + " of " + all.length + " rated opportunities.";
        if (!shown.length) {
          list.appendChild(el("div", { class: "empty" }, [el("strong", {}, ["No results match these filters"]),
            el("span", {}, ["All " + all.length + " rated opportunities are still in this search. Remove a filter to see them."])]));
          if (selected) closeDetail();
          return;
        }
        var cols = [["Opportunity", "col-title"], ["Fit", ""]];     // the sponsor sits under the title, as on Deadlines
        if (!needAll) cols.push(["Eligibility", "col-elig"]);    // when every row needs verification, the note above says it once
        if (hasAward) cols.push(["Award", "num col-award"]);
        cols.push(["Sponsor deadline", "num"], ["Status", "col-status"]);
        var t = el("table", { class: "results" }, [el("caption", { class: "sr" }, ["Rated opportunities. Select a title to see its evidence."]),
          el("thead", {}, [el("tr", {}, cols.map(function (cc) { return el("th", { scope: "col", class: cc[1] }, [cc[0]]); }))])]);
        var tb = el("tbody");
        shown.forEach(function (r) {
          var b = el("button", { class: "row-open", type: "button" }, [r.title]);
          b.addEventListener("click", function (e) { e.stopPropagation(); open(r, !WIDE(), true); if (WIDE()) $("detail-title").focus(); });
          var cells = [el("td", { class: "col-title" }, [b, el("span", { class: "row-sub" }, [(r.sponsor ? r.sponsor + ", " : "") + (r.number || "")])]),
            el("td", { "data-label": "Fit" }, [fitLabel(r)])];
          if (!needAll) cells.push(el("td", { class: "col-elig", "data-label": "Eligibility" }, [eligLabel(r.eligibility)]));
          if (hasAward) cells.push(el("td", { class: "num col-award", "data-label": "Award" }, [orNot(awardText(r), "Not stated")]));
          var dd = el("td", { class: "num", "data-label": "Sponsor deadline" }, [orNot(dateLong(r.close_date), "Not stated")]);
          var dt = daysText(r); if (dt) dd.appendChild(el("span", { class: "days" + (dt === "Passed" ? " passed" : "") }, [dt]));
          cells.push(dd, el("td", { class: "col-status", "data-label": "Status" }, [orNot(statusText(r), "Not stated")]));
          var tr = el("tr", {}, cells); tr._r = r;
          tr.addEventListener("click", function () { open(r, !WIDE(), true); lastBtn = b; });
          tb.appendChild(tr);
        });
        t.appendChild(tb);
        list.appendChild(el("div", { class: "table-wrap stack", tabindex: "0", role: "region", "aria-label": "Rated opportunities table" }, [t]));
        if (selected && shown.indexOf(selected) >= 0) open(selected, false);
        else if (selected) closeDetail();                        // nothing opens on its own: the table starts full width
      }

      var fromHash = (location.hash.match(/^#r=(.+)$/) || [])[1];
      if (fromHash) { fromHash = decodeURIComponent(fromHash); selected = all.filter(function (r) { return rowKey(r) === fromHash; })[0] || null; }
      Object.keys(controls).forEach(function (k) { controls[k].addEventListener(k === "q" ? "input" : "change", render); });
      sortSel.addEventListener("change", render);
      document.addEventListener("keydown", function (e) {
        var host = $("detail");
        if (host.hidden) return;
        if (e.key === "Escape") { closeDetail(); return; }
        if (e.key === "Tab" && host.getAttribute("aria-modal") === "true") {          // keep focus inside the full-screen view
          var f = host.querySelectorAll("a[href],button:not([disabled]),summary,[tabindex='-1']");
          var first = f[0], last = f[f.length - 1];
          if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
          else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
        }
      });
      /* F22: j and k move through the rows (on wide screens the detail follows); Enter on a row opens it */
      document.addEventListener("keydown", function (e) {
        if (e.metaKey || e.ctrlKey || e.altKey || (e.key !== "j" && e.key !== "k")) return;
        if (/^(INPUT|TEXTAREA|SELECT)$/.test((e.target || {}).tagName || "") || !shownRows.length || document.body.classList.contains("detail-open")) return;
        e.preventDefault();
        var btns = [].slice.call(list.querySelectorAll(".row-open")), cur = btns.indexOf(document.activeElement);
        if (cur < 0 && selected) cur = shownRows.indexOf(selected);
        var n = Math.min(btns.length - 1, Math.max(0, cur + (e.key === "j" ? 1 : -1)));
        if (cur < 0) n = 0;
        btns[n].focus(); btns[n].scrollIntoView({ block: "nearest" });
        if (WIDE()) open(shownRows[n], false, false);
      });
      /* F22: the rows as shown (filters and sort applied), as a CSV file built here; nothing is sent */
      $("csv").addEventListener("click", function () {
        function cell(v) { v = v == null ? "" : String(v); if (/^[=+\-@\t\r]/.test(v)) v = "'" + v; return '"' + v.replace(/"/g, '""') + '"'; }
        var head = ["Title", "Sponsor", "Number", "Fit", "Eligibility", "Award", "Sponsor deadline", "Status", "Announcement"];
        var out = [head.map(cell).join(",")].concat(shownRows.map(function (r) {
          return [r.title, r.sponsor, r.number, r.fit, r.eligibility || "Needs verification", awardText(r) || "Not stated", r.close_date || "Not stated", statusText(r) || "Not stated", r.url].map(cell).join(",");
        }));
        var blob = new Blob(["\ufeff" + out.join("\r\n")], { type: "text/csv;charset=utf-8" });
        var a = el("a", { href: URL.createObjectURL(blob), download: "signal-results-" + isoDay(new Date()) + ".csv" });
        document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.parentNode.removeChild(a); }, 0);
      });
      render();
    },

    calendar: function () {
      provenance(); downloads();
      var lead = (M.settings && M.settings.lead_time_days) || 14;
      $("cal-lead").textContent = "Every rated opportunity in date order. Internal deadlines fall " + lead + " days before each sponsor deadline and are calculated in code. A missing sponsor date stays “Not stated” and is never guessed.";
      var rows = M.results.filter(function (r) { return r.fit; });
      rows.forEach(function (r, i) { r._rank = i; });
      var host = $("tables");
      if (!rows.length) {
        document.querySelector(".dl-legend").hidden = true;
        host.appendChild(el("div", { class: "status none" }, [el("h2", {}, ["No deadlines to show"]),
          el("p", {}, ["This search produced no rated opportunities, so there are no dates to plan around."]),
          el("div", { class: "btn-row" }, [el("a", { class: "btn", href: "match.html#review" }, ["Edit search"])])]));
        return;
      }
      var dated = rows.filter(function (r) { return r.close_date; }).sort(function (a, b) { return a.close_date < b.close_date ? -1 : a.close_date > b.close_date ? 1 : 0; });
      var undated = rows.filter(function (r) { return !r.close_date; });
      var cols = ["Sponsor deadline", "Internal deadline", "Opportunity", "Fit", "Eligibility", "Status", "Next action"];
      var t = el("table", { class: "agenda" }, [el("caption", { class: "sr" }, ["Deadlines for this search, by month"]),
        el("thead", {}, [el("tr", {}, cols.map(function (c) { return el("th", { scope: "col" }, [c]); }))])]);
      var tb = el("tbody"), month = null;
      function nextAction(r) {
        return r.next_action || (r.eligibility === "Needs verification" ? "Verify eligibility on the sponsor page before any outreach."
          : r.status === "Rolling" ? "Contact the program officer to confirm topic fit." : "Confirm the deadline, then prepare outreach.");
      }
      function row(r) {
        var idl = dateLong(r.internal_deadline);
        var passed = r.internal_deadline && (RMODE ? daysUntil(r.internal_deadline) < 0 : (r.days_to_deadline != null && (r.days_to_deadline - lead) < 0));
        var sd = el("td", { class: "date", "data-label": "Sponsor deadline" }, [r.close_date ? el("span", { class: "dl sponsor" }, [dateLong(r.close_date)]) : el("span", { class: "nostate" }, [r.status === "Rolling" ? "Rolling" : r.status === "Watch" ? "Not yet announced" : "Not stated"])]);
        var dt = daysText(r); if (dt) sd.appendChild(el("span", { class: "row-sub" + (dt === "Passed" ? " passed" : "") }, [dt]));
        var id = el("td", { class: "date", "data-label": "Internal deadline" }, [idl ? el("span", { class: "dl internal" }, [idl]) : el("span", { class: "nostate" }, ["No sponsor date"])]);
        if (passed) id.appendChild(el("span", { class: "row-sub passed" }, ["Passed"]));
        var title = el("td", { class: "title" }, [el("a", { href: "results.html#r=" + encodeURIComponent(rowKey(r)) }, [r.title]),
          el("span", { class: "row-sub" }, [r.sponsor + ", " + r.number])]);
        var stc = el("td", { "data-label": "Status" }, [orNot(statusText(r), "Not stated")]);
        (r.flags || []).concat(r.currency_flags || []).forEach(function (f) { stc.appendChild(document.createTextNode(" ")); stc.appendChild(el("span", { class: "tag" }, [f])); });
        return el("tr", {}, [sd, id, title, el("td", { "data-label": "Fit" }, [fitLabel(r)]), el("td", { "data-label": "Eligibility" }, [eligLabel(r.eligibility)]), stc,
          el("td", { "data-label": "Next action" }, [nextAction(r)])]);
      }
      dated.forEach(function (r) {
        var m = monthLabel(r.close_date);
        if (m !== month) { month = m; tb.appendChild(el("tr", { class: "group" }, [el("th", { colspan: String(cols.length), scope: "colgroup" }, [m])])); }
        tb.appendChild(row(r));
      });
      if (undated.length) {
        tb.appendChild(el("tr", { class: "group" }, [el("th", { colspan: String(cols.length), scope: "colgroup" }, ["No fixed deadline: rolling, watch or not stated"])]));
        undated.forEach(function (r) { tb.appendChild(row(r)); });
      }
      t.appendChild(tb);
      host.appendChild(el("div", { class: "table-wrap", tabindex: "0", role: "region", "aria-label": "Deadlines table" }, [t]));

      var decide = rows.filter(function (r) {
        return (r.fit === "High" || r.fit === "Medium") && r.days_to_deadline != null && !r.passed && r.days_to_deadline >= 0 && r.days_to_deadline < lead && r.status !== "Watch";
      });
      if (decide.length) {
        $("decide").hidden = false;
        decide.forEach(function (r) { $("decidelist").appendChild(el("li", {}, [el("strong", {}, [r.title]), document.createTextNode(": " + plural(r.days_to_deadline, "day") + " to the sponsor deadline.")])); });
      }
    },

    review: function () {
      var surfaced = M.results.filter(function (r) { return r.fit === "High" || r.fit === "Medium"; });
      var held = M.results.filter(function (r) { return r.fit === "Low"; });
      function fill(id, rows, note) {
        var ul = $(id);
        rows.forEach(function (r) { ul.appendChild(el("li", {}, [el("span", {}, [r.title]), fitLabel(r)])); });
        if (!rows.length) ul.appendChild(el("li", { class: "nostate" }, [note]));
      }
      fill("surfaced", surfaced, "Nothing would be included.");
      fill("held", held, "Nothing left out.");
      var exN = RMODE ? (M.excluded || []).length : (M.excluded_count || 0);
      $("excluded").appendChild(el("li", {}, [exN ? plural(exN, "opportunity", "opportunities") + " set aside." : "Nothing set aside."]));
      var share = $("share");                                        // F14: one place that says how to pass the list on
      share.appendChild(el("li", {}, [el("a", { href: "results.html" }, ["Download the CSV from Results"])]));
      if (isLive() && M.run_id) [["calendar.xlsx", "Download spreadsheet (.xlsx)"], ["calendar.ics", "Add to calendar (.ics)"]].forEach(function (f) {
        share.appendChild(el("li", {}, [el("a", { href: (CFG.api || "") + "/api/runs/" + encodeURIComponent(M.run_id) + "/" + f[0], download: "" }, [f[1]])]));
      });
      else share.appendChild(el("li", { class: "nostate" }, ["The spreadsheet and calendar file are made after a live search."]));
      $("draft").value = !surfaced.length ? "" :
        "DRAFT. Review and edit before sending.\n\n" +
        "Subject: [DRAFT] Funding opportunities for your consideration (" + surfaced.length + " to review)\n\n" +
        greeting() + "\n\n" +
        (RMODE ? "I checked current federal funding opportunities against your research areas. " : "I checked current federal funding opportunities, the funders on the office\u2019s list and Texas state agency pages against " +
          ({ project: "your project description", keywords: "these topics" }[(M.profile || {}).type] || "your research areas") + ". ") +
        surfaced.length + " may be worth a look:\n\n" +
        surfaced.map(function (r) {
          return "• " + r.title + " (" + r.sponsor + ", " + r.number + ")\n" +
                 "  Deadline: " + (dateLong(r.close_date) || "rolling / not stated") +
                 "  |  Internal deadline: " + (dateLong(r.internal_deadline) || "to be set") + "\n" +
                 "  Why it may fit: " + r.rationale + "\n" +
                 "  Eligibility: " + r.eligibility + "\n  " + r.url;
        }).join("\n\n") +
        "\n\nThis is an informational alert, not a recommendation to apply. Please verify every deadline and " +
        "eligibility requirement on the sponsor page before committing time.\n\n[Your name]";

      var tick = $("confirm"), to = $("to"), send = $("send"), why = $("send-why"), sent = $("sent");
      if (!surfaced.length) {
        $("noalert").hidden = false; $("draft").closest(".field").hidden = true; $("sendform").hidden = true; $("draft").disabled = true;
        tick.disabled = true; to.disabled = true;
      }
      var busy = false, recorded = false, toLeft = false;
      function toErr(msg) {                                      // C-01: the error under the field, not only a red border
        var e = $("to-err");
        if (!msg) { if (e) e.parentNode.removeChild(e); to.removeAttribute("aria-invalid"); to.setAttribute("aria-describedby", "to-hint"); return; }
        if (!e) { e = el("p", { class: "field-err", id: "to-err" }, [msg]); to.parentNode.insertBefore(e, to.nextSibling); } else e.textContent = msg;
        to.setAttribute("aria-invalid", "true"); to.setAttribute("aria-describedby", "to-err to-hint");
      }
      function validTo() { return /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(to.value.trim()); }
      function sync() {
        var ok = surfaced.length && tick.checked && validTo() && !busy && !recorded;
        send.disabled = !ok;
        why.hidden = !!ok;
        why.textContent = !validTo() && to.value.trim() ? "Enter a complete email address, such as name@university.edu." :
          !validTo() ? "Add a recipient and tick the confirmation to continue." : !tick.checked ? "Tick the confirmation to continue." :
          recorded ? "This alert is recorded. Change the draft or the recipient to record another." : "";
        toErr(to.value.trim() && !validTo() && (toLeft || $("to-err")) ? "Enter a complete email address, such as name@university.edu." : null);
      }
      function changed() { recorded = false; sync(); }               // C-09: one recording per draft and recipient
      var cp = $("copy-draft");
      if (cp) cp.addEventListener("click", function () {
        var d = $("draft"), done = function (ok) { $("copy-status").textContent = ok ? "Copied." : "The text is selected: copy it with your keyboard."; };
        /* the older route when the Clipboard API is missing or refused; the text is left selected either way */
        var legacy = function () { d.focus(); d.select(); var ok = false; try { ok = document.execCommand("copy"); } catch (e) { /* manual copy */ } done(ok); };
        if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(d.value).then(function () { done(true); }, legacy);
        else legacy();
      });
      tick.addEventListener("change", sync); to.addEventListener("input", changed); $("draft").addEventListener("input", changed);
      var down = false;                                              // a click elsewhere must land before the error line moves things
      document.addEventListener("pointerdown", function () { down = true; }, true);
      document.addEventListener("pointerup", function () { down = false; }, true);
      to.addEventListener("blur", function () {
        function go() { toLeft = true; sync(); }
        if (down) document.addEventListener("pointerup", function () { setTimeout(go, 0); }, { once: true, capture: true }); else go();
      }); sync();
      function done(cls, text) { sent.className = "alert " + cls + " mt2"; sent.textContent = text; sent.hidden = false; sent.focus(); }
      $("sendform").addEventListener("submit", function (e) {
        e.preventDefault(); if (send.disabled) return;
        if (RMODE) { done("success", "Recorded example: nothing was recorded and no email was sent. " + to.value.trim() + " was not contacted."); return; }
        if (isLive()) {
          busy = true; sync();
          api("/api/runs/" + encodeURIComponent(M.run_id) + "/email", { method: "POST", body: { draft: $("draft").value, recipient: to.value.trim(), confirmed: tick.checked } })
            .then(function (r) { recorded = true; done("success", "Alert recorded. No email was sent. " + to.value.trim() + " is recorded in the run log as the recipient." + (r && r.message ? " (" + r.message + ")" : "")); },
                  function (err) { done("error", "Alert not recorded: " + err.message + " Your draft is still here."); })
            .then(function () { busy = false; sync(); });
          return;
        }
        done("success", "Sample mode: nothing was recorded and no email was sent.");
      });
    },

    match: function () {
      var form = $("runform");
      if (LIVE) { wakeEngine(); setupAccess(); }
      setupExample();
      if (DEMO) demoNotice();
      restoreDraft();
      inlineValidation();
      guided(form);
    },

    /* /admin: public status checks only (the same GETs any visitor's browser makes); no private setting is read */
    settings: function () {
      function put(id, node) { var c = $(id); if (c) { clear(c); c.appendChild(node); } }
      if (!LIVE) { ["adm-health", "adm-access", "adm-notice"].forEach(function (id) { put(id, el("span", { class: "nostate" }, ["Not available: this copy of the pages has no engine behind it."])); }); return; }
      api("/api/health").then(function (r) { put("adm-health", el("span", { class: "health ok" }, ["Responding" + (r && r.time ? ", " + new Date(r.time).toLocaleString("en-US", { dateStyle: "medium", timeStyle: "short" }) : "")])); },
        function (e) { put("adm-health", el("span", { class: "health down" }, ["Not responding: " + e.message])); });
      api("/api/access/check").then(function (r) { put("adm-access", document.createTextNode(r && r.required === false ? "Open: searches work without a code, within the daily public limit." : "Access code required.")); },
        function (e) { put("adm-access", document.createTextNode(e.status === 403 && e.code === "missing" ? "Access code required." : "Could not check: " + e.message)); });
      api("/api/notice").then(function (r) { put("adm-notice", document.createTextNode((r && r.notice) || "No notice set.")); },
        function (e) { put("adm-notice", document.createTextNode("Could not check: " + e.message)); });
    }
  };

  function greeting() {
    var pr = M.profile || {};
    if (isLive()) return "Hello,";   // the person who sends this chooses how to address the recipient
    var parts = (pr.investigator || "").replace(/\(fictional\)/, "").trim().split(/\s+/);
    return "Dear Dr. " + (parts[parts.length - 1] || "") + ",";
  }

  /* what a live search could not read, from the server's own report: never "all sources searched" unless they were */
  function coverageGaps(src, c) {
    var gaps = [], tx = String((src || {}).texas_search || ""), n = (c || {}).source_failures || 0;
    if (/^(failed|skipped)/.test(tx)) gaps.push("the Texas web search did not complete");
    if (n) gaps.push(n + (n === 1 ? " page or announcement" : " pages or announcements") + " could not be read");
    return gaps.length ? "Coverage may be incomplete: " + gaps.join(" and ") + "." : "";
  }
  /* which of the three sources a page that could not be read belongs to (L3) */
  function failSource(id) {
    var h = (String(id).match(/^https?:\/\/([^/]+)/) || [])[1] || "";
    if (/(^|\.)grants\.gov$/.test(h)) return "Grants.gov";
    if (/(^|\.)(texas|txdot)\.gov$/.test(h)) return "Texas web search";
    return h ? "Funder list" : "Other";
  }
  /* Data retrieval status (F10a): what this search read from each source, when, and what it missed */
  function retrievalStatus() {
    var line = $("retrieval-line"), dl = $("sources-read"); if (!line || !dl) return;
    var s = M.source || (M.recorded_run && M.recorded_run.source) || {}, c = M.counters || {};
    function row(k, v) { dl.appendChild(el("div", {}, [el("dt", {}, [k]), el("dd", {}, [v])])); }
    if (s.mode === "live" && !s.system) {
      var gaps = coverageGaps(s, c), t = M.retrieved_at;
      row("Grants.gov", (s.grants_gov ? s.grants_gov + ". " : "") + "List read " + (s.grants_gov_listed_at ? stamp(s.grants_gov_listed_at) : "in the 15 minutes before the search") + "; each announcement\u2019s full text read during the search.");
      row("The office\u2019s funder list", (s.funder_list || "Not reported") + ". Each page read during the search.");
      row("Texas state web search", /^(failed|skipped)/.test(String(s.texas_search || "")) ? "Did not complete." : (s.texas_search || "Not reported") + (s.texas_s ? ", in " + Math.round(s.texas_s) + " s." : "."));
      line.textContent = (t ? "Read " + stamp(t) + " \u00b7 " : "") + "3 sources \u00b7 " + (gaps ? "coverage may be incomplete" : "every source read");
      $("retrieval").open = !!gaps;                                // a gap is shown before anyone relies on a result
      var pv = $("provenance"); if (pv) pv.hidden = true;          // the rows above say the same, source by source
      var rr = $("retrieval-rerun"); if (rr) rr.hidden = !gaps;
    } else {
      var rec = (M.recorded_run || {}).recorded_at || s.retrieved_at;
      row(s.system || "Grants.gov", "Recorded " + recStamp(rec) + ". Not read again: deadlines and text may have changed since.");
      line.textContent = "Recorded " + (dateLong(String(rec || "").slice(0, 10)) || "earlier") + " \u00b7 Grants.gov only \u00b7 not read again";
    }
  }
  function stamp(t) { return new Date(t).toLocaleString("en-US", { dateStyle: "medium", timeStyle: "short" }); }

  function provenance() {
    var n = $("provenance"); if (!n) return;
    var s = M.source || (M.recorded_run && M.recorded_run.source);
    if (!s) { n.textContent = ""; return; }
    var when = s.retrieved_at ? (RMODE ? recStamp(s.retrieved_at) : new Date(s.retrieved_at).toLocaleString("en-US", { dateStyle: "medium", timeStyle: "short" })) : null;
    /* a live search (backend sources/live.py) reports what it read from each of the three sources, not one system */
    if (s.mode === "live" && !s.system) {
      var t = M.retrieved_at || M.screened_at;
      /* the server keeps the Grants.gov list in memory for up to 15 minutes; each announcement's full text is read during the search */
      n.textContent = "Sources read for this search: Grants.gov (list read " + (s.grants_gov_listed_at ? stamp(s.grants_gov_listed_at) : "in the 15 minutes before the search") +
        "; each announcement\u2019s full text read during the search), the office\u2019s funder list and a Texas state web search." +
        (t ? " Search finished " + stamp(t) + "." : "") + (coverageGaps(s, M.counters) ? " " + coverageGaps(s, M.counters) : "");
      return;
    }
    n.textContent = "Source: " + s.system + " public API. " +
      (s.mode === "stored copy"
        ? "Read from a stored copy retrieved " + when + (s.records ? " (" + s.records.toLocaleString("en-US") + " records)" : "") + ". " +
          /* store.ingest keeps posted and forecasted records; a search lists only posted ones (pipeline statuses) */
          (function () { var k = (M.counters || {}).opportunities_listed; return s.records && k != null && k < s.records ? "The copy holds posted and forecasted announcements; a search reads only the posted ones, " + k.toLocaleString("en-US") + " of them here. " : ""; })() +
          "Confirm every date on the sponsor page."
        : "Read live from Grants.gov for this search" + (function () { var t = s.retrieved_at || M.screened_at || M.retrieved_at; return t ? " on " + new Date(t).toLocaleString("en-US", { dateStyle: "medium", timeStyle: "short" }) : ""; })() + ".") +
      (RMODE ? " " + asOfLine() : "");
  }

  function downloads() {
    var h = $("dl-hint");
    if (RMODE) {
      ["dl-xlsx", "dl-ics"].forEach(function (id) { var b = $(id); if (b) b.parentNode.removeChild(b); });
      if (h) h.textContent = DEMO_RUN ? "No spreadsheet or calendar file here: this demonstration did not run a search. They are made after a live search."
        : "No spreadsheet or calendar file here: the recorded example is not your search. They are made after a live search.";
    }
    if (!isLive() || !M.run_id) return;
    [["dl-xlsx", "calendar.xlsx", "Download spreadsheet (.xlsx)", "btn"],
     ["dl-ics", "calendar.ics", "Add to calendar (.ics)", "btn secondary"]].forEach(function (p) {
      var old = $(p[0]); if (!old) return;
      var a = el("a", { class: p[3], id: p[0], href: (CFG.api || "") + "/api/runs/" + encodeURIComponent(M.run_id) + "/" + p[1], download: "" }, [p[2]]);
      old.parentNode.replaceChild(a, old);
    });
    if (h) h.textContent = "The spreadsheet and calendar file are built by the engine from this search. If a download does not start, refresh the page and try again.";
  }

  /* press / to jump to the results search */
  document.addEventListener("keydown", function (e) {
    var q = $("q"), t = e.target && e.target.tagName;
    if (e.key === "/" && q && !e.metaKey && !e.ctrlKey && t !== "INPUT" && t !== "TEXTAREA" && t !== "SELECT") { e.preventDefault(); q.focus(); }
  });
  /* B-18: a table wider than its box says so in words, only while it actually scrolls (no gradients: DESIGN.md §4) */
  function scrollHints() {
    document.querySelectorAll(".table-wrap:not(.stack), .table-scroll, .codebox pre").forEach(function (w, i) {
      var over = w.scrollWidth > w.clientWidth + 1, h = w.previousElementSibling;
      if (!(h && h.classList.contains("scroll-hint"))) {
        if (!over) return;
        h = el("p", { class: "hint scroll-hint", id: "scroll-hint-" + i }, [w.tagName === "PRE" ? "Scroll sideways to see every line." : "Scroll sideways to see the whole table."]);
        w.parentNode.insertBefore(h, w); w.setAttribute("aria-describedby", h.id);
      }
      h.hidden = !over;
    });
  }
  var hintQueued = false;
  function queueHints() { if (hintQueued) return; hintQueued = true; requestAnimationFrame(function () { hintQueued = false; scrollHints(); }); }
  document.addEventListener("DOMContentLoaded", function () {
    /* How it works moved off About (6 Dec 2026): old about.html#how|rating|trust|people links land on the new page */
    if (document.body.getAttribute("data-page") === "about" && /^#(how|rating|trust|people)$/.test(location.hash)) { location.replace("how-it-works.html" + location.hash); return; }
    if (window.ResizeObserver) new ResizeObserver(queueHints).observe(document.body);   // also catches tables drawn later
    var p = document.body.getAttribute("data-page");
    wireNewSearch(); wireShellMenu();
    function runPage() {
      if (RMODE) recordedChrome();
      shellState();
      shellContext();
      if (p === "home") { homeSpecimen(M); }
      if (pages[p]) pages[p]();
    }
    DEMO_RUN = DEMO && WORKSPACE && !ON_EXAMPLE && (urlFlag(/[?&]demo=1\b/) || !!readDemo());
    if (ON_EXAMPLE || DEMO_RUN) {
      /* a deploy without a backend, or a visitor who chose the recorded example: no search request to /api/ is made */
      loadRecorded().then(function (m) { M = m; RMODE = true; prepRecorded(); runPage(); },
        function (e) { shellState(); noRun(e.message + " Reload the page to try again."); });
      return;
    }
    shellState();
    if (p === "home") { loadRecorded().then(homeSpecimen, function () { var f = $("homecard"); if (f) f.hidden = true; }); return; }
    if (p === "results" || p === "calendar" || p === "review") {
      loadLive().then(function (m) {
        if (!m) { noRun(); return; }
        M = m; shellContext(); pages[p]();
      }, function (e) { noRun("This search could not be loaded (" + e.message + "). The server may have restarted; start a new search."); });
      return;
    }
    if (pages[p]) pages[p]();
  });
})();
