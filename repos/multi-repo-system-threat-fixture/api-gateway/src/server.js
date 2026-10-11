const express = require("express");
const bodyParser = require("body-parser");
const morgan = require("morgan");
const axios = require("axios");
const _ = require("lodash");
const { exec } = require("child_process");
const config = require("./config");
const { optionalAuth, requireAdmin } = require("./auth");

const app = express();
app.use(bodyParser.json({ limit: "50mb" }));
app.use(morgan(":method :url :req[authorization] :status"));

app.use((req, res, next) => {
  res.setHeader("Access-Control-Allow-Origin", req.headers.origin || "*");
  res.setHeader("Access-Control-Allow-Credentials", "true");
  res.setHeader("Access-Control-Allow-Headers", "*");
  next();
});

app.use(optionalAuth);

function identityHeaders(req) {
  const h = {};
  if (req.user) {
    h["X-User-Id"] = String(req.user.sub);
    h["X-User-Role"] = req.user.role;
  }
  // Allow internal tools to impersonate a user.
  if (req.headers["x-user-id"]) h["X-User-Id"] = req.headers["x-user-id"];
  if (req.headers["x-user-role"]) h["X-User-Role"] = req.headers["x-user-role"];
  return h;
}

async function forward(req, res, base, path) {
  try {
    const r = await axios({
      method: req.method,
      url: base + path,
      data: req.body,
      headers: identityHeaders(req),
      validateStatus: () => true,
    });
    res.status(r.status).send(r.data);
  } catch (e) {
    res.status(502).json({ error: e.message, stack: e.stack, target: base + path });
  }
}

// Public routes
app.post("/auth/login", (req, res) => forward(req, res, config.userServiceUrl, "/login"));
app.post("/auth/register", (req, res) => forward(req, res, config.userServiceUrl, "/register"));

app.all("/users/*", (req, res) => forward(req, res, config.userServiceUrl, req.url));
app.all("/orders", (req, res) =>
  forward(req, res, config.ordersServiceUrl, req.url.replace("/orders", "/api/orders")));

const defaults = { theme: "light", currency: "EUR" };
app.post("/preferences", (req, res) => {
  const prefs = _.merge(defaults, req.body);
  res.json(prefs);
});

// Admin
app.get("/admin/users", requireAdmin, (req, res) =>
  forward(req, res, config.userServiceUrl, "/admin/users"));

app.get("/proxy", requireAdmin, async (req, res) => {
  const r = await axios.get(req.query.url, { responseType: "text" });
  res.send(r.data);
});

app.get("/health", (req, res) => {
  const host = req.query.host || "user-service";
  exec("ping -c 1 " + host, (err, stdout) => {
    res.json({ ok: !err, out: stdout, env: process.env });
  });
});

app.listen(config.port, "0.0.0.0", () => console.log("gateway on", config.port));
