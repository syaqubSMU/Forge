// Live-mode flows and engine error states, against the offline replay harness only (127.0.0.1:8773, mock model,
// scratch SQLite, no Grants.gov or Anthropic calls). Error states come from the real backend by changing scratch-DB
// settings, so the messages are the engine's own; 502 and network failure are Playwright fixtures.
// Run: PW_PATH=<playwright> AXE_PATH=<axe-core> HARNESS_TOKEN_FILE=<path> node ui-flows.js <phase> [viewport,...]
const path = require("path"), fs = require("fs");
const { chromium } = require(process.env.PW_PATH);
const axeSrc = process.env.AXE_PATH ? fs.readFileSync(path.join(process.env.AXE_PATH, "axe.min.js"), "utf8") : null;
const BASE = "http://127.0.0.1:8773";
const TOKEN = fs.readFileSync(process.env.HARNESS_TOKEN_FILE, "utf8").trim();   // read, never printed
const phase = process.argv[2] || "flows";
const VPS = { "1440": [1440, 900], "390": [390, 844] };
const want = (process.argv[3] || "1440,390").split(",");
// Full-page shots only: the guided form's sticky action bar is laid out in flow so it does not cover content mid-image.
const FULLPAGE_CSS = ".gbar{position:static!important}";
const OUT = path.resolve(__dirname, "..", "screenshots", phase, "flows");
const SAFE = { require_access_code: false, rate_limit_per_hour: 500, daily_cap: 500, public_daily_cap: 500 };
const RECIPIENT = "reviewer@example.org";                                         // reserved domain; email_mode stays "dummy"

async function settings(changes) {
  const r = await fetch(BASE + "/api/admin/settings", { method: "PUT", headers: { "content-type": "application/json", "x-admin-token": TOKEN }, body: JSON.stringify(changes) });
  if (!r.ok) throw new Error("settings " + r.status);
}
async function startRun(p) {
  await p.goto(BASE + "/match.html", { waitUntil: "networkidle" });
  await p.waitForFunction(() => !document.getElementById("runbtn").disabled, null, { timeout: 15000 }).catch(() => {});
  await p.check('input[name=mode][value="pi"]', { force: true }); await p.click("#g-next");   // guided form: type, details, criteria, review
  await p.click("#example"); await p.click("#g-next"); await p.click("#g-next");
  await p.waitForSelector('.gshell[data-step="review"]', { timeout: 5000 });
  await p.click("#runbtn", { force: true });   // force: with an access code required the button is held disabled, and the panel is the state
}
const ERR = (opts) => async (p) => { await startRun(p); await p.waitForSelector("#runerror:not([hidden]), #access-code", { timeout: 60000 }); };

// id -> { set?: settings, route?: (url, route) => handled, act }
const FLOWS = {
  "live-done": { act: async (p) => { await startRun(p); await p.waitForSelector("#done:not([hidden])", { timeout: 120000 }); } },
  "live-results": { after: "live-done", path: "/results.html" },
  "live-detail": { after: "live-done", path: "/results.html", act: async (p) => { await p.locator(".row-open").first().click(); await p.locator("#detail details.calc summary").first().click().catch(() => {}); } },
  "live-calendar": { after: "live-done", path: "/calendar.html" },
  "live-review-empty": { after: "live-done", path: "/review.html", act: async (p) => { await p.click("#to"); await p.keyboard.press("Tab"); } },
  "live-review-bad-recipient": { after: "live-done", path: "/review.html", act: async (p) => { await p.fill("#to", "not-an-address"); await p.check("#confirm"); } },
  "live-review-no-confirm": { after: "live-done", path: "/review.html", act: async (p) => { await p.fill("#to", RECIPIENT); } },
  "live-review-sent": { after: "live-done", path: "/review.html", act: async (p) => { await p.fill("#to", RECIPIENT); await p.check("#confirm"); await p.click("#send"); await p.waitForSelector("#sent:not([hidden])", { timeout: 15000 }); } },
  "live-review-send-fail": { after: "live-done", path: "/review.html", route: (u, r) => /\/email$/.test(u) && r.abort(), act: async (p) => { await p.fill("#to", RECIPIENT); await p.check("#confirm"); await p.click("#send"); await p.waitForSelector("#sent:not([hidden])", { timeout: 15000 }); } },
  "err-403-access": { set: { require_access_code: true }, act: ERR() },
  "err-429-rate": { set: { rate_limit_per_hour: 0 }, act: ERR() },
  "err-503-daily": { set: { daily_cap: 0 }, act: ERR() },
  "err-503-public": { set: { public_daily_cap: 0 }, act: ERR() },
  // budget: the mock adapter records no spend, so "reached" cannot occur on the harness; fixture with the engine's own wording
  "err-503-budget": { route: (u, r) => /\/api\/runs$/.test(u) && r.fulfill({ status: 503, json: { detail: { code: "budget_reached", message: "The pilot's AI budget has been used up, so live searches are paused. You can look at the recorded example instead. For additional searches, please contact Shazia Yaqub through the ITOM 6216 course." } } }), act: ERR() },
  "err-503-source": { route: (u, r) => /\/api\/runs$/.test(u) && r.fulfill({ status: 503, json: { detail: "The funding source could not be read right now. The attempt was logged." } }), act: ERR() },
  "err-network": { route: (u, r) => /\/api\/runs$/.test(u) && r.abort("internetdisconnected"), act: ERR() },
};

