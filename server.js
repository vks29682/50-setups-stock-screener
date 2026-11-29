// Run: node server.js   (Node 18+ required, no npm install needed)
const http = require("http");
const fs = require("fs");
const path = require("path");

const PORT = process.env.PORT || 3000;
const INTERVALS = ["15m", "60m", "1d", "1wk"];
const RANGES = ["5d", "1mo", "6mo", "2y"];
const cache = new Map(); // key -> {t, body}
const TTL = 60 * 1000;

async function yahoo(symbol, interval, range) {
  const q = `interval=${interval}&range=${range}&includePrePost=false`;
  const hosts = ["query1", "query2"];
  let lastErr;
  for (const h of hosts) {
    try {
      const r = await fetch(`https://${h}.finance.yahoo.com/v8/finance/chart/${encodeURIComponent(symbol)}?${q}`, {
        headers: { "User-Agent": "Mozilla/5.0 (compatible; screener/1.0)", Accept: "application/json" },
      });
      if (!r.ok) throw new Error("Yahoo HTTP " + r.status);
      const j = await r.json();
      const res = j.chart && j.chart.result && j.chart.result[0];
      if (!res) throw new Error((j.chart && j.chart.error && j.chart.error.description) || "No data");
      const ts = res.timestamp || [];
      const qt = res.indicators.quote[0];
      const candles = [];
      for (let i = 0; i < ts.length; i++) {
        if (qt.open[i] == null || qt.high[i] == null || qt.low[i] == null || qt.close[i] == null) continue;
        candles.push({ t: ts[i] * 1000, o: qt.open[i], h: qt.high[i], l: qt.low[i], c: qt.close[i], v: qt.volume[i] || 0 });
      }
      return { symbol, currency: res.meta.currency, price: res.meta.regularMarketPrice, candles };
    } catch (e) {
      lastErr = e;
    }
  }
  throw lastErr;
}

http
  .createServer(async (req, res) => {
    const u = new URL(req.url, "http://localhost");
    if (u.pathname === "/api/candles") {
      const symbol = u.searchParams.get("symbol") || "";
      const interval = u.searchParams.get("interval") || "1d";
      const range = u.searchParams.get("range") || "6mo";
      if (!/^[A-Za-z0-9.&^=\-]{1,20}$/.test(symbol) || !INTERVALS.includes(interval) || !RANGES.includes(range)) {
        res.writeHead(400, { "Content-Type": "application/json" });
        return res.end(JSON.stringify({ error: "bad params" }));
      }
      const key = [symbol, interval, range].join("|");
      const hit = cache.get(key);
      res.setHeader("Content-Type", "application/json");
      if (hit && Date.now() - hit.t < TTL) return res.end(hit.body);
      try {
        const body = JSON.stringify(await yahoo(symbol, interval, range));
        cache.set(key, { t: Date.now(), body });
        res.end(body);
      } catch (e) {
        res.writeHead(502);
        res.end(JSON.stringify({ error: String(e.message || e) }));
      }
      return;
    }
    if (u.pathname === "/" || u.pathname === "/index.html") {
      res.writeHead(200, { "Content-Type": "text/html; charset=utf-8" });
      return res.end(fs.readFileSync(path.join(__dirname, "index.html")));
    }
    res.writeHead(404);
    res.end("Not found");
  })
  .listen(PORT, () => console.log(`Screener running: http://localhost:${PORT}`));
