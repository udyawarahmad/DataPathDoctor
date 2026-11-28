// Broken: growth 0.05 means 5%, but this displays "0.05%".
// Also hardcodes the rupee symbol while data currency is USD.
function formatGrowth(stock) {
  return stock.growth + "%";
}
function formatPrice(stock) {
  return "\u20B9" + stock.price; // rupee symbol, USD data
}
module.exports = { formatGrowth, formatPrice };
