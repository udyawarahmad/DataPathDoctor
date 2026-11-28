// Broken: treats crores as rupees (missing x 10^7 scaling).
function formatMarketCap(stock) {
  return "Rs. " + stock.market_cap_crores;
}
module.exports = { formatMarketCap };
