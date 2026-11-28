// Broken: STOCK_API_URL is used but not set in .env
const url = process.env.STOCK_API_URL;
async function fetchStocks() {
  const res = await fetch(url + "/stocks");
  return res.json();
}
module.exports = { fetchStocks };
