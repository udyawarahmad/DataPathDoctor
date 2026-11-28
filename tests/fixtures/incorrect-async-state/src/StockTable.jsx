import React, { useEffect } from "react";

// Broken: result stored in a local variable; component never re-renders
// with data. No loading/error state.
export function StockTable() {
  let stocks = [];
  useEffect(() => {
    fetch("/api/stocks").then((r) => r.json()).then((d) => { stocks = d; });
  }, []);
  return <table>{stocks.map((s) => <tr key={s.symbol}><td>{s.symbol}</td></tr>)}</table>;
}
