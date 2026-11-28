const express = require("express");
const app = express();
app.get("/api/stocks", (req, res) => res.json([]));
app.listen(3000);