(async () => {
  const browser = await chromium.launch();
  const report = [];
  for (const vpName of want) {
    const vp = VPS[vpName]; if (!vp) continue;
    let liveState = null;                                                     // sessionStorage after a real harness run
    for (const [id, f] of Object.entries(FLOWS)) {
      const ctx = await browser.newContext({ viewport: { width: vp[0], height: vp[1] }, reducedMotion: "reduce", acceptDownloads: true });
      const page = await ctx.newPage(); const errors = [];
      page.on("pageerror", (e) => errors.push(String(e).slice(0, 160)));
      page.on("console", (m) => m.type() === "error" && errors.push(m.text().slice(0, 160)));
      await page.route("**/*", (route) => {
        const u = route.request().url();
        if (!u.startsWith(BASE)) return route.abort();                         // harness only
        if (f.route && f.route(u, route)) return;
        return route.continue();
      });
      if (f.after) await ctx.addInitScript((st) => { for (const k in st) sessionStorage.setItem(k, st[k]); }, liveState || {});
      const row = { id, viewport: vpName };
      try {
        await settings(Object.assign({}, SAFE, f.set || {}));
        if (f.path) await page.goto(BASE + f.path, { waitUntil: "networkidle" });
        if (f.act) await f.act(page);
        await page.waitForTimeout(400);
        if (id === "live-done") liveState = await page.evaluate(() => Object.assign({}, sessionStorage));
        if (id === "live-calendar") {
          for (const dl of ["#dl-xlsx", "#dl-ics"]) {
            const href = await page.getAttribute(dl, "href");
            const r = href ? await page.request.get(new URL(href, page.url()).href) : null;
            row[dl] = r ? r.status() + " " + (r.headers()["content-type"] || "") + " " + (await r.body()).length + "B" : "no href";
          }
        }
        row.message = await page.evaluate(() => { const e = document.querySelector("#runerror:not([hidden]), #sent:not([hidden]), #send-why:not([hidden])"); return e ? e.innerText.replace(/\s+/g, " ").slice(0, 400) : null; });
        const dir = path.join(OUT, vpName); fs.mkdirSync(dir, { recursive: true });
        await page.evaluate(() => window.scrollTo(0, 0)); await page.screenshot({ path: path.join(dir, id + ".png"), fullPage: true, animations: "disabled", style: FULLPAGE_CSS });
        row.overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
        if (axeSrc && vpName === "1440") {
          await page.addScriptTag({ content: axeSrc });
          const res = await page.evaluate(async () => await window.axe.run(document, { runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"] } }));
          row.axe = res.violations.map((v) => v.id + "(" + v.nodes.length + ")");
        }
      } catch (e) { row.error = String(e).slice(0, 200); }
      row.console = errors;
      report.push(row); await ctx.close();
    }
  }
  await settings(SAFE);
  await browser.close();
  fs.mkdirSync(OUT, { recursive: true });
  fs.writeFileSync(path.join(OUT, "flows.json"), JSON.stringify(report, null, 1));
  report.forEach((r) => console.log(r.viewport, r.id, r.error ? "ERROR " + r.error : "", r.message || "", r["#dl-xlsx"] || "", r["#dl-ics"] || "", r.overflow ? "OVERFLOW" : "", (r.axe || []).join(" "), r.console.length ? "console:" + r.console.length : ""));
})();
