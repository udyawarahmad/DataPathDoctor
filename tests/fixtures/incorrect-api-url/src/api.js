// Broken: singular "stock" — backend serves "/api/stocks".
async function getStocks() {
  const res = await fetch("/api/stock");
  return res.json();
}
module.exports = { getStocks };
