import React from "react";

// Regression: still reads the raw API shape (.stock_price) but now receives
// the mapped shape (.price) from getStocks(). Values are undefined.
export function StockChart({ stocks }) {
  return <div>{stocks.map((s) => <span key={s.symbol}>{s.stock_price}</span>)}</div>;
}
