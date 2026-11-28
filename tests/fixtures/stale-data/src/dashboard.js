// Broken: fetches once on mount, never refetches or checks staleness.
let stocks = null;
async function load() {
  const res = await fetch("/api/stocks");
  stocks = (await res.json()).data;
}
load();
