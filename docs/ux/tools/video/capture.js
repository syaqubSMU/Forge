#!/usr/bin/env node
/* Step 2: deterministic screen capture from the RECORDED example pages (static server, no engine, no model).
     node capture.js [--out out] [--base http://localhost:8766/signal/] [--fps 30] [--only 4]
   For every scene in out/timeline.json it opens the page at 1920x1080, positions the camera for each frame from an easing
   curve (scroll, push-in, click), adds the burned-in scene caption, a small cursor and, in scene 8, the end card, and saves
   PNG frames to out/frames/sNN/00001.png ... The overlays exist only in the capture, never in the site.
   Scenes after the first are captured crossfade_s longer so the assembly can cross-fade them. */
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path");
const arg = (k, d) => { const i = process.argv.indexOf("--" + k); return i > 0 ? process.argv[i + 1] : d; };
const OUT = arg("out", "out"), BASE = arg("base", "http://localhost:8766/signal/"), ONLY = arg("only", null);
const cfg = JSON.parse(fs.readFileSync(path.join(__dirname, "scenes.json"), "utf8"));
const FPS = parseInt(arg("fps", cfg.fps), 10);
const tl = JSON.parse(fs.readFileSync(path.join(OUT, "timeline.json"), "utf8"));
const ease = (x) => (x < 0 ? 0 : x > 1 ? 1 : x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const lerp = (a, b, x) => a + (b - a) * x;
const seg = (u, a, b) => ease((u - a) / (b - a));      // eased progress of u inside [a, b]

const CSS = `
 html{scroll-behavior:auto!important}
 *{animation:none!important;transition:none!important;caret-color:transparent!important}
 #vid-cap{position:fixed;left:50%;bottom:150px;transform:translateX(-50%);max-width:1400px;padding:16px 26px;background:rgba(33,49,89,.94);color:#fff;
   font:600 32px/1.3 Inter,system-ui,-apple-system,"Segoe UI",sans-serif;border-left:8px solid #F04B4C;border-radius:10px;z-index:2147483000;text-align:left}
 #vid-cur{position:fixed;width:30px;height:30px;z-index:2147483600;pointer-events:none;left:-100px;top:-100px}
 #vid-ring{position:fixed;width:46px;height:46px;border:4px solid #F04B4C;border-radius:50%;z-index:2147483500;pointer-events:none;left:-100px;top:-100px;opacity:0}
 .vid-hl{outline:5px solid #F04B4C!important;outline-offset:6px!important;border-radius:8px}
 #vid-end{position:fixed;inset:0;background:#213159;z-index:2147483200;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:34px;opacity:0}
 #vid-end img{width:560px}
 #vid-end .addr{font:700 78px/1.1 Inter,system-ui,sans-serif;color:#fff;letter-spacing:.01em}
 #vid-end .contact{font:500 34px/1.3 Inter,system-ui,sans-serif;color:#EAF1FB}
`;

async function prep(p, sc) {
  await p.addStyleTag({ content: CSS });
  await p.evaluate(({ caption, hideContact }) => {
    document.querySelectorAll("video").forEach((v) => { v.pause(); try { v.currentTime = 0; } catch (e) {} });
    const bar = document.querySelector(".rec-bar"), hdr = document.querySelector("header.nav");
    const H = bar ? bar.offsetHeight : 0, HH = hdr ? hdr.offsetHeight : 0;
    const st = document.createElement("style");
    st.textContent = `.rec-bar{position:sticky;top:0;z-index:100}header.nav{top:${H}px!important}.subbar{top:${H + HH}px!important}` +
      (hideContact ? ".copyright{visibility:hidden}" : "");
    document.head.appendChild(st);
    const cap = document.createElement("div"); cap.id = "vid-cap"; cap.textContent = caption; document.body.appendChild(cap);
    const cur = document.createElement("div"); cur.id = "vid-cur";
    cur.innerHTML = '<svg viewBox="0 0 24 24" width="30" height="30"><path d="M3 2l17 10-7.5 1.8L9 21z" fill="#fff" stroke="#213159" stroke-width="1.6" stroke-linejoin="round"/></svg>';
    document.body.appendChild(cur);
    const ring = document.createElement("div"); ring.id = "vid-ring"; document.body.appendChild(ring);
  }, { caption: sc.caption, hideContact: !cfg.show_contact_on_end_card || sc.id !== 8 });
}
const top = (p, sel) => p.evaluate((s) => { const e = document.querySelector(s); return e ? e.getBoundingClientRect().top + window.scrollY : 0; }, sel);
const scrollTo = (p, y) => p.evaluate((v) => window.scrollTo(0, v), Math.max(0, y));
const cursor = (p, x, y, ringOpacity) => p.evaluate(({ x, y, o }) => {
  const c = document.getElementById("vid-cur"), r = document.getElementById("vid-ring");
  c.style.left = x + "px"; c.style.top = y + "px"; r.style.left = (x - 12) + "px"; r.style.top = (y - 12) + "px"; r.style.opacity = o;
}, { x, y, o: ringOpacity || 0 });
const center = (p, sel) => p.evaluate((s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return { x: r.left + r.width / 2, y: r.top + r.height / 2 }; }, sel);
const zoom = (p, s, ox, oy) => p.evaluate(({ s, ox, oy }) => {
  document.documentElement.style.overflow = "hidden";
  document.body.style.transformOrigin = ox + "px " + oy + "px"; document.body.style.transform = "scale(" + s + ")";
}, { s, ox, oy });

const cams = {
  1: async (p) => { await scrollTo(p, 0); const c = await center(p, "#homecard mark") || { x: 1400, y: 500 }; return async (u) => { await zoom(p, lerp(1, 1.14, ease(u)), c.x, c.y); }; },
  2: async (p) => {
    const y = (await top(p, "#how")) - 150; await scrollTo(p, y);
    const steps = await p.$$(".flow li");
    return async (u) => {
      const on = u < 0.2 ? [] : u < 0.35 ? [0] : u < 0.5 ? [1] : u < 0.65 ? [2] : u < 0.8 ? [3] : [3, 4];
      await p.evaluate((o) => document.querySelectorAll(".flow li").forEach((l, i) => l.classList.toggle("vid-hl", o.includes(i))), on);
    };
  },
  3: async (p) => { await scrollTo(p, 0); const c = await center(p, "main .card") || { x: 700, y: 500 }; return async (u) => { await zoom(p, lerp(1, 1.06, ease(u)), c.x, c.y); }; },
  4: async (p) => {
    const y0 = (await top(p, "article.result")) - 150; await scrollTo(p, y0);
    const sum = await center(p, "article.result details.evidence > summary");
    let opened = false;
    return async (u) => {
      const a = seg(u, 0.12, 0.36);
      if (sum) await cursor(p, lerp(1650, sum.x - 200, a), lerp(760, sum.y, a), u > 0.36 && u < 0.44 ? 1 : 0);
      if (u >= 0.4 && !opened) { opened = true; await p.evaluate(() => { const d = document.querySelector("article.result details.evidence"); if (d) d.open = true; }); }
      if (opened) await scrollTo(p, y0 + 300 * seg(u, 0.5, 0.78));
    };
  },
  5: async (p) => {
    const y1 = (await top(p, "#soon")) - 190, y2 = (await top(p, "table caption")) - 150; await scrollTo(p, y1);
    const dx = await p.evaluate(() => { const ts = document.querySelector(".table-scroll"); const th = ts && ts.querySelector("thead th:nth-child(3)"); const first = ts && ts.querySelector("thead th:nth-child(1)"); return th && first ? th.offsetLeft - first.offsetWidth - 30 : 0; });
    return async (u) => {
      await scrollTo(p, lerp(y1, y2, seg(u, 0.4, 0.62)));
      await p.evaluate((x) => { const ts = document.querySelector(".table-scroll"); if (ts) ts.scrollLeft = x; }, dx * seg(u, 0.66, 0.9));
    };
  },
  6: async (p) => {
    const y1 = (await top(p, "#draft")) - 190, y2 = (await top(p, "#sendform")) - 330; await scrollTo(p, y1);
    let ticked = false;
    return async (u) => {
      await scrollTo(p, lerp(y1, y2, seg(u, 0.25, 0.5)));
      const c = await center(p, "#confirm");
      if (c && u > 0.5) { const a = seg(u, 0.5, 0.66); await cursor(p, lerp(1500, c.x + 12, a), lerp(700, c.y + 4, a), u > 0.66 && u < 0.74 ? 1 : 0); }
      if (u >= 0.68 && !ticked) { ticked = true; await p.evaluate(() => { const c = document.getElementById("confirm"); if (c && !c.checked) c.click(); }); }
    };
  },
  7: async (p) => {
    const y1 = (await top(p, "#limits .card")) - 200, y2 = (await top(p, ".notice.warn")) - 300; await scrollTo(p, y1);
    return async (u) => {
      const yEnd = await p.evaluate(() => document.documentElement.scrollHeight - innerHeight);
      const y = u < 0.5 ? lerp(y1, y1 + 60, seg(u, 0.1, 0.45)) : u < 0.8 ? lerp(y1 + 60, y2, seg(u, 0.5, 0.75)) : lerp(y2, yEnd, seg(u, 0.8, 0.98));
      await scrollTo(p, y);
    };
  },
  8: async (p, sc, dur) => {
    const y = (await top(p, "#explainer .btn-row")) - 420; await scrollTo(p, y);
    await p.evaluate(({ addr, contact }) => {
      const e = document.createElement("div"); e.id = "vid-end";
      e.innerHTML = '<img src="assets/forge-signal-logo-on-dark.svg" alt=""><div class="addr"></div>' + (contact ? '<div class="contact"></div>' : "");
      e.querySelector(".addr").textContent = addr; if (contact) e.querySelector(".contact").textContent = contact;
      document.body.appendChild(e);
    }, { addr: cfg.address, contact: cfg.show_contact_on_end_card ? "For more information, contact the project owner (see the page footer)" : null });
    const endStart = dur - (sc.end_card_s || 0);
    return async (u, ts) => {
      const o = ts >= endStart ? Math.min(1, (ts - endStart) / 0.3) : 0;
      await p.evaluate((v) => { document.getElementById("vid-end").style.opacity = v; document.getElementById("vid-cap").style.opacity = v ? 0 : 1; }, o);
    };
  },
};

(async () => {
  const b = await chromium.launch();
  for (let i = 0; i < tl.scenes.length; i++) {
    const sc = tl.scenes[i];
    if (ONLY && String(sc.id) !== String(ONLY)) continue;
    const last = i === tl.scenes.length - 1;
    const vdur = sc.dur + (last ? 0 : cfg.crossfade_s);
    const n = Math.max(2, Math.round(vdur * FPS));
    const dir = path.join(OUT, "frames", "s" + String(sc.id).padStart(2, "0")); fs.mkdirSync(dir, { recursive: true });
    for (const f of fs.readdirSync(dir)) fs.unlinkSync(path.join(dir, f));
    const ctx = await b.newContext({ viewport: { width: cfg.width, height: cfg.height }, deviceScaleFactor: 1 });
    const p = await ctx.newPage();
    const api = []; p.on("request", (r) => { if (r.url().includes("/api/")) api.push(r.url()); });
    await p.goto(BASE + sc.page); await p.waitForSelector(".rec-bar", { timeout: 15000 }); await p.waitForTimeout(700);
    await prep(p, sc);
    const cam = await cams[sc.id](p, sc, sc.dur);
    const t0 = Date.now();
    for (let f = 0; f < n; f++) {
      const ts = f / FPS;
      await cam(Math.min(1, ts / sc.dur), ts);
      await p.screenshot({ path: path.join(dir, String(f + 1).padStart(5, "0") + ".png"), animations: "disabled" });
    }
    console.log("scene " + sc.id + ": " + n + " frames in " + ((Date.now() - t0) / 1000).toFixed(0) + " s" + (api.length ? "  WARNING: " + api.length + " /api/ requests" : ""));
    await ctx.close();
  }
  await b.close();
})();
