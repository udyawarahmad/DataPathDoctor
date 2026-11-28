const express = require("express");
const app = express();
app.get("/api/stocks", (req, res) => {
  res.json([{ symbol: "RELIANCE", stock_price: 2450.5, currency: "INR" }]);
});
app.listen(3000);
