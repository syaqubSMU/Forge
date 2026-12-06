// Before/after screenshots of the local preview only (127.0.0.1:8772, mock model, local SQLite). No other host is contacted.
// Run: PW_PATH=<playwright> AXE_PATH=<axe-core> node ui-capture.js <before|after> [viewport,...] [shot-id,...]
// "fixture" shots replace POST /api/runs and the calendar call with the recorded example (a real 25 Nov run) so the
// live layout can be seen without a billable search. They are QA fixtures, never shipped in the pages.
const path = require("path"), fs = require("fs"), vm = require("vm");
const { chromium } = require(process.env.PW_PATH);
const axeSrc = process.env.AXE_PATH ? fs.readFileSync(path.join(process.env.AXE_PATH, "axe.min.js"), "utf8") : null;
const BASE = process.env.UI_BASE || "http://127.0.0.1:8772";   // the design loop uses the replay harness on 8773
const phase = process.argv[2] || "after";
const VPS = { "1920": [1920, 1080], "1440": [1440, 900], "1280": [1280, 800], "1024": [1024, 768], "768": [768, 1024], "390": [390, 844], "320": [320, 640], "900": [900, 1000], "600": [600, 900] };
const want = (process.argv[3] || "1920,1440,1280,1024,768,390,320").split(",");
const only = process.argv[4] ? process.argv[4].split(",") : null;
// Full-page shots only: the guided form's sticky action bar is laid out in flow so it does not cover content mid-image.
const FULLPAGE_CSS = ".gbar{position:static!important}";
const OUT = path.resolve(__dirname, "..", "screenshots", phase);

const sandbox = { window: {} }; vm.runInNewContext(fs.readFileSync(path.resolve(__dirname, "../../../public/signal/recorded-run.js"), "utf8"), sandbox);
const M = sandbox.window.MOCK;
function addDays(iso, k) { const d = new Date(iso + "T00:00:00Z"); d.setUTCDate(d.getUTCDate() + k); return d.toISOString().slice(0, 10); }
const FIX_RUN = { input: { minfit: "All", funders: "Federal only", name: M.profile.investigator, lanes: M.recorded_run.input_sent.profile.lanes, type: "pi_name" },
  response: { run_id: "qa-fixture", results: M.results, counters: M.counters, retrieved_at: M.retrieved_at, source: M.recorded_run.source },
  savedAt: new Date().toISOString() };
const groups = { Fixed: [], Rolling: [], Watch: [] };
M.results.filter((r) => r.fit).forEach((r) => (r.status === "Rolling" ? groups.Rolling : r.status === "Watch" ? groups.Watch : groups.Fixed)
  .push({ url: r.url, status: r.status || "Open", flags: r.flags || [], internal_deadline: r.close_date ? addDays(r.close_date, -14) : null, amount: null, next_action: null }));
const FIX_CAL = { lead_days: 14, groups };

// id -> { path, setup: "recorded" | "fixture" | "none", act: async (page) => {} , full?: bool }
// Walk the guided form to a step: choose the mode, fill the example (researcher) or a short text, Continue.
async function walk(p, mode, to) {
  const order = ["type", "details", "criteria", "review"];
  await p.check('input[name=mode][value="' + mode + '"]', { force: true }); await p.click("#g-next");
  if (to === "details") return;
  if (mode === "pi") await p.click("#example");
  else await p.fill(mode === "project" ? "#abstract" : "#kw", mode === "project" ? "Low-cost sensors for early detection of crop disease in smallholder farms." : "Molecular biophysics, biological sensing, photochemistry");
  for (let i = 1; i < order.indexOf(to); i++) await p.click("#g-next");
  await p.waitForSelector('.gshell[data-step="' + to + '"]', { timeout: 5000 });
}
const SHOTS = {
  "home": { path: "/index.html" },
  // Find funding is a guided form: states walk the steps the way a person does (choose, Continue, fill, Continue ...)
  "match-type": { path: "/match.html" },
  "match-type-error": { path: "/match.html", act: async (p) => { await p.click("#g-next"); } },
  "match-researcher": { path: "/match.html", act: async (p) => { await walk(p, "pi", "details"); } },
  "match-project": { path: "/match.html", act: async (p) => { await walk(p, "project", "details"); } },
  "match-keywords": { path: "/match.html", act: async (p) => { await walk(p, "keywords", "details"); } },
  "match-validation": { path: "/match.html", act: async (p) => { await walk(p, "pi", "details"); await p.click("#g-next"); } },
  "match-criteria": { path: "/match.html", act: async (p) => { await walk(p, "pi", "criteria"); } },
  "match-advanced": { path: "/match.html", act: async (p) => { await walk(p, "pi", "criteria"); await p.click("details.advanced summary"); } },
  "match-review": { path: "/match.html", act: async (p) => { await walk(p, "pi", "review"); } },
  "match-processing": { path: "/match.html", setup: "slowrun", act: async (p) => { await walk(p, "pi", "review"); await p.waitForFunction(() => !document.getElementById("runbtn").disabled, null, { timeout: 8000 }).catch(() => {}); await p.click("#runbtn"); await p.waitForTimeout(1500); } },
  "match-error-502": { path: "/match.html", setup: "err502", act: async (p) => { await walk(p, "pi", "review"); await p.waitForFunction(() => !document.getElementById("runbtn").disabled, null, { timeout: 8000 }).catch(() => {}); await p.click("#runbtn"); await p.waitForSelector("#runerror:not([hidden])", { timeout: 60000 }); } },
  "match-recorded-input": { path: "/match.html", setup: "recorded" },
  "results-recorded": { path: "/results.html", setup: "recorded" },
  "results-detail": { path: "/results.html", setup: "recorded", act: async (p) => { const b = p.locator(".row-open").nth(1); if (await b.count()) await b.click(); } },
  "results-evidence": { path: "/results.html", setup: "recorded", act: async (p) => { const b = p.locator(".row-open").first(); if (await b.count()) await b.click(); const c = p.locator("#detail details.calc summary"); if (await c.count()) await c.click(); } },
  "results-filter-empty": { path: "/results.html", setup: "recorded", act: async (p) => { await p.fill("#q", "zzzz-no-match"); } },
  "results-fixture-live": { path: "/results.html", setup: "fixture" },
  "results-no-run": { path: "/results.html" },
  "calendar-recorded": { path: "/calendar.html", setup: "recorded" },
  "calendar-fixture-live": { path: "/calendar.html", setup: "fixture" },
  "review-recorded": { path: "/review.html", setup: "recorded" },
  "review-fixture-live": { path: "/review.html", setup: "fixture" },
  "how-it-works": { path: "/how-it-works.html" },
  "about-old-anchor": { path: "/about.html#rating" },   // must land on how-it-works.html#rating
  "about": { path: "/about.html" },
  "admin": { path: "/admin/" },
  "settings": { path: "/settings.html" },
  "technical": { path: "/technical.html" },
};

