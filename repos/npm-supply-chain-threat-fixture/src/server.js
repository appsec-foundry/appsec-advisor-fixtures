const express = require("express");

const app = express();
const port = Number(process.env.PORT || 3000);

app.use(express.json({ limit: "256kb" }));

app.get("/health", (req, res) => {
  res.json({ status: "ok" });
});

app.get("/version", (req, res) => {
  res.json({ name: "npm-supply-chain-threat-fixture", version: "0.1.0" });
});

app.get("/build-info", (req, res) => {
  res.json({ node: process.version, builtAt: "2099-01-01T00:00:00Z" });
});

app.listen(port);

module.exports = app;
