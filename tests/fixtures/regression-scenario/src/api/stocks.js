// Fixed: now correctly maps stock_price -> price.
async function getStocks() {
  const res = await fetch("/api/stocks");
  const data = await res.json();
  return data.map((s) => ({ symbol: s.symbol, price: s.stock_price }));
}
module.exports = { getStocks };
