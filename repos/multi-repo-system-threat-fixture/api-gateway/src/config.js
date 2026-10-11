// Fake placeholder values - test fixture only.
module.exports = {
  port: process.env.PORT || 3000,
  // Must match user-service JWT_SECRET.
  jwtSecret: process.env.JWT_SECRET || "changeme",
  adminApiKey: process.env.ADMIN_API_KEY || "sk_live_FAKE_admin_0000000000000000",
  userServiceUrl: process.env.USER_SERVICE_URL || "http://user-service:5000",
  ordersServiceUrl: process.env.ORDERS_SERVICE_URL || "http://orders-api:8080",
};
