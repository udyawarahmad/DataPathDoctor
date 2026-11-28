const express = require("express");
const app = express();
let cache = null;
let cachedAt = 0;
const TTL_MS = 3600 * 1000; // BUG: 1 hour TTL, no invalidation on update
app.get("/api/stocks", (req, res) => {
  if (cache && Date.now() - cachedAt < TTL_MS) {
    return res.json({ data: cache, stale: true, cachedAt });
  }
  cache = [{ symbol: "RELIANCE", price: 2450.5 }];
  cachedAt = Date.now();
  res.json({ data: cache, stale: false, cachedAt });
});
app.listen(3000);