(async () => {
  const browser = await chromium.launch();
  const axeAll = [], manifest = [];
  for (const vpName of want) {
    const vp = VPS[vpName]; if (!vp) continue;
    for (const [id, s] of Object.entries(SHOTS)) {
      if (only && !only.includes(id)) continue;
      const ctx = await browser.newContext({ viewport: { width: vp[0], height: vp[1] }, reducedMotion: "reduce" });
      const page = await ctx.newPage();
      await page.route("**/*", (route) => {
        const u = route.request().url();
        if (!u.startsWith(BASE)) return route.abort();                       // local preview only
        if (s.setup === "fixture" && /\/api\/runs\/qa-fixture\/calendar$/.test(u)) return route.fulfill({ json: FIX_CAL });
        if (s.setup === "slowrun" && /\/api\/runs$/.test(u)) return;          // never answered: shows the waiting state
        // the engine's own 502 wording (backend/app/main.py), so no search reaches any backend
        if (s.setup === "err502" && /\/api\/runs$/.test(u)) return route.fulfill({ status: 502, json: { detail: "The model could not be reached, so nothing was rated. The attempt was logged; please try again later." } });
        return route.continue();
      });
      if (s.setup === "recorded") await ctx.addInitScript(() => sessionStorage.setItem("signal.mode", "recorded"));
      if (s.setup === "fixture") await ctx.addInitScript((run) => sessionStorage.setItem("signal.run", JSON.stringify(run)), FIX_RUN);
      try {
        const r = await page.goto(BASE + s.path, { waitUntil: "networkidle", timeout: 30000 });
        if (s.act) await s.act(page);
        await page.waitForTimeout(500);
        const dir = path.join(OUT, vpName); fs.mkdirSync(dir, { recursive: true });
        const file = path.join(dir, id + ".png");
        await page.evaluate(() => window.scrollTo(0, 0)); await page.screenshot({ path: file, fullPage: true, animations: "disabled", style: FULLPAGE_CSS });
        manifest.push({ id, viewport: vpName, status: r && r.status(), file: path.relative(OUT, file) });
        if (axeSrc && vpName === "1440") {
          await page.addScriptTag({ content: axeSrc });
          const res = await page.evaluate(async () => await window.axe.run(document, { runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"] } }));
          axeAll.push({ id, violations: res.violations.map((v) => ({ id: v.id, impact: v.impact, help: v.help, nodes: v.nodes.length, sample: v.nodes.slice(0, 3).map((n) => n.target.join(" ")) })) });
        }
      } catch (e) { manifest.push({ id, viewport: vpName, error: String(e).slice(0, 200) }); }
      await ctx.close();
    }
  }
  await browser.close();
  fs.mkdirSync(OUT, { recursive: true });
  fs.writeFileSync(path.join(OUT, "manifest.json"), JSON.stringify(manifest, null, 1));
  if (axeAll.length) fs.writeFileSync(path.join(OUT, "axe.json"), JSON.stringify(axeAll, null, 1));
  const bad = manifest.filter((m) => m.error); console.log(manifest.length + " shots, " + bad.length + " errors"); bad.forEach((b) => console.log(b.viewport, b.id, b.error));
  axeAll.forEach((a) => a.violations.length && console.log("axe", a.id, a.violations.map((v) => v.id + "(" + v.nodes + ")").join(" ")));
})();
