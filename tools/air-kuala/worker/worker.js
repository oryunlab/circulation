// Air Kuala: live JPS river levels for the browser.
// JPS Public InfoBanjir has no API and no CORS header, so the page can't read it directly.
// This Worker reads the Kuala Lumpur water-level table, keeps the three confluence stations,
// and returns the same JSON as levels.json, with CORS, cached for 10 minutes.
const URL_JPS = "https://publicinfobanjir.water.gov.my/aras-air/data-paras-air/aras-air-data/?state=WLH&district=ALL&station=ALL&lang=en";
const STATIONS = { klang: "3116435", gombak: "3116439", confluence: "3116436" };
const TTL = 600; // seconds; JPS updates every 15 min
const CORS = { "Access-Control-Allow-Origin": "*", "Content-Type": "application/json; charset=utf-8" };

const strip = s => s.replace(/<[^>]+>/g, "").replace(/&nbsp;/g, " ").replace(/&amp;/g, "&").replace(/&#0?39;/g, "'").trim();
const num = s => { const n = parseFloat(s); return Number.isFinite(n) ? n : null; };

function parse(page) {
  const rows = {};
  for (const [, tr] of page.matchAll(/<tr[^>]*>([\s\S]*?)<\/tr>/g)) {
    const c = [...tr.matchAll(/<td[^>]*>([\s\S]*?)<\/td>/g)].map(m => strip(m[1]));
    if (c.length >= 12) rows[c[1]] = c;
  }
  const out = { source: "JPS Public InfoBanjir", fetched: new Date().toISOString().replace(/\.\d+Z$/, "+00:00"), stations: {} };
  for (const [key, id] of Object.entries(STATIONS)) {
    const c = rows[id]; if (!c) continue;
    out.stations[key] = { id, name: c[2], updated: c[6], level: num(c[7]), normal: num(c[8]), alert: num(c[9]), warning: num(c[10]), danger: num(c[11]) };
  }
  if (Object.keys(out.stations).length < 3) throw new Error("station rows not found; the JPS page may have changed");
  return out;
}

export default {
  async fetch(request, env, ctx) {
    if (request.method === "OPTIONS") return new Response(null, { headers: { ...CORS, "Access-Control-Allow-Methods": "GET" } });
    const cache = caches.default, key = new Request("https://air-kuala.cache/levels.json");
    const hit = await cache.match(key);
    if (hit) return hit;
    try {
      const r = await fetch(URL_JPS, { headers: { "User-Agent": "Mozilla/5.0 (Air Kuala artwork)" }, cf: { cacheTtl: 0 } });
      if (!r.ok) throw new Error("JPS " + r.status);
      const body = JSON.stringify(parse(await r.text()));
      const res = new Response(body, { headers: { ...CORS, "Cache-Control": `public, max-age=${TTL}` } });
      ctx.waitUntil(cache.put(key, res.clone()));
      return res;
    } catch (e) {
      return new Response(JSON.stringify({ error: String(e.message || e) }), { status: 502, headers: CORS });
    }
  },
};
