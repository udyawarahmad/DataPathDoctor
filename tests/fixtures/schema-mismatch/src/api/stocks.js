// Broken: reads .price but API returns .stock_price
async function getStocks() {
  const res = await fetch("/api/stocks");
  const data = await res.json();
  return data.map((s) => ({ symbol: s.symbol, price: s.price }));
}
module.exports = { getStocks };
